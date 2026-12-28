"""Services hub that contains the top-up entry point."""

from playwright.sync_api import Page, expect

from components.bottom_nav import BottomNav
from pages.base_page import BasePage


class HubPage(BasePage):
    PATH = "/hub"

    def __init__(self, page: Page, base_url: str) -> None:
        super().__init__(page)
        self.base_url = base_url
        self.nav = BottomNav(page)

    def open_from_nav(self) -> None:
        self.nav.open_services()
        self.page.wait_for_url("**/hub")
        expect(self.page.get_by_text("خرید شارژ", exact=True)).to_be_visible(timeout=15000)

    def open_topup(self) -> None:
        self.page.get_by_text("خرید شارژ", exact=True).click()
        self.page.wait_for_url("**/top-up")
