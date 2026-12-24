import ollama
import pytest
from sqlalchemy import select

from app.models import LinkChunk
from app.services import rag_service
from app.services.rag_service import PageError, chunk_text, fetch_text, html_to_text
from tests.helpers import assert_error, create, share

BREAD = "https://example.com/bread"
PYTHON = "https://example.com/python"

# Each topic is a direction; texts about the same topic point the same way.
TOPICS = [("bread", "dough", "baking"), ("python", "fastapi", "programming")]


def fake_embed(texts):
    def vector(text):
        values = [float(any(w in text.lower() for w in words)) for words in TOPICS]
        values.append(0.0 if any(values) else 1.0)  # about nothing known
        return values + [0.0] * (768 - len(values))

    return [vector(text) for text in texts]


@pytest.fixture
def pages(monkeypatch):
    """The fake web: URL -> text. Other URLs cannot be read."""
    pages = {
        BREAD: "Let the dough rest overnight in a banneton.",
        PYTHON: "FastAPI builds an API from type hints.",
    }

    def fetch(url):
        if url not in pages:
            raise PageError("Site not found")
        return pages[url]

    monkeypatch.setattr(rag_service, "fetch_text", fetch)
    monkeypatch.setattr(rag_service, "embed", fake_embed)
    return pages


def ingest(client, headers, link):
    response = client.post(f"/api/links/{link['id']}/ingest", headers=headers)
    assert response.status_code == 200, response.text
    return response.json()


def add(client, headers, url):
    return ingest(client, headers, create(client, headers, url=url))


def search(client, headers, query):
    response = client.get("/api/search", params={"q": query}, headers=headers)
    assert response.status_code == 200, response.text
    return response.json()


def urls(results):
    return [result["link"]["url"] for result in results]


def contents(db_session, link):
    query = select(LinkChunk.content).where(LinkChunk.link_id == link["id"]).order_by(LinkChunk.id)
    return db_session.scalars(query).all()


# Page to chunks


def test_html_is_stripped():
    html = "<style>p{}</style><nav>Menu</nav><h1>Hi</h1><p>caf&eacute;<b>bar</b></p><script>x()</script>"
    assert html_to_text(html).split() == ["Hi", "café", "bar"]


def test_chunks_overlap_and_a_short_tail_is_dropped():
    text = "".join(str(n % 10) for n in range(1850))
    chunks = chunk_text(text)
    assert chunks == [text[:1000], text[900:1850]]
    assert chunk_text(text[:1000]) == [text[:1000]]
    assert chunk_text("short") == ["short"]


@pytest.mark.parametrize(
    "url", ["http://127.0.0.1:8000/", "http://localhost/", "http://10.0.0.1/", "http://[::1]/",
            "http://169.254.169.254/"]
)
def test_private_addresses_are_refused(url):
    with pytest.raises(PageError, match="Private address"):
        fetch_text(url)


# The page is served by a fake transport; every host looks public except "inside.test".
@pytest.fixture
def web(monkeypatch):
    import httpx2

    def handler(request):
        match request.url.path:
            case "/moved":
                return httpx2.Response(302, headers={"location": "/page"})
            case "/to-private":
                return httpx2.Response(302, headers={"location": "http://inside.test/"})
            case "/loop":
                return httpx2.Response(302, headers={"location": "/loop"})
            case "/page":
                return httpx2.Response(200, html="<p>Hello\n <b>world</b></p>")
            case "/pdf":
                return httpx2.Response(
                    200, content=b"%PDF", headers={"content-type": "application/pdf"}
                )
            case "/empty":
                return httpx2.Response(200, html="<script>app()</script>")
        return httpx2.Response(404, html="<p>Not here</p>")

    real_client = httpx2.Client
    monkeypatch.setattr(
        httpx2,
        "Client",
        lambda **options: real_client(transport=httpx2.MockTransport(handler), **options),
    )
    monkeypatch.setattr(
        rag_service.socket,
        "getaddrinfo",
        lambda host, port: [(0, 0, 0, "", ("10.0.0.1" if host == "inside.test" else "8.8.8.8", 0))],
    )


@pytest.mark.parametrize("path", ["/page", "/moved"])
def test_fetch_text(web, path):
    assert fetch_text(f"http://site.test{path}") == "Hello world"


@pytest.mark.parametrize(
    ("path", "reason"),
    [
        ("/to-private", "Private address"),
        ("/loop", "Too many redirects"),
        ("/pdf", "Not a text page"),
        ("/empty", "No text"),
        ("/missing", "404"),
    ],
)
def test_unreadable_pages(web, path, reason):
    with pytest.raises(PageError, match=reason):
        fetch_text(f"http://site.test{path}")


# Ingestion


def test_ingest(client, alice, pages, db_session):
    link = create(client, alice, url=BREAD)
    assert link["status"] == "pending"
    assert ingest(client, alice, link)["status"] == "ingested"
    assert contents(db_session, link) == [pages[BREAD]]


def test_ingesting_again_replaces_the_content(client, alice, pages, db_session):
    link = add(client, alice, BREAD)
    pages[BREAD] = "New text"
    ingest(client, alice, link)
    assert contents(db_session, link) == ["New text"]

    del pages[BREAD]
    assert ingest(client, alice, link)["status"] == "failed"
    assert contents(db_session, link) == []


def test_only_the_owner_can_ingest(client, alice, bob, carol, pages):
    link = create(client, alice, url=BREAD)
    share(client, alice, link, email="bob@example.com", permission="edit")
    path = f"/api/links/{link['id']}/ingest"
    assert_error(client.post(path, headers=bob), 403)
    assert_error(client.post(path, headers=carol), 404)
    assert_error(client.post(path), 401)


def test_changing_the_url_clears_the_content(client, alice, pages, db_session):
    link = add(client, alice, BREAD)
    path = f"/api/links/{link['id']}"
    assert client.patch(path, json={"title": "x"}, headers=alice).json()["status"] == "ingested"
    assert client.patch(path, json={"url": PYTHON}, headers=alice).json()["status"] == "pending"
    assert contents(db_session, link) == []


def test_deleting_a_link_deletes_its_content(client, alice, pages, db_session):
    link = add(client, alice, BREAD)
    client.delete(f"/api/links/{link['id']}", headers=alice)
    assert contents(db_session, link) == []


# Asking


@pytest.fixture
def prompts(monkeypatch):
    """The fake chat model: keeps what it was sent and always gives the same answer."""
    prompts = []

    def chat(model, messages, options):
        prompts.append(messages[-1]["content"])
        return ollama.ChatResponse(message=ollama.Message(role="assistant", content="Because [1]."))

    monkeypatch.setattr(ollama, "chat", chat)
    return prompts


def ask(client, headers, question):
    """The answer and its source URLs."""
    response = client.post("/api/links/ask", json={"question": question}, headers=headers)
    assert response.status_code == 200, response.text
    body = response.json()
    return body["answer"], [link["url"] for link in body["sources"]]


def test_ask_by_meaning(client, alice, pages, prompts):
    add(client, alice, BREAD)
    add(client, alice, PYTHON)
    assert ask(client, alice, "baking") == ("Because [1].", [BREAD])  # not a word on the page
    assert f"[1] {pages[BREAD]}" in prompts[0]
    assert pages[PYTHON] not in prompts[0]


def test_ask_by_keyword(client, alice, pages, prompts):
    add(client, alice, BREAD)
    add(client, alice, PYTHON)
    assert ask(client, alice, "banneton")[1] == [BREAD]  # the fake model does not know it


def test_a_keyword_match_ranks_higher(client, alice, pages, prompts):
    other = "https://example.com/other"
    pages[other] = "All about dough."
    add(client, alice, other)
    add(client, alice, BREAD)
    assert ask(client, alice, "dough overnight")[1] == [BREAD, other]


def test_a_source_is_listed_once(client, alice, pages, prompts):
    pages[BREAD] = "dough " * 500
    add(client, alice, BREAD)
    assert ask(client, alice, "dough")[1] == [BREAD]
    assert prompts[0].count("[1]") > 1


def test_nothing_found_does_not_ask_the_model(client, alice, pages, prompts):
    add(client, alice, BREAD)
    assert ask(client, alice, "football") == (rag_service.NOTHING_FOUND, [])
    assert prompts == []


def test_only_the_users_own_links_are_used(client, alice, bob, pages, prompts):
    link = add(client, alice, BREAD)
    share(client, alice, link, email="bob@example.com", permission="edit")
    assert ask(client, bob, "dough") == (rag_service.NOTHING_FOUND, [])
    assert prompts == []


def test_invalid_questions(client, alice):
    assert client.post("/api/links/ask", json={"question": "x"}).status_code == 401
    for body in ({}, {"question": "  "}, {"question": "a\x00b"}, {"question": "a" * 501}):
        assert_error(client.post("/api/links/ask", json=body, headers=alice), 422)


@pytest.mark.parametrize("error", [ConnectionError("off"), ollama.ResponseError("no model", 404)])
def test_without_ollama(client, alice, pages, monkeypatch, error):
    link = add(client, alice, BREAD)

    def fail(**kwargs):
        raise error

    def ask_again():
        return client.post("/api/links/ask", json={"question": "dough"}, headers=alice)

    monkeypatch.setattr(ollama, "chat", fail)
    assert_error(ask_again(), 503)

    monkeypatch.undo()
    monkeypatch.setattr(rag_service, "fetch_text", lambda url: "text")
    monkeypatch.setattr(ollama, "embed", fail)
    assert_error(ask_again(), 503)
    assert_error(client.post(f"/api/links/{link['id']}/ingest", headers=alice), 503)
    assert client.get(f"/api/links/{link['id']}", headers=alice).json()["status"] == "ingested"
