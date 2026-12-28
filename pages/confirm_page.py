"""Top-up confirmation and payment method page."""

from playwright.sync_api import Page, expect

from pages.base_page import BasePage
from test_data.topup import INTERNET_GATEWAY_LABEL


class ConfirmPage(BasePage):
    def __init__(self, page: Page) -> None:
        super().__init__(page)

    def wait_until_loaded(self) -> None:
        expect(self.page.get_by_text("روش پرداخت")).to_be_visible()
        expect(self.page.get_by_text("مبلغ شارژ")).to_be_visible()
        expect(self.page.get_by_text("نوع شارژ")).to_be_visible()
        expect(self.page.get_by_text("شماره همراه")).to_be_visible()

    def select_internet_gateway(self) -> None:
        self.page.get_by_text(INTERNET_GATEWAY_LABEL, exact=True).click()
        expect(self.page.get_by_role("button", name="تایید و پرداخت")).to_be_visible()

    def confirm_and_pay(self) -> None:
        self.page.get_by_role("button", name="تایید و پرداخت").click()
