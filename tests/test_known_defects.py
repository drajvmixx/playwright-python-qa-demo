"""Executable evidence for defects documented in BUGS.md.

Convention: each test asserts the CORRECT behavior and is marked
xfail(strict=True) with its BUG-ID. The suite stays green while the report
carries proof: a named screenshot of the buggy state is attached in-body right
before the failing assertion (strict-xfail results report as skips, so the
on-failure hook cannot capture them). If the app is ever fixed, strict xfail
turns the unexpected pass into a suite failure, signalling the mark — and the
bug report — should be retired. Run with --runxfail to see the real failures.
"""

import re

import allure
import pytest
from playwright.sync_api import expect

from config import SEEDED_PRODUCT_COUNT
from models.product import Product
from pages.dashboard_page import DashboardPage
from pages.login_page import LoginPage
from utils.reporting import attach_evidence

pytestmark = [allure.feature("Known defects"), pytest.mark.defect]

XSS_PAYLOAD = '<img src=x onerror="window.__xss_executed = true">'


@allure.tag("BUG-01")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.xfail(
    strict=True, reason="BUG-01: login succeeds when credential fields are empty"
)
def test_login_with_empty_credentials_is_rejected(login_page: LoginPage) -> None:
    login_page.submit_empty()

    # Let the (buggy) redirect land so the evidence shows where the user ends up.
    login_page.page.wait_for_load_state()
    attach_evidence(login_page.page, "Where the user lands after an empty-credential submit")

    # Headline proof: an empty submit must not reach the authenticated dashboard.
    expect(login_page.page).to_have_url(re.compile(r"/index\.html$"))
    expect(
        login_page.error_message, "an empty submit must show a validation error"
    ).to_be_visible()


@allure.tag("BUG-02")
@allure.severity(allure.severity_level.BLOCKER)
@pytest.mark.xfail(
    strict=True,
    reason="BUG-02: edit writes to the adjacent product (off-by-one), silently "
    "corrupting an unrelated record while leaving the edited one unchanged",
)
def test_edit_updates_only_the_target_product(dashboard_page: DashboardPage) -> None:
    target = "Wireless Mouse"  # seeded id 1
    neighbor = "Cotton T-Shirt"  # seeded id 2 — must not be affected
    updated = Product.unique()

    dashboard_page.edit_product(target, updated)

    attach_evidence(dashboard_page.page, f"Inventory after editing '{target}'")

    expect(
        dashboard_page.card_by_name(neighbor),
        "editing one product must not erase another",
    ).to_be_visible()
    expect(dashboard_page.card_by_name(updated.name)).to_be_visible()
    expect(dashboard_page.card_by_name(target)).to_have_count(0)


@allure.tag("BUG-03")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.xfail(
    strict=True, reason="BUG-03: delete confirms but never removes the product"
)
def test_deleted_product_is_removed_from_inventory(
    dashboard_page: DashboardPage,
) -> None:
    target = "Table Lamp"

    dashboard_page.delete_product(target)

    attach_evidence(dashboard_page.page, f"Inventory after deleting '{target}'")

    expect(
        dashboard_page.card_by_name(target), "a deleted product must disappear"
    ).to_have_count(0)
    expect(dashboard_page.product_cards).to_have_count(SEEDED_PRODUCT_COUNT - 1)


@allure.tag("BUG-04")
@allure.severity(allure.severity_level.NORMAL)
@pytest.mark.xfail(
    strict=True, reason="BUG-04: product form accepts a negative price"
)
def test_negative_price_is_rejected(dashboard_page: DashboardPage) -> None:
    product = Product.unique(price=-10.00)

    dashboard_page.add_product(product)

    attach_evidence(dashboard_page.page, "Inventory after submitting a negative price")

    expect(
        dashboard_page.card_by_name(product.name),
        "a product with a negative price must not be accepted",
    ).to_have_count(0)


@allure.tag("BUG-05")
@allure.severity(allure.severity_level.NORMAL)
@pytest.mark.xfail(strict=True, reason="BUG-05: search is case-sensitive")
def test_search_is_case_insensitive(dashboard_page: DashboardPage) -> None:
    # The probe must isolate casing: 'WIRELESS' appears in no product name or
    # description with this casing. A lowercase probe like 'wireless' would
    # silently match the description text and hide the bug.
    dashboard_page.search("WIRELESS")

    attach_evidence(dashboard_page.page, "Results for query 'WIRELESS'")

    expect(
        dashboard_page.card_by_name("Wireless Mouse"),
        "search must match regardless of the query's casing",
    ).to_be_visible()
    expect(dashboard_page.product_cards).to_have_count(1)


@allure.tag("BUG-08")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.xfail(
    strict=True,
    reason="BUG-08: product fields are injected via innerHTML — stored XSS executes",
)
def test_product_name_renders_as_text_not_markup(
    dashboard_page: DashboardPage,
) -> None:
    product = Product.unique(name=XSS_PAYLOAD)

    dashboard_page.add_product(product)

    attach_evidence(
        dashboard_page.page, "Inventory after adding a product with an HTML payload name"
    )

    # Correct behaviour: the payload is escaped and shown as literal text, so no
    # <img> element is injected and the name renders verbatim. Asserting on the
    # injected element is deterministic; the onerror handler also executes
    # against the live app, but it fires only after a failed image load, so it
    # is not a race-free thing to assert on.
    expect(
        dashboard_page.page.locator('.product-card img[src="x"]'),
        "an HTML payload must not be injected as a live element",
    ).to_have_count(0)
    expect(
        dashboard_page.card_by_name(product.name),
        "an HTML payload in the name must be rendered as literal text",
    ).to_be_visible()
