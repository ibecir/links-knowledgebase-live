import httpx2
import pytest
from sqlalchemy import select, text

from app.config import get_settings
from app.models import Link, LinkEmbedding
from app.services import rag_service
from app.services.rag_service import PageError, chunk_text, fetch_text, html_to_text
from tests.helpers import assert_error, create, share

BREAD = "https://example.com/bread"
SPACE = "https://example.com/space"


def html(body):
    return httpx2.Response(200, html=body)


@pytest.fixture
def web(monkeypatch):
    """A fake internet: URL -> response. Every host is public, except internal.test."""
    pages = {
        BREAD: html("<h1>Bread</h1><p>Let the dough rest.</p>"),
        SPACE: html("<h1>Space</h1><p>Mars has two moons.</p>"),
    }
    real_client = httpx2.Client

    def handler(request):
        page = pages.get(str(request.url), httpx2.Response(404))
        if isinstance(page, Exception):
            raise page
        return httpx2.Response(page.status_code, headers=page.headers, content=page.content)

    def client(**options):
        return real_client(transport=httpx2.MockTransport(handler), **options)

    def resolve(host, port):
        return [(0, 0, 0, "", ("10.0.0.5" if host == "internal.test" else "93.184.215.14", 0))]

    monkeypatch.setattr(httpx2, "Client", client)
    monkeypatch.setattr(rag_service.socket, "getaddrinfo", resolve)
    return pages


class FakeAI:
    """An OpenAI-style API. Embeds a text by the topics it mentions, and records what the chat
    model is asked. `replies` replaces the reply for a path: a response, or an exception."""

    topics = [("bread", "dough", "baking"), ("space", "mars", "planet")]

    def __init__(self):
        self.replies = {}
        self.prompts = []
        self.headers = {}
        self.extra = []  # added to every vector

    def post(self, url, json, headers, timeout):
        path = url.removeprefix(get_settings().ai_base_url)
        self.headers = headers
        reply = self.replies.get(path) or httpx2.Response(200, json=self.answer(path, json))
        if isinstance(reply, Exception):
            raise reply
        reply.request = httpx2.Request("POST", url)
        return reply

    def answer(self, path, body):
        return self.embed(body) if path == "/embeddings" else self.chat(body)

    def embed(self, body):
        vectors = [self.vector(item.lower()) + self.extra for item in body["input"]]
        items = [{"index": i, "embedding": vector} for i, vector in enumerate(vectors)]
        return {"data": items[::-1]}  # the order is given by the index

    def vector(self, item):
        found = [float(any(word in item for word in topic)) for topic in self.topics]
        return found + [0.1] + [0.0] * (768 - len(found) - 1)

    def chat(self, body):
        self.prompts.append(body["messages"][-1]["content"])
        return {"choices": [{"message": {"role": "assistant", "content": " Answer. "}}]}


@pytest.fixture
def models(monkeypatch):
    fake = FakeAI()
    monkeypatch.setattr(httpx2, "post", fake.post)
    return fake


def ingest(client, headers, link):
    response = client.post(f"/api/links/{link['id']}/ingest", headers=headers)
    assert response.status_code == 200, response.text
    return response.json()


def add(client, headers, url, **fields):
    link = ingest(client, headers, create(client, headers, url=url, **fields))
    assert link["status"] == "ingested"
    return link


def ask(client, headers, question):
    response = client.post("/api/questions", json={"question": question}, headers=headers)
    assert response.status_code == 200, response.text
    return response.json()


def source_urls(answer):
    return [source["url"] for source in answer["sources"]]


def stored(db_session, link):
    query = select(LinkEmbedding.content).where(LinkEmbedding.link_id == link["id"])
    return db_session.scalars(query.order_by(LinkEmbedding.id)).all()


# --- Page to chunks ---


def test_html_tags_and_non_content_are_stripped():
    page = b"""<title>T</title><style>p {}</style><nav>Menu</nav><p>caf&eacute;<br>bar\x00</p>
    <!-- hidden --><script>run()</script><footer>Imprint</footer>"""
    assert html_to_text(page).split() == ["T", "café", "bar"]


def test_the_declared_charset_is_used():
    assert html_to_text("<p>šećer</p>".encode("cp1250"), "windows-1250") == "šećer"


def test_chunks_have_1000_characters_and_overlap_by_100():
    content = "".join(chr(ord("a") + i % 26) for i in range(2500))
    first, second, third = chunk_text(content)
    assert (len(first), len(second), len(third)) == (1000, 1000, 700)
    assert first[-100:] == second[:100]
    assert second[-100:] == third[:100]


def test_a_tail_inside_the_overlap_is_dropped_but_a_short_page_is_kept():
    assert len(chunk_text("a" * 1000)) == 1
    assert len(chunk_text("a" * 1001)) == 2
    assert chunk_text(" short \n page ") == ["short page"]
    assert chunk_text(" \n ") == []


# --- Reading pages ---


def test_redirects_are_followed(web):
    web["https://example.com/old"] = httpx2.Response(301, headers={"location": "/bread"})
    assert "dough" in fetch_text("https://example.com/old")


@pytest.mark.parametrize(
    "url",
    ["http://localhost:8000/", "http://127.0.0.1/", "http://192.168.1.1/", "http://[::1]/",
     "http://[::ffff:127.0.0.1]/", "http://169.254.169.254/"],
)
def test_private_addresses_are_refused(url):
    with pytest.raises(PageError, match="private address"):
        fetch_text(url)


@pytest.mark.parametrize(
    ("response", "reason"),
    [
        (httpx2.Response(302, headers={"location": "http://internal.test/"}), "private address"),
        (httpx2.Response(302, headers={"location": "/page"}), "too many redirects"),
        (httpx2.Response(500), "500"),
        (httpx2.Response(200, content=b"%PDF", headers={"content-type": "application/pdf"}), "not a web page"),
        (httpx2.ReadTimeout("slow"), "ReadTimeout"),
    ],
    ids=["redirect-to-private", "redirect-loop", "server-error", "pdf", "timeout"],
)
def test_pages_that_cannot_be_read(web, response, reason):
    web["https://example.com/page"] = response
    with pytest.raises(PageError, match=reason):
        fetch_text("https://example.com/page")


def test_a_huge_page_is_cut(web, monkeypatch):
    monkeypatch.setattr(rag_service, "MAX_PAGE_BYTES", 10)
    web[BREAD] = httpx2.Response(
        200, content=b"a" * 200_000 + b"END", headers={"content-type": "text/html"}
    )
    assert "END" not in fetch_text(BREAD)


# --- Ingest ---


def test_ingest_stores_the_text(client, alice, web, models, db_session):
    link = add(client, alice, BREAD)
    assert stored(db_session, link) == ["Bread Let the dough rest."]


def test_ingesting_again_replaces_the_content(client, alice, web, models, db_session):
    link = add(client, alice, BREAD)
    web[BREAD] = html("New")
    ingest(client, alice, link)
    assert stored(db_session, link) == ["New"]


@pytest.mark.parametrize("page", [httpx2.Response(404), html("<script>app()</script>")])
def test_a_failure_keeps_the_earlier_content(client, alice, web, models, db_session, page):
    link = add(client, alice, BREAD)
    before = stored(db_session, link)
    web[BREAD] = page
    assert ingest(client, alice, link)["status"] == "failed"
    assert stored(db_session, link) == before


def test_only_the_owner_can_ingest(client, alice, bob, carol, web, models):
    link = create(client, alice, url=BREAD)
    share(client, alice, link, email="bob@example.com", permission="edit")
    path = f"/api/links/{link['id']}/ingest"
    assert_error(client.post(path, headers=bob), 403)
    assert_error(client.post(path, headers=carol), 404)
    assert_error(client.post(path), 401)


def test_changing_only_the_url_removes_the_content(client, alice, web, models, db_session):
    link = add(client, alice, BREAD)
    path = f"/api/links/{link['id']}"
    assert client.patch(path, json={"title": "T"}, headers=alice).json()["status"] == "ingested"
    assert stored(db_session, link)
    assert client.patch(path, json={"url": SPACE}, headers=alice).json()["status"] == "pending"
    assert stored(db_session, link) == []


def test_deleting_the_link_removes_the_content(client, alice, web, models, db_session):
    link = add(client, alice, BREAD)
    assert client.delete(f"/api/links/{link['id']}", headers=alice).status_code == 204
    assert stored(db_session, link) == []


def test_content_of_an_old_url_is_discarded(client, alice, web, models, db_session, monkeypatch):
    """The link is edited while its page is being read."""
    link = create(client, alice, url=BREAD)

    def slow_fetch(url):
        client.patch(f"/api/links/{link['id']}", json={"url": SPACE}, headers=alice)
        return "old content"

    monkeypatch.setattr(rag_service, "fetch_text", slow_fetch)
    result = ingest(client, alice, link)
    assert (result["url"], result["status"]) == (SPACE, "pending")
    assert stored(db_session, link) == []


def test_link_deleted_while_it_is_read(client, alice, web, models, db_session, monkeypatch):
    link = create(client, alice, url=BREAD)

    def slow_fetch(url):
        db_session.execute(text("DELETE FROM links WHERE id = :id"), {"id": link["id"]})
        return "content"

    monkeypatch.setattr(rag_service, "fetch_text", slow_fetch)
    assert_error(client.post(f"/api/links/{link['id']}/ingest", headers=alice), 404)


# --- Ask ---


def test_answer_with_sources(client, alice, web, models):
    add(client, alice, SPACE)
    bread = add(client, alice, BREAD, title="My bread")
    answer = ask(client, alice, "baking")  # the word is not on the page
    assert answer["answer"] == "Answer."
    assert answer["sources"][0] == {"id": bread["id"], "url": BREAD, "title": "My bread"}
    [prompt] = models.prompts
    assert "From My bread:\nBread Let the dough rest." in prompt
    assert prompt.endswith("Question:\nbaking")


def test_words_decide_between_pages_about_the_same_topic(client, alice, web, models):
    other = "https://example.com/other"
    web[other] = html("All about dough")
    add(client, alice, other)
    add(client, alice, BREAD)
    assert source_urls(ask(client, alice, "dough")) == [other, BREAD]
    assert source_urls(ask(client, alice, "dough rest")) == [BREAD, other]


def test_the_five_best_chunks_are_used_and_each_source_listed_once(client, alice, web, models):
    web[BREAD] = html("dough " * 1500)
    add(client, alice, BREAD)
    add(client, alice, SPACE)
    assert source_urls(ask(client, alice, "dough")) == [BREAD]
    assert models.prompts[0].count(f"From {BREAD}") == 5


def test_other_users_links_are_never_used(client, alice, bob, web, models):
    link = add(client, alice, BREAD)
    share(client, alice, link, email="bob@example.com", permission="edit")
    nothing = {"answer": rag_service.NO_CONTENT_ANSWER, "sources": []}
    assert ask(client, bob, "dough") == nothing
    assert models.prompts == []

    add(client, bob, SPACE)
    assert source_urls(ask(client, bob, "dough")) == [SPACE]
    assert "dough rest" not in models.prompts[0]


@pytest.mark.parametrize(
    "body", [{}, {"question": " "}, {"question": "a\x00"}, {"question": "a" * 501}]
)
def test_invalid_questions(client, alice, body):
    assert_error(client.post("/api/questions", json=body, headers=alice), 422)


def test_asking_needs_a_token(client):
    assert_error(client.post("/api/questions", json={"question": "dough"}), 401)


ERROR = {"error": {"code": 429, "message": "Rate limit exceeded"}}


@pytest.mark.parametrize(
    "reply",
    [
        httpx2.ConnectError("off"),
        httpx2.ReadTimeout("slow"),
        httpx2.Response(404, json={"error": "model not found"}),
        httpx2.Response(429, json=ERROR),
        httpx2.Response(200, json=ERROR),
        httpx2.Response(200, text="<html>"),
        httpx2.Response(200, json={"data": []}),
        httpx2.Response(200, json={"data": [{"index": 0, "embedding": [0.1] * 767}]}),
    ],
    ids=["off", "timeout", "no-model", "limit", "error-in-200", "not-json", "no-vectors", "short"],
)
def test_ai_not_available(client, alice, web, models, db_session, reply):
    link = add(client, alice, BREAD)
    models.replies["/embeddings"] = reply
    for response in (
        client.post("/api/questions", json={"question": "dough"}, headers=alice),
        client.post(f"/api/links/{link['id']}/ingest", headers=alice),
    ):
        assert_error(response, 503)
        assert "AI models" in response.json()["detail"]
    assert db_session.get(Link, link["id"]).status == "failed"
    assert stored(db_session, link)  # the earlier content is still there


@pytest.mark.parametrize(
    "reply",
    [
        httpx2.Response(404, json={"error": "model not found"}),
        httpx2.Response(200, json={"choices": []}),
        httpx2.Response(
            200, json={"choices": [{"message": {"content": "Half an"}, **ERROR}]}
        ),
    ],
    ids=["no-model", "no-answer", "stopped-halfway"],
)
def test_chat_model_not_available(client, alice, web, models, reply):
    add(client, alice, BREAD)
    models.replies["/chat/completions"] = reply
    assert_error(client.post("/api/questions", json={"question": "dough"}, headers=alice), 503)


def test_longer_vectors_are_cut_and_the_key_is_sent(client, alice, web, models, monkeypatch):
    monkeypatch.setattr(get_settings(), "ai_api_key", "secret")
    models.extra = [0.5] * 1280  # 2048 numbers in total
    add(client, alice, BREAD)
    assert source_urls(ask(client, alice, "dough")) == [BREAD]
    assert models.headers == {"Authorization": "Bearer secret"}
