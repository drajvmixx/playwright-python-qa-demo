"""Assignment flow 1: login and verify the dashboard loads."""

import re

import allure
import pytest
from playwright.sync_api import expect

# Regex, not glob: pytest-playwright sets a base_url, and Playwright joins glob
# patterns onto it ('**/index.html' becomes '<base>/**/index.html'), which can
# never match. Regex patterns are matched against the full URL as-is.
DASHBOARD_URL = re.compile(r"/dashboard\.html$")
LOGIN_URL = re.compile(r"/index\.html$")

from config import SEEDED_PRODUCT_COUNT, VALID_EMAIL, VALID_PASSWORD
from pages.dashboard_page import DashboardPage
from pages.login_page import LoginPage

pytestmark = [allure.feature("Authentication"), pytest.mark.smoke]


@allure.story("Valid login")
@allure.severity(allure.severity_level.BLOCKER)
def test_valid_login_lands_on_dashboard(login_page: LoginPage) -> None:
    login_page.login(VALID_EMAIL, VALID_PASSWORD)

    dashboard = DashboardPage(login_page.page)
    expect(dashboard.page).to_have_url(DASHBOARD_URL)
    expect(dashboard.header).to_be_visible()
    expect(dashboard.search_input).to_be_visible()
    expect(dashboard.add_product_button).to_be_visible()
    expect(dashboard.product_cards).to_have_count(SEEDED_PRODUCT_COUNT)


@allure.story("Invalid login")
@allure.severity(allure.severity_level.CRITICAL)
def test_invalid_credentials_show_error(login_page: LoginPage) -> None:
    login_page.login(VALID_EMAIL, "wrong-password")

    expect(login_page.error_message).to_have_text("Invalid credentials")
    expect(login_page.page).to_have_url(LOGIN_URL)


@allure.story("Logout")
@allure.severity(allure.severity_level.NORMAL)
def test_logout_returns_to_login_page(dashboard_page: DashboardPage) -> None:
    dashboard_page.logout()

    login = LoginPage(dashboard_page.page)
    expect(login.page).to_have_url(LOGIN_URL)
    expect(login.login_button).to_be_visible()
