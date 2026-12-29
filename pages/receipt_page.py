"""Failed top-up receipt after cancelling at the bank gateway."""

import re

from playwright.sync_api import Page, expect

from pages.base_page import BasePage
from utils.text import only_digits


class ReceiptPage(BasePage):
    PATH_PART = "/payment/result/top-up"

    def __init__(self, page: Page) -> None:
        super().__init__(page)

    def wait_until_loaded(self) -> None:
        self.page.wait_for_url(f"**{self.PATH_PART}**")
        expect(self.page.get_by_text("ناموفق")).to_be_visible()
        expect(self.page.get_by_text("کد رهگیری")).to_be_visible()

    def tracking_code(self) -> str:
        text = self.body_text()
        after = text.split("کد رهگیری", 1)[1]
        match = re.search(r"\d{8,}", only_digits(after[:80]))
        return match.group(0) if match else ""
