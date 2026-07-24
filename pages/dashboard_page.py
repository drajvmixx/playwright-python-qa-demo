import allure
from playwright.sync_api import Locator, Page

from models.product import Product
from pages.base_page import BasePage
from pages.components.product_form_modal import ProductFormModal


class DashboardPage(BasePage):
    path = "/dashboard.html"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.header = page.get_by_role("heading", name="Product Inventory")
        self.logout_button = page.get_by_test_id("logout-button")
        self.search_input = page.get_by_test_id("search-input")
        self.category_filter = page.get_by_test_id("category-filter")
        self.add_product_button = page.get_by_test_id("add-product-button")
        self.product_cards = page.locator(".product-card")
        self.modal = ProductFormModal(page)

    def card_by_name(self, name: str) -> Locator:
        """Resolve a product card by its exact name.

        Deliberately not testid-based: `edit-button` is duplicated across two
        seeded cards (BUG-07) and the edit defect (BUG-02) can duplicate
        `product-card-<id>` testids too, so the name heading is the only
        reliable key.
        """
        return self.product_cards.filter(
            has=self.page.get_by_role("heading", name=name, exact=True)
        )

    def add_product(self, product: Product) -> None:
        with allure.step(f"Add product '{product.name}'"):
            self.add_product_button.click()
            self.modal.fill_and_save(product)

    def edit_product(self, name: str, updated: Product) -> None:
        with allure.step(f"Edit product '{name}'"):
            self.card_by_name(name).get_by_role("button", name="Edit").click()
            self.modal.fill_and_save(updated)

    def delete_product(self, name: str) -> None:
        with allure.step(f"Delete product '{name}', accepting the confirm dialog"):
            # Register the dialog handler before the click that triggers it.
            self.page.once("dialog", lambda dialog: dialog.accept())
            self.card_by_name(name).get_by_role("button", name="Delete").click()

    @allure.step("Search for '{term}'")
    def search(self, term: str) -> None:
        self.search_input.fill(term)

    @allure.step("Log out")
    def logout(self) -> None:
        self.logout_button.click()
