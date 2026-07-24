import allure
from playwright.sync_api import Page

from models.product import Product


class ProductFormModal:
    """The Add/Edit Product modal on the dashboard."""

    def __init__(self, page: Page) -> None:
        self.root = page.locator("#productModal")
        self.title = page.locator("#modalTitle")
        self.name_input = page.get_by_test_id("product-name")
        self.description_input = page.get_by_test_id("product-description")
        self.price_input = page.get_by_test_id("product-price")
        self.category_select = page.get_by_test_id("product-category")
        self.stock_input = page.get_by_test_id("product-stock")
        self.save_button = page.get_by_test_id("save-product-button")
        self.close_button = page.get_by_test_id("modal-close")

    @allure.step("Fill the product form and save")
    def fill_and_save(self, product: Product) -> None:
        self.name_input.fill(product.name)
        self.description_input.fill(product.description)
        self.price_input.fill(str(product.price))
        self.category_select.select_option(product.category)
        self.stock_input.fill(str(product.stock))
        self.save_button.click()
