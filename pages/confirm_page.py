"""Top-up confirmation and payment method page."""

from urllib.parse import parse_qs, urlparse

from playwright.sync_api import Page, expect

from pages.base_page import BasePage
from test_data.topup import CREDIT_PAY_BUTTON, INTERNET_GATEWAY_LABEL, IPG_PAY_BUTTON


class ConfirmPage(BasePage):
    def __init__(self, page: Page) -> None:
        super().__init__(page)

    def wait_until_loaded(self) -> None:
        expect(self.page.get_by_text("روش پرداخت")).to_be_visible()
        expect(self.page.get_by_text("مبلغ شارژ")).to_be_visible()
        expect(self.page.get_by_text("نوع شارژ")).to_be_visible()
        expect(self.page.get_by_text("شماره همراه")).to_be_visible()

    def ticket(self) -> str:
        query = parse_qs(urlparse(self.page.url).query)
        values = query.get("ticket") or []
        return values[0] if values else ""

    def method(self) -> str:
        query = parse_qs(urlparse(self.page.url).query)
        values = query.get("method") or []
        return values[0] if values else ""

    def select_internet_gateway(self) -> None:
        self.page.get_by_text(INTERNET_GATEWAY_LABEL).click()
        expect(self.page.get_by_role("button", name=IPG_PAY_BUTTON)).to_be_visible()

    def credit_pay_button(self):
        return self.page.get_by_role("button", name=CREDIT_PAY_BUTTON)

    def confirm_and_pay(self) -> None:
        self.page.get_by_role("button", name=IPG_PAY_BUTTON).click()
