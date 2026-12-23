---
name: ui-check
description: Check Link Manager in a real browser with Playwright MCP - existing features still work, and every page and modal fits phones, tablets and desktops. Use after implementing any feature or fix that can affect the app, before marking a phase done, or when asked to check the UI.
---

# UI check

Use the app like a user would, through the Playwright MCP tools (`mcp__playwright__*`), and report what you find.

**If those tools are not available, stop and say so.** The user has to approve the `playwright` server from `.mcp.json` or restart the session. Do not replace the browser with reading code or calling the API, and never report a check as passed if it did not run in the browser.

**If code changed and `/docs-check` has not run on it yet, run that first.** It may change code, and this check should cover the result.

## 1. Start
```bash
.claude/skills/ui-check/servers.sh start
```
This runs a separate copy of the app at **http://localhost:5174** with an empty database and share emails off. The frontend is a production build, so after changing code run `start` again: it rebuilds, and empties the database. Never check the dev app on `5173`: it has real data and sends real emails.

Test users: `anna@example.com`, `ben@example.com`, `cara@example.com`, and `a.very.long.email.address.for.layout.checks@subdomain.example.com`. Only one user is signed in at a time; log out to switch.

## 2. Existing features
Work at **375 × 812**, so the features are checked as phone users see them. Use `browser_snapshot` to find elements and confirm results.

- [ ] **Sign in:** an invalid email shows an error; a valid one opens My links; a reload keeps the session; logging out returns to the login page.
- [ ] **Links:** add one with a title and description, one with only a URL, and one with a very long title and URL. Edit one. Delete one after confirming.
- [ ] **Errors:** an invalid URL and a duplicate URL show an error inside the modal, which stays open with the text kept.
- [ ] **Modals:** Cancel, the close button and Esc close without changes. A click outside does not close.
- [ ] **Teams:** create, rename, add two members, remove one. A member sees the team without management controls and can leave. The owner can delete a team.
- [ ] **Sharing:** share one link with a person as "can view" and another with a team as "can edit". Change a permission. Stop sharing.
- [ ] **Recipient:** sees both under "Shared with me" with the owner and permission. "Can view" has no buttons; "can edit" has only Edit, and saving works.
- [ ] **Share email link:** `/open?email=ben%40example.com` while signed in as someone else signs in as Ben and shows "Shared with me".
- [ ] **Broken badge:** appears with its detail after this, and a reload:
  ```bash
  psql linkknoledgebase_uicheck -c "UPDATE links SET health='broken', health_detail='404 Not Found', health_checked_at=now() WHERE id=<id>"
  ```

## 3. Mobile and layout
At **375 × 812**, **768 × 1024** and **1280 × 800** (`browser_resize`), look at: login, My links (empty and with links), Shared with me, Teams, and the add link, share, add member and delete modals. Include the long title, URL and email.

For each one, take a screenshot **and look at it**, and run this with `browser_evaluate`:
```js
() => {
  const root = document.querySelector('dialog[open]') ?? document.body
  const visible = (el) => el.getClientRects().length > 0
  const name = (el) => (el.innerText || el.getAttribute('aria-label') || el.id || el.tagName).trim().slice(0, 40)
  return {
    width: innerWidth,
    horizontalScroll: document.documentElement.scrollWidth > innerWidth || root.scrollWidth > root.clientWidth,
    outside: [...root.querySelectorAll('*')].filter(visible)
      .filter((el) => { const r = el.getBoundingClientRect(); return r.right > innerWidth + 1 || r.left < -1 }).map(name),
    tooSmall: [...root.querySelectorAll('button, input, select, textarea, .nav-link, .tab')].filter(visible)
      .filter((el) => el.getBoundingClientRect().height < 40).map(name),
  }
}
```
- [ ] No horizontal scroll, and nothing outside the screen.
- [ ] Buttons, fields, navigation and tabs are at least 40px high.
- [ ] Nothing overlaps or is cut off. Long text wraps, or is shortened with "…" where that is intended (the email in the header).
- [ ] A list longer than the screen ends with a gap below its last card. Scroll down to see it: full-page screenshots can repeat the top of the page instead of showing the bottom.
- [ ] Modals fit the screen, or scroll inside so that every button can be reached.

## 4. Health
- [ ] `browser_console_messages` (level `error`, `all: true`) and `browser_network_requests` (`all: true`) show nothing unexpected. Refused requests you caused on purpose (`409`, `422`) are expected.

## 5. The new feature
- [ ] Every browser check in `validation.md` of the current phase, and the new screens at all three widths.

## 6. Stop, always
Also when a check fails or you stop early: close the browser (`browser_close`), then
```bash
.claude/skills/ui-check/servers.sh stop
```

## 7. Report
- One line per item above: passed, failed, or not run and why.
- For each failure: the page, the width, what happened, what was expected, and the screenshot.
- Save screenshots as `.playwright-mcp/<page>-<width>.png`. They are not committed.
- Fix small, clear defects, then repeat the affected checks. Report anything that needs a design decision instead of changing it.
