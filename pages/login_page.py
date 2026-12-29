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
        expect(self.page.get_by_text("خوش آمدید!")).to_be_visible(timeout=30000)

    def submit_phone(self, phone: str) -> None:
        last_error = None
        for attempt in range(3):
            self._dismiss_offline_if_needed()
            self._fill_phone(phone)
            sms_status = self._click_continue_and_read_sms_status()
            if sms_status == 429:
                raise AssertionError(
                    "Digipay rejected the SMS request with HTTP 429 Too Many Requests. "
                    "Wait a few minutes and try login once."
                )
            if self._wait_for_otp_or_offline():
                return
            last_error = self.page.locator("body").inner_text()[:300]
            offline_text = self.page.get_by_text("مشکل دسترسی به اینترنت")
            if not (offline_text.count() and offline_text.first.is_visible()):
                break
            if attempt == 2:
                break
        raise AssertionError(
            "OTP screen did not appear after phone submit. "
            f"Page text: {last_error}"
        )

    def _wait_for_otp_or_offline(self) -> bool:
        otp_text = self.page.get_by_text("کد فعال‌سازی به شماره شما ارسال شد.")
        offline_text = self.page.get_by_text("مشکل دسترسی به اینترنت")
        for _ in range(20):
            if otp_text.count() and otp_text.first.is_visible():
                return True
            if offline_text.count() and offline_text.first.is_visible():
                return False
            self.page.wait_for_timeout(500)
        return bool(otp_text.count() and otp_text.first.is_visible())

    def _dismiss_offline_if_needed(self) -> None:
        offline_text = self.page.get_by_text("مشکل دسترسی به اینترنت")
        if not (offline_text.count() and offline_text.first.is_visible()):
            return
        retry = self.page.get_by_role("button", name="تلاش دوباره")
        if retry.count():
            retry.first.click()
        expect(self.page.get_by_text("خوش آمدید!")).to_be_visible(timeout=15000)

    def _fill_phone(self, phone: str) -> None:
        phone_input = self.page.get_by_role("textbox", name="شماره موبایل")
        expect(phone_input).to_be_visible(timeout=15000)
        fill_angular_input(phone_input, phone)
        expect(phone_input).to_have_value(phone)

    def _click_continue_and_read_sms_status(self) -> int | None:
        continue_button = self.page.get_by_role("button", name="قبول شرایط و ادامه")
        expect(continue_button).to_be_enabled(timeout=10000)
        try:
            with self.page.expect_response(
                lambda response: "users/send-sms" in response.url,
                timeout=15000,
            ) as pending:
                continue_button.click()
            return pending.value.status
        except Exception:
            return None

    def submit_otp(self, otp: str) -> None:
        digits = otp.strip()
        if len(digits) != 6 or not digits.isdigit():
            raise ValueError("OTP must be a 6-digit code")
        for index, digit in enumerate(digits):
            self.page.locator(f"#otp-{index}").fill(digit)
        confirm = self.page.get_by_role("button", name="تایید و ادامه")
        expect(confirm).to_be_enabled()
        confirm.click()
