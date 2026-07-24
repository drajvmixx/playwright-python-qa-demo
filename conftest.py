import urllib.request

import allure
import pytest
from playwright.sync_api import Page, expect

from pages.dashboard_page import DashboardPage
from pages.login_page import LoginPage

# Render free tier: a cold navigation can be slow even after the warm-up ping.
NAVIGATION_TIMEOUT_MS = 60_000
ASSERTION_TIMEOUT_MS = 10_000
WARM_UP_TIMEOUT_S = 120

expect.set_options(timeout=ASSERTION_TIMEOUT_MS)


@pytest.fixture(scope="session", autouse=True)
def warm_up_app(base_url: str) -> None:
    """Wake the Render free-tier instance (it sleeps after idle; cold start is
    ~30-50s) so the first test doesn't pay for it and flake."""
    urllib.request.urlopen(f"{base_url}/index.html", timeout=WARM_UP_TIMEOUT_S)


@pytest.fixture(autouse=True)
def _navigation_timeout(page: Page) -> None:
    page.set_default_navigation_timeout(NAVIGATION_TIMEOUT_MS)


@pytest.fixture
def login_page(page: Page) -> LoginPage:
    login = LoginPage(page)
    login.open()
    return login


@pytest.fixture
def dashboard_page(page: Page) -> DashboardPage:
    """Dashboard with the UI login bypassed.

    The app's session is a bare localStorage flag (see BUG-09 in BUGS.md), so
    feature and defect tests seed it directly: faster, and independent of the
    login flow, which has its own dedicated tests. Uses the plugin's own page
    fixture so --tracing/--screenshot/--video instrumentation stays intact.
    """
    page.add_init_script("localStorage.setItem('isLoggedIn', 'true')")
    dashboard = DashboardPage(page)
    dashboard.open()
    return dashboard


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Attach a screenshot and the page URL to Allure for genuinely failed
    tests (regressions, or defect tests run with --runxfail).

    Expected failures (strict xfail) are reported as skips, so their evidence
    is captured in the test body via utils.reporting.attach_evidence instead.
    """
    outcome = yield
    report = outcome.get_result()
    if report.when != "call" or not report.failed:
        return
    page = item.funcargs.get("page")
    if page is None or page.is_closed():
        return
    try:
        allure.attach(
            page.screenshot(full_page=True),
            name="screenshot-on-failure",
            attachment_type=allure.attachment_type.PNG,
        )
        allure.attach(
            page.url, name="page-url", attachment_type=allure.attachment_type.TEXT
        )
    except Exception:
        # Reporting must never mask the original test failure.
        pass
