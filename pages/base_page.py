"""Shared page helpers."""

from playwright.sync_api import Page


class BasePage:
    def __init__(self, page: Page) -> None:
        self.page = page

    def body_text(self) -> str:
        return self.page.locator("body").inner_text()
