from playwright.sync_api import Page


class BasePage:
    """Minimal shared base: holds the page handle and opens the page's path
    relative to --base-url (resolved by pytest-playwright's context)."""

    path: str = "/"

    def __init__(self, page: Page) -> None:
        self.page = page

    def open(self) -> None:
        self.page.goto(self.path)
