"""Assignment flow 2, Option C: create a product and verify it in the inventory."""

import allure
import pytest
from playwright.sync_api import expect

from config import SEEDED_PRODUCT_COUNT
from models.product import Product
from pages.dashboard_page import DashboardPage

pytestmark = [
    allure.feature("Inventory"),
    allure.story("Add product (Option C)"),
    pytest.mark.smoke,
]


@allure.severity(allure.severity_level.BLOCKER)
def test_add_product_appears_in_inventory(dashboard_page: DashboardPage) -> None:
    product = Product.unique()

    dashboard_page.add_product(product)

    expect(dashboard_page.modal.root).to_be_hidden()
    card = dashboard_page.card_by_name(product.name)
    expect(card).to_be_visible()
    expect(card).to_contain_text(product.display_price)
    expect(card).to_contain_text(product.category)
    expect(card).to_contain_text(f"Stock: {product.stock}")
    expect(dashboard_page.product_cards).to_have_count(SEEDED_PRODUCT_COUNT + 1)


@allure.severity(allure.severity_level.CRITICAL)
def test_new_product_persists_after_reload(dashboard_page: DashboardPage) -> None:
    product = Product.unique()
    dashboard_page.add_product(product)
    expect(dashboard_page.card_by_name(product.name)).to_be_visible()

    dashboard_page.page.reload()

    expect(dashboard_page.card_by_name(product.name)).to_be_visible()
    expect(dashboard_page.product_cards).to_have_count(SEEDED_PRODUCT_COUNT + 1)
