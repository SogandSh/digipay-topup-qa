"""Failed top-up receipt after cancelling at the bank gateway."""

from playwright.sync_api import Page, expect

from pages.base_page import BasePage


class ReceiptPage(BasePage):
    PATH_PART = "/payment/result/top-up"

    def __init__(self, page: Page) -> None:
        super().__init__(page)

    def wait_until_loaded(self) -> None:
        self.page.wait_for_url(f"**{self.PATH_PART}**")
        expect(self.page.get_by_text("ناموفق")).to_be_visible()
        expect(self.page.get_by_text("کد رهگیری")).to_be_visible()
