import allure
from playwright.sync_api import Page


def attach_evidence(page: Page, title: str) -> None:
    """Attach a named full-page screenshot to the Allure report.

    Defect tests call this immediately before their expectedly-failing
    assertion: strict-xfail outcomes are reported as skips (`wasxfail`), so
    the on-failure screenshot hook in conftest never fires for them — the
    buggy state must be captured in the test body.
    """
    allure.attach(
        page.screenshot(full_page=True),
        name=title,
        attachment_type=allure.attachment_type.PNG,
    )
