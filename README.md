# QA Take-Home — Playwright Automation

Automated UI tests for the [QA Test App](https://qa-takehome-app.onrender.com/index.html),
built with **Python · Playwright · pytest · Allure**.

The suite covers the two required flows (login → dashboard, and Option C: add a
product → verify it in the inventory) and adds a set of **executable evidence
tests** for the defects catalogued in [`BUGS.md`](./BUGS.md).

> **Reading the results:** the *passing* tests prove the happy paths work; the
> *xfailed* tests are executable evidence for the bug report — each asserts the
> correct behaviour, is expected to fail against the current (buggy) build, and
> attaches a screenshot of the faulty state. See
> [Test strategy](#test-strategy) below.

---

## Setup

Requires Python 3.10+.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium webkit
```

## Running the tests

```bash
pytest                       # full suite, chromium + webkit, headless
pytest -k chromium           # single engine (node IDs are tagged [chromium]/[webkit])
pytest -m smoke              # only the required happy-path flows
pytest -m defect             # only the defect-evidence tests
pytest --headed              # watch it run in a browser
pytest --runxfail            # force the defect tests to fail for real
```

Expected result against the current build: **10 passed, 12 xfailed**
(5 passing + 6 defect tests, each across two browser engines).

`--runxfail` disables the xfail marks so the defect tests fail visibly — useful
to see the raw failure output and confirm the on-failure screenshot hook.

## Test report (Allure)

Every run writes raw results to `allure-results/`. To view the report:

```bash
# Option A — one command, opens a live report (requires Java 8+):
allure serve allure-results

# Option B — generate a static HTML report:
allure generate allure-results -o allure-report --clean
allure open allure-report
```

Install the Allure CLI with `brew install allure` (macOS) or
`npm i -g allure-commandline`; both require a Java runtime. In CI, the
`allure-results/` directory is uploaded as an artifact (see
`.github/workflows/tests.yml`).

**Screenshots in the report:**
- *Defect tests* attach a named full-page screenshot of the buggy state in the
  test body (they end as expected-failures/skips, so a failure hook can't see
  them).
- *Any genuine failure* (a regression, or a `--runxfail` run) gets a
  screenshot + page URL attached automatically via a `conftest.py` hook.
  Playwright's own `--screenshot=only-on-failure` also writes to
  `test-results/` as a backup.

---

## Project structure

```
├── config.py                 # credentials + expected constants (env-overridable)
├── conftest.py               # fixtures: cold-start warm-up, auth-bypass, Allure hook
├── models/product.py         # Product dataclass + unique() test-data factory
├── pages/
│   ├── base_page.py          # shared page handle + open()
│   ├── login_page.py         # LoginPage
│   ├── dashboard_page.py     # DashboardPage (card_by_name resolver)
│   └── components/
│       └── product_form_modal.py   # Add/Edit modal component object
├── utils/reporting.py        # attach_evidence() Allure helper
├── tests/
│   ├── test_login.py         # flow 1 — authentication (3 tests)
│   ├── test_add_product.py   # flow 2 — Option C (2 tests)
│   └── test_known_defects.py # defect evidence (6 xfail tests)
├── pytest.ini                # base-url, browsers, Allure + screenshot config
└── .github/workflows/tests.yml
```

**Page Object Model.** Each page exposes locators as attributes and actions as
`@allure.step`-decorated methods, so the Allure report reads as business steps
("Log in as…", "Add product…"). **Assertions live in the tests, never in the
page objects** — page objects describe the UI, tests describe expectations. The
Add/Edit modal is its own component object, reused by add/edit/defect tests.

---

## Test strategy & key decisions

**Stable selectors.** Locators use the app's `data-testid` hooks via
`get_by_test_id`. The one exception is by design: two seeded Edit buttons share
`data-testid="edit-button"` (BUG-07), and the edit defect (BUG-02) can even
duplicate `product-card-<id>`. So products are resolved by their unique name
(`DashboardPage.card_by_name`), and Edit/Delete are scoped *within* that card by
role — no locator ever matches two elements.

**Synchronisation — no sleeps.** Playwright's auto-waiting plus web-first
`expect()` assertions handle all timing. The assertion timeout is 10s and
navigation timeout 60s (`conftest.py`) to absorb Render's free-tier latency.

**Cold-start warm-up.** Render free-tier instances sleep when idle (~30–50s to
wake). A session-scoped autouse fixture pings the app once before any test runs,
so the first test doesn't flake on a cold start.

**Auth bypass for feature tests.** The login flow has its own dedicated tests.
Every other test seeds the session directly
(`localStorage.setItem('isLoggedIn','true')` via `add_init_script`) and lands on
the dashboard — faster, and it isolates the feature under test from the login
UI. This uses pytest-playwright's own `page` fixture (not a hand-built context),
so `--tracing` / `--screenshot` / `--video` instrumentation stays intact. It
also demonstrates BUG-09 (client-side-only auth) in passing.

**Defect tests as living documentation.** Each defect test asserts *correct*
behaviour and is marked `xfail(strict=True)` with its `BUG-ID`. Benefits:
- the suite stays green while carrying proof of every known defect;
- `strict=True` means if the app is fixed, the now-passing test **fails** as an
  `XPASS`, prompting us to retire the mark and the bug entry;
- the failure conditions are real, verifiable, and screenshot-backed.

**Cross-browser.** The suite runs on Chromium and WebKit to catch
engine-specific rendering/behaviour differences with near-zero extra code.

---

## Assumptions & trade-offs

- **Scope.** Per the brief, this automates the two required flows deeply rather
  than everything. Defect coverage is prioritised by severity (see `BUGS.md`);
  four lower-value or destructive defects are documented but not automated — a
  deliberate choice, noted per bug.
  Note: Exploratory Testing.md contains 2 manually reported issues found during exploratory testing.
- **Test isolation is free.** The app is backend-less; each test gets a fresh
  browser context with clean, reseeded `localStorage`, so no teardown is
  needed. A real backend would require data cleanup fixtures.
- **Credentials** set default to the brief's demo account or override via
  `APP_EMAIL` / `APP_PASSWORD` env vars for other environments.
- **Allure needs Java** to render locally; the raw `allure-results/` are the
  portable artifact and are produced on every run (and in CI) regardless.
