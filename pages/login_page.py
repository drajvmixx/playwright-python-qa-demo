import allure
from playwright.sync_api import Page

from pages.base_page import BasePage


class LoginPage(BasePage):
    path = "/index.html"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.email_input = page.get_by_test_id("login-email")
        self.password_input = page.get_by_test_id("login-password")
        self.login_button = page.get_by_test_id("login-button")
        # The only element in the app without a data-testid hook.
        self.error_message = page.locator("#errorMessage")

    @allure.step("Log in as '{email}'")
    def login(self, email: str, password: str) -> None:
        self.email_input.fill(email)
        self.password_input.fill(password)
        self.login_button.click()

    @allure.step("Submit the login form with both fields empty")
    def submit_empty(self) -> None:
        self.login_button.click()
