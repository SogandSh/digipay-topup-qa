# Design Notes

## Selectors

- Phone field: `get_by_role("textbox", name="شماره همراه")`.
- Buy button: `get_by_role("button", name="خرید شارژ")`. The page title also contains خرید شارژ, so the role+exact name matters.
- Operators and SIM types have no button role. Use `get_by_text(..., exact=True)`.
- Selected operator is detected from the chip class `border-color-brand`.
- Amount chips are `.bottom-sheet-container .amount`.
- Custom amount: `get_by_label("مبلغ دلخواه (ریال)")`.
- Amazing-charge switch: click `.dg-slide-toggle`. The native checkbox is hidden.
- Confirm pay button text changes with the method: `پرداخت سریع با اعتبار` vs `تایید و پرداخت`.
- Unsupported-number text is exact. A hidden «نسخه مرورگر شما پشتیبانی نمی‌شود» banner is always in the DOM.

## Flaky-test prevention

- Open `/top-up` directly in designed tests so each case starts from the same form.
- Type phone and amount with `press_sequentially`. Direct value assignment can skip Angular validation.
- Wait for API responses around the click that triggers them.
- Toast messages disappear quickly; assert them immediately after the ticket response.
- Full-page offline UI leaves the form in the DOM, so use `to_be_visible`.
- Confirm refresh asserts the ticket query, not a new order.
- Never click the default credit pay button. Switch to internet gateway first if a test reaches payment.
- Playwright artifact folders use a short ASCII name plus a hash. Persian scenario ids otherwise exceed the Windows 260-character path limit when videos are saved.
