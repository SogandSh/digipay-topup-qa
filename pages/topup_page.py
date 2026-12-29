"""Top-up mini-app: phone, operator, SIM type, and amount."""

from playwright.sync_api import Page, expect

from pages.base_page import BasePage
from test_data.topup import AMAZING_CHARGE_LABEL, OPERATORS, UNSUPPORTED_PHONE_MESSAGE
from utils.ui import fill_angular_input


class TopUpPage(BasePage):
    PATH = "/top-up"

    def __init__(self, page: Page, base_url: str) -> None:
        super().__init__(page)
        self.base_url = base_url

    def open(self) -> None:
        self.page.goto(f"{self.base_url}{self.PATH}", wait_until="domcontentloaded")
        expect(self.phone_input()).to_be_visible(timeout=30000)
        expect(self.page.get_by_role("button", name="خرید شارژ")).to_be_visible(timeout=30000)
        self.page.wait_for_timeout(500)

    def phone_input(self):
        return self.page.get_by_role("textbox", name="شماره همراه")

    def fill_phone(self, phone: str) -> None:
        fill_angular_input(self.phone_input(), phone)

    def type_phone(self, phone: str) -> None:
        box = self.phone_input()
        expect(box).to_be_editable()
        for _ in range(3):
            self._clear_phone(box)
            if phone:
                box.press_sequentially(phone, delay=20)
            current = box.input_value()
            if phone.isascii() and (phone.isdigit() or phone == ""):
                if current == phone:
                    return
            else:
                return
        if phone.isascii() and (phone.isdigit() or phone == ""):
            expect(box).to_have_value(phone)

    def _clear_phone(self, box) -> None:
        box.click()
        box.press("Control+A")
        box.press("Backspace")
        if box.input_value():
            fill_angular_input(box, "")
            box.click()
            box.press("Control+A")
            box.press("Backspace")

    def phone_value(self) -> str:
        return self.phone_input().input_value()

    def click_own_number(self) -> None:
        self.page.get_by_text("خودم", exact=True).click()

    def select_operator(self, operator_name: str) -> None:
        self.page.get_by_text(operator_name, exact=True).click()

    def operator_names(self) -> list[str]:
        names = []
        for name in OPERATORS:
            if self.page.get_by_text(name, exact=True).count():
                names.append(name)
        return names

    def selected_operator(self) -> str:
        return self.page.evaluate(
            """(names) => {
              const nodes = [...document.querySelectorAll('span, div, button')];
              for (const name of names) {
                const el = nodes.find(n => (n.innerText || '').trim() === name);
                if (!el) continue;
                const parent = el.closest('div, button, li') || el;
                if ((parent.className || '').includes('border-color-brand')) return name;
              }
              return '';
            }""",
            OPERATORS,
        )

    def buy_button(self):
        return self.page.get_by_role("button", name="خرید شارژ")

    def continue_button(self):
        return self.page.get_by_role("button", name="ادامه")

    def start_purchase(self) -> None:
        self.buy_button().click()
        expect(self.page.locator(".bottom-sheet-container")).to_be_visible()

    def sim_sheet_visible(self) -> bool:
        sheet = self.page.get_by_text("انتخاب نوع سیم‌کارت")
        return bool(sheet.count() and sheet.first.is_visible())

    def amount_sheet_visible(self) -> bool:
        sheet = self.page.get_by_text("مبلغ شارژ")
        return bool(sheet.count() and sheet.first.is_visible())

    def select_sim_type(self, sim_type: str) -> None:
        expect(self.page.get_by_text("انتخاب نوع سیم‌کارت")).to_be_visible()
        self.page.get_by_text(sim_type, exact=True).click()
        expect(self.page.get_by_text("مبلغ شارژ")).to_be_visible()

    def select_amount(self, amount_label: str) -> None:
        expect(self.page.get_by_text("مبلغ شارژ")).to_be_visible()
        self.page.get_by_text(amount_label, exact=True).click()

    def amount_labels(self) -> list[str]:
        expect(self.page.get_by_text("مبلغ شارژ")).to_be_visible()
        labels = []
        for item in self.page.locator(".bottom-sheet-container .amount").all():
            text = " ".join(item.inner_text().split())
            if text:
                labels.append(text)
        return labels

    def custom_amount_input(self):
        return self.page.get_by_label("مبلغ دلخواه (ریال)")

    def custom_amount_visible(self) -> bool:
        field = self.custom_amount_input()
        return bool(field.count() and field.first.is_visible())

    def fill_custom_amount(self, amount: str) -> None:
        field = self.custom_amount_input()
        field.click()
        field.fill("")
        field.press_sequentially(amount, delay=20)

    def enable_amazing_charge(self) -> None:
        expect(self.page.get_by_text(AMAZING_CHARGE_LABEL)).to_be_visible()
        toggle = self.page.locator(".bottom-sheet-container .dg-slide-toggle")
        toggle.click()
        expect(self.page.locator(".bottom-sheet-container input[type=checkbox]")).to_be_checked()

    def sheet_text(self) -> str:
        return self.page.locator(".bottom-sheet-container").inner_text()

    def unsupported_phone_message(self):
        return self.page.get_by_text(UNSUPPORTED_PHONE_MESSAGE, exact=True)

    def visible_error(self, message: str):
        return self.page.get_by_text(message)

    def continue_to_confirm(self) -> None:
        self.continue_button().click()
        self.page.wait_for_url("**/top-up/confirm**")

    def click_continue(self) -> None:
        self.continue_button().click()
