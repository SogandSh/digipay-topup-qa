"""Login page: phone number, then 6-digit SMS OTP."""

from playwright.sync_api import Page, expect

from pages.base_page import BasePage
from utils.ui import fill_angular_input


class LoginPage(BasePage):
    PATH = "/auth/login"

    def __init__(self, page: Page, base_url: str) -> None:
        super().__init__(page)
        self.base_url = base_url

    def open(self) -> None:
        self.page.goto(f"{self.base_url}{self.PATH}", wait_until="domcontentloaded")
        expect(self.page.get_by_text("خوش آمدید!")).to_be_visible()

    def submit_phone(self, phone: str) -> None:
        fill_angular_input(self.page.locator("input").first, phone)
        continue_button = self.page.get_by_role("button", name="قبول شرایط و ادامه")
        expect(continue_button).to_be_enabled()
        continue_button.click()
        expect(self.page.get_by_text("کد فعال‌سازی به شماره شما ارسال شد.")).to_be_visible()

    def submit_otp(self, otp: str) -> None:
        digits = otp.strip()
        if len(digits) != 6 or not digits.isdigit():
            raise ValueError("OTP must be a 6-digit code")
        for index, digit in enumerate(digits):
            self.page.locator(f"#otp-{index}").fill(digit)
        confirm = self.page.get_by_role("button", name="تایید و ادامه")
        expect(confirm).to_be_enabled()
        confirm.click()
