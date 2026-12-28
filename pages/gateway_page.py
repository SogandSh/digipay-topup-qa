"""Bank gateway page. Tests cancel here and never complete payment."""

from playwright.sync_api import Page, expect

from pages.base_page import BasePage


class GatewayPage(BasePage):
    HOST = "bpm.shaparak.ir"

    def __init__(self, page: Page) -> None:
        super().__init__(page)

    def wait_until_loaded(self) -> None:
        self.page.wait_for_url(f"**{self.HOST}**")
        expect(self.page.get_by_role("button", name="انصراف")).to_be_visible()

    def cancel(self) -> None:
        self.page.get_by_role("button", name="انصراف").click()
