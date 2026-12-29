"""Bottom navigation on the logged-in Digipay app."""

from playwright.sync_api import Page


class BottomNav:
    def __init__(self, page: Page) -> None:
        self.page = page

    def open_services(self) -> None:
        self.page.locator("lib-bottom-navigation-item").filter(has_text="خدمات").click()
