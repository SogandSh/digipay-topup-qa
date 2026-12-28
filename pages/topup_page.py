"""Top-up mini-app: phone, operator, SIM type, and amount."""

from playwright.sync_api import Page, expect

from pages.base_page import BasePage
from utils.ui import fill_angular_input


class TopUpPage(BasePage):
    PATH = "/top-up"

    def __init__(self, page: Page, base_url: str) -> None:
        super().__init__(page)
        self.base_url = base_url

    def open(self) -> None:
        self.page.goto(f"{self.base_url}{self.PATH}", wait_until="domcontentloaded")
        expect(self.page.get_by_role("button", name="خرید شارژ")).to_be_visible()

    def phone_input(self):
        return self.page.get_by_role("textbox", name="شماره همراه")

    def fill_phone(self, phone: str) -> None:
        fill_angular_input(self.phone_input(), phone)

    def click_own_number(self) -> None:
        self.page.get_by_text("خودم", exact=True).click()

    def select_operator(self, operator_name: str) -> None:
        self.page.get_by_text(operator_name, exact=True).click()

    def operator_names(self) -> list[str]:
        names = []
        for name in ["همراه اول", "ایرانسل", "رایتل", "شاتل‌موبایل"]:
            if self.page.get_by_text(name, exact=True).count():
                names.append(name)
        return names

    def buy_button(self):
        return self.page.get_by_role("button", name="خرید شارژ")

    def start_purchase(self) -> None:
        self.buy_button().click()
        expect(self.page.get_by_text("انتخاب نوع سیم‌کارت")).to_be_visible()

    def select_sim_type(self, sim_type: str) -> None:
        expect(self.page.get_by_text("انتخاب نوع سیم‌کارت")).to_be_visible()
        self.page.get_by_text(sim_type, exact=True).click()

    def select_amount(self, amount_label: str) -> None:
        expect(self.page.get_by_text("مبلغ شارژ")).to_be_visible()
        self.page.get_by_text(amount_label, exact=True).click()

    def fill_custom_amount(self, amount: str) -> None:
        fill_angular_input(self.page.get_by_label("مبلغ دلخواه (ریال)"), amount)

    def continue_to_confirm(self) -> None:
        self.page.get_by_role("button", name="ادامه").click()
        self.page.wait_for_url("**/top-up/confirm**")
