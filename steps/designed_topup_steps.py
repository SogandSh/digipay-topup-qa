"""BDD steps for designed Digipay top-up scenarios."""

from __future__ import annotations

from typing import Any

from playwright.sync_api import Page, expect
from pytest_bdd import given, parsers, then, when

from pages.confirm_page import ConfirmPage
from pages.topup_page import TopUpPage
from test_data.topup import (
    AMAZING_CHARGE_TYPE,
    CREDIT_PAY_BUTTON,
    DEFAULT_AMOUNT_LABEL,
    DIRECT_CHARGE_LABEL,
    FAKE_IRANCELL_PHONE,
    IPG_PAY_BUTTON,
    IRANCELL_AMOUNT_FACTOR,
    IRANCELL_MAX_AMOUNT,
    IRANCELL_MIN_AMOUNT,
    OFFLINE_RETRY,
    OFFLINE_TITLE,
    OPERATOR_IDS,
    POSTPAID_CELL_NUMBER_TYPE,
    PROVIDER_ERROR_MESSAGE,
    UNSUPPORTED_PHONE_MESSAGE,
)
from utils.api import (
    assert_int,
    assert_keys,
    assert_status,
    assert_str,
    assert_success_result,
    fulfill_json,
    request_json,
    response_json,
    wait_for_response,
)
from utils.config import Settings
from utils.text import normalize_fa, only_digits, rial_label, to_persian_digits


def _topup(page: Page, settings: Settings) -> TopUpPage:
    return TopUpPage(page, settings.base_url)


def _resolve_phone(phone: str, settings: Settings) -> str:
    if phone in {"ACCOUNT", "ACCOUNT_PREFIX"}:
        return settings.topup_phone
    return phone


def _is_ticket(response) -> bool:
    return "/app-pay/ticket" in response.url and response.request.method == "POST"


def _is_info(response) -> bool:
    return "/top-ups/info/" in response.url and response.request.method == "GET"


def _is_operators(response) -> bool:
    return "/top-ups/operators" in response.url and response.request.method == "GET"


@given("the designed top-up page is open")
def designed_topup_page_is_open(
    logged_in_page: Page,
    settings: Settings,
    scenario_data: dict[str, Any],
) -> None:
    topup = _topup(logged_in_page, settings)
    response = wait_for_response(logged_in_page, "/top-ups/operators", topup.open, method="GET")
    scenario_data["operators_response"] = response
    scenario_data["ticket_posts"] = []
    scenario_data["select_posts"] = []

    def on_request(request) -> None:
        if request.method != "POST":
            return
        if "/app-pay/ticket" in request.url:
            scenario_data["ticket_posts"].append(request.url)
        if "/app-pay/select" in request.url:
            scenario_data["select_posts"].append(request.url)

    logged_in_page.on("request", on_request)


@given("the ticket API returns a provider error")
def ticket_api_returns_provider_error(logged_in_page: Page, scenario_data: dict[str, Any]) -> None:
    payload = {
        "result": {
            "title": "TOP_UP_PROVIDER_EXCEPTION",
            "status": 4003,
            "message": PROVIDER_ERROR_MESSAGE,
            "level": "WARN",
        }
    }

    def handle(route) -> None:
        scenario_data["mocked_ticket_status"] = 422
        scenario_data["mocked_ticket_payload"] = payload
        fulfill_json(route, 422, payload)

    logged_in_page.route("**/app-pay/ticket", handle)


@given("the ticket API is aborted")
def ticket_api_is_aborted(logged_in_page: Page, scenario_data: dict[str, Any]) -> None:
    scenario_data["ticket_aborted"] = True
    logged_in_page.route("**/app-pay/ticket", lambda route: route.abort())


@when(parsers.parse('the user types phone "{phone}"'))
def user_types_phone(
    logged_in_page: Page,
    settings: Settings,
    phone: str,
) -> None:
    resolved = _resolve_phone(phone, settings)
    if phone == "ACCOUNT_PREFIX":
        resolved = settings.topup_phone[:4]
    topup = _topup(logged_in_page, settings)
    topup.type_phone(resolved)
    if resolved.startswith("021"):
        topup.phone_input().blur()
    logged_in_page.wait_for_timeout(600)


@when("the user types a 10-digit top-up phone")
def user_types_short_phone(logged_in_page: Page, settings: Settings) -> None:
    _topup(logged_in_page, settings).type_phone(settings.topup_phone[:10])
    logged_in_page.wait_for_timeout(400)


@when("the user taps the own-number shortcut")
def user_taps_own_number(logged_in_page: Page, settings: Settings) -> None:
    topup = _topup(logged_in_page, settings)
    topup.type_phone("")
    topup.click_own_number()
    logged_in_page.wait_for_timeout(400)


@when("the user types the top-up phone with Persian digits")
def user_types_persian_phone(logged_in_page: Page, settings: Settings) -> None:
    _topup(logged_in_page, settings).type_phone(to_persian_digits(settings.topup_phone))
    logged_in_page.wait_for_timeout(400)


@when(parsers.parse('the user selects operator "{operator}"'))
def user_selects_operator(logged_in_page: Page, settings: Settings, operator: str) -> None:
    _topup(logged_in_page, settings).select_operator(operator)


@when("the user starts the purchase")
def user_starts_purchase(
    logged_in_page: Page,
    settings: Settings,
    scenario_data: dict[str, Any],
) -> None:
    topup = _topup(logged_in_page, settings)
    response = wait_for_response(logged_in_page, "/top-ups/info/", topup.start_purchase, method="GET")
    scenario_data["info_response"] = response


@when(parsers.parse('the user selects SIM type "{sim_type}"'))
def user_selects_sim_type(logged_in_page: Page, settings: Settings, sim_type: str) -> None:
    _topup(logged_in_page, settings).select_sim_type(sim_type)


@when("the user opens Irancell postpaid amounts")
def user_opens_irancell_postpaid_amounts(
    logged_in_page: Page,
    settings: Settings,
    scenario_data: dict[str, Any],
) -> None:
    topup = _topup(logged_in_page, settings)
    topup.type_phone(settings.topup_phone)
    topup.select_operator("ایرانسل")
    response = wait_for_response(
        logged_in_page,
        "/top-ups/info/",
        topup.start_purchase,
        method="GET",
    )
    scenario_data["info_response"] = response
    topup.select_sim_type("دائمی")
    expect(logged_in_page.get_by_text(DEFAULT_AMOUNT_LABEL)).to_be_visible()


@when("the user enables amazing charge")
def user_enables_amazing_charge(logged_in_page: Page, settings: Settings) -> None:
    _topup(logged_in_page, settings).enable_amazing_charge()


@when(parsers.parse('the user enters custom amount "{amount}"'))
def user_enters_custom_amount(logged_in_page: Page, settings: Settings, amount: str) -> None:
    _topup(logged_in_page, settings).fill_custom_amount(amount)
    logged_in_page.wait_for_timeout(300)


@when("the user continues an Irancell postpaid purchase")
def user_continues_irancell_postpaid(
    logged_in_page: Page,
    settings: Settings,
    scenario_data: dict[str, Any],
) -> None:
    topup = _topup(logged_in_page, settings)
    topup.select_operator("ایرانسل")
    topup.start_purchase()
    topup.select_sim_type("دائمی")
    _continue_and_store_ticket(logged_in_page, topup, scenario_data, wait_confirm=True)


@when("the user continues to the confirm page")
def user_continues_to_confirm(
    logged_in_page: Page,
    settings: Settings,
    scenario_data: dict[str, Any],
) -> None:
    topup = _topup(logged_in_page, settings)
    _continue_and_store_ticket(logged_in_page, topup, scenario_data, wait_confirm=True)


@when("the user continues the selected purchase")
def user_continues_selected_purchase(
    logged_in_page: Page,
    settings: Settings,
    scenario_data: dict[str, Any],
) -> None:
    topup = _topup(logged_in_page, settings)
    if scenario_data.get("ticket_aborted"):
        topup.click_continue()
        return
    _continue_and_store_ticket(logged_in_page, topup, scenario_data, wait_confirm=False)


@when("the user double-clicks continue")
def user_double_clicks_continue(
    logged_in_page: Page,
    settings: Settings,
    scenario_data: dict[str, Any],
) -> None:
    topup = _topup(logged_in_page, settings)
    scenario_data["ticket_posts"].clear()
    topup.continue_button().dblclick()
    ConfirmPage(logged_in_page).wait_until_loaded()


@when("the user refreshes the confirm page")
def user_refreshes_confirm_page(
    logged_in_page: Page,
    scenario_data: dict[str, Any],
) -> None:
    confirm = ConfirmPage(logged_in_page)
    scenario_data["ticket_before_refresh"] = confirm.ticket()
    scenario_data["ticket_posts"].clear()
    logged_in_page.reload(wait_until="domcontentloaded")
    confirm.wait_until_loaded()


@when("the user selects the internet gateway")
def user_selects_internet_gateway(logged_in_page: Page, scenario_data: dict[str, Any]) -> None:
    scenario_data["select_posts"].clear()
    ConfirmPage(logged_in_page).select_internet_gateway()


@then(parsers.parse('the selected operator is "{operator}"'))
def selected_operator_is(logged_in_page: Page, settings: Settings, operator: str) -> None:
    expect(_topup(logged_in_page, settings).buy_button()).to_be_enabled()
    topup = _topup(logged_in_page, settings)
    logged_in_page.wait_for_function(
        """(expected) => {
          const names = ['همراه اول', 'ایرانسل', 'رایتل', 'شاتل‌موبایل'];
          const nodes = [...document.querySelectorAll('span, div, button')];
          for (const name of names) {
            const el = nodes.find(n => (n.innerText || '').trim() === name);
            if (!el) continue;
            const parent = el.closest('div, button, li') || el;
            if ((parent.className || '').includes('border-color-brand')) return name === expected;
          }
          return false;
        }""",
        arg=operator,
        timeout=15000,
    )
    assert topup.selected_operator() == operator


@then(parsers.parse('the operators API maps prefix "{prefix}" to "{operator}"'))
def operators_api_maps_prefix(
    settings: Settings,
    scenario_data: dict[str, Any],
    prefix: str,
    operator: str,
) -> None:
    resolved_prefix = settings.topup_phone[:4] if prefix == "ACCOUNT_PREFIX" else prefix
    payload = response_json(scenario_data["operators_response"])
    matched = [
        item
        for item in payload["topUpOperators"]
        if item["description"] == operator
        and any(entry.get("value") == resolved_prefix for entry in item.get("prefixes") or [])
    ]
    assert matched, f"Prefix {resolved_prefix} was not found for {operator}"
    assert matched[0]["operatorId"] == OPERATOR_IDS[operator]


@then("the phone field contains the logged-in number")
def phone_field_contains_login_number(logged_in_page: Page, settings: Settings) -> None:
    assert only_digits(_topup(logged_in_page, settings).phone_value()) == settings.phone


@then("the phone field contains the English top-up phone")
def phone_field_contains_english_phone(logged_in_page: Page, settings: Settings) -> None:
    assert _topup(logged_in_page, settings).phone_value() == settings.topup_phone


@then("the buy button is enabled")
def buy_button_is_enabled(logged_in_page: Page, settings: Settings) -> None:
    expect(_topup(logged_in_page, settings).buy_button()).to_be_enabled()


@then("the buy button is disabled")
def buy_button_is_disabled(logged_in_page: Page, settings: Settings) -> None:
    expect(_topup(logged_in_page, settings).buy_button()).to_be_disabled()


@then("the ticket request contains the English top-up phone")
def ticket_contains_english_phone(settings: Settings, scenario_data: dict[str, Any]) -> None:
    request = request_json(scenario_data["ticket_response"])
    assert request["targetedCellNumber"] == settings.topup_phone
    assert request["cellNumberType"] == POSTPAID_CELL_NUMBER_TYPE


@then(parsers.parse('the info API is called for operator "{operator_id}"'))
def info_api_called_for_operator(scenario_data: dict[str, Any], operator_id: str) -> None:
    response = scenario_data["info_response"]
    assert_status(response, 200)
    assert f"/top-ups/info/{operator_id}" in response.url


@then("the SIM type sheet is visible")
def sim_type_sheet_is_visible(logged_in_page: Page, settings: Settings) -> None:
    assert _topup(logged_in_page, settings).sim_sheet_visible()


@then("the SIM type sheet is hidden")
def sim_type_sheet_is_hidden(logged_in_page: Page, settings: Settings) -> None:
    assert not _topup(logged_in_page, settings).sim_sheet_visible()


@then("the amount sheet is visible")
def amount_sheet_is_visible(logged_in_page: Page, settings: Settings) -> None:
    assert _topup(logged_in_page, settings).amount_sheet_visible()


@then(parsers.parse('the SIM type step is "{needs_sim}"'))
def sim_type_step_matches(
    logged_in_page: Page,
    settings: Settings,
    needs_sim: str,
) -> None:
    topup = _topup(logged_in_page, settings)
    if needs_sim == "yes":
        assert topup.sim_sheet_visible()
        topup.select_sim_type("دائمی")
    else:
        assert not topup.sim_sheet_visible()
        assert topup.amount_sheet_visible()


@then(parsers.parse('the visible amounts match the info API for "{operator}"'))
def visible_amounts_match_info(
    logged_in_page: Page,
    settings: Settings,
    scenario_data: dict[str, Any],
    operator: str,
) -> None:
    payload = response_json(scenario_data["info_response"])
    direct = next(item for item in payload["topUpInfos"] if item["chargeType"] == 2)
    expected = [rial_label(pkg["amount"]) for pkg in direct["chargePackages"]]
    actual = _topup(logged_in_page, settings).amount_labels()
    assert actual == expected
    assert payload["minAmount"] > 0
    assert payload["maxAmount"] >= payload["minAmount"]
    assert OPERATOR_IDS[operator]


@then(parsers.parse('the ticket request uses operator "{operator_id}" and phone "{phone}"'))
def ticket_uses_operator_and_phone(
    scenario_data: dict[str, Any],
    operator_id: str,
    phone: str,
) -> None:
    response = scenario_data["ticket_response"]
    assert_status(response, 200)
    request = request_json(response)
    payload = response_json(response)
    assert request["operatorId"] == operator_id
    assert request["targetedCellNumber"] == phone
    assert isinstance(payload["ticket"], str) and payload["ticket"]


@then(parsers.parse('the confirm page shows charge type "{charge_type}"'))
def confirm_shows_charge_type(logged_in_page: Page, charge_type: str) -> None:
    ConfirmPage(logged_in_page).wait_until_loaded()
    expect(logged_in_page.get_by_text(charge_type, exact=True)).to_be_visible()


@then("the custom amount field is hidden")
def custom_amount_field_is_hidden(logged_in_page: Page, settings: Settings) -> None:
    assert not _topup(logged_in_page, settings).custom_amount_visible()


@then("the ticket request uses charge type 1")
def ticket_uses_amazing_charge_type(scenario_data: dict[str, Any]) -> None:
    request = request_json(scenario_data["ticket_response"])
    assert request["chargeType"] == AMAZING_CHARGE_TYPE


@then("the continue button is enabled")
def continue_button_is_enabled(logged_in_page: Page, settings: Settings) -> None:
    expect(_topup(logged_in_page, settings).continue_button()).to_be_enabled()


@then("the continue button is disabled")
def continue_button_is_disabled(logged_in_page: Page, settings: Settings) -> None:
    expect(_topup(logged_in_page, settings).continue_button()).to_be_disabled()


@then("the unsupported phone message is visible")
def unsupported_phone_message_is_visible(logged_in_page: Page, settings: Settings) -> None:
    expect(_topup(logged_in_page, settings).unsupported_phone_message()).to_be_visible()
    assert UNSUPPORTED_PHONE_MESSAGE


@then("no payment ticket is sent")
def no_payment_ticket_is_sent(logged_in_page: Page, scenario_data: dict[str, Any]) -> None:
    logged_in_page.wait_for_timeout(800)
    assert scenario_data["ticket_posts"] == []


@then("the operators API response has a valid structure")
def operators_api_has_valid_structure(scenario_data: dict[str, Any]) -> None:
    response = scenario_data["operators_response"]
    assert_status(response, 200)
    payload = response_json(response)
    assert_success_result(payload)
    assert_keys(payload, ["topUpOperators"])
    operators = payload["topUpOperators"]
    assert isinstance(operators, list) and operators
    for item in operators:
        assert_str(item, "description")
        assert_str(item, "operatorId")
        assert isinstance(item.get("prefixes"), list) and item["prefixes"]
        for prefix in item["prefixes"]:
            assert_str(prefix, "value")
            assert isinstance(prefix.get("types"), list) and prefix["types"]


@then(parsers.parse('the operators API does not support prefix "{prefix}"'))
def operators_api_does_not_support_prefix(
    scenario_data: dict[str, Any],
    prefix: str,
) -> None:
    payload = response_json(scenario_data["operators_response"])
    supported = [
        entry.get("value")
        for item in payload["topUpOperators"]
        for entry in item.get("prefixes") or []
    ]
    assert prefix not in supported, f"Prefix {prefix} was unexpectedly supported"


@then("the info API returns Irancell amount limits")
def info_api_returns_irancell_amount_limits(scenario_data: dict[str, Any]) -> None:
    response = scenario_data["info_response"]
    assert_status(response, 200)
    assert "/top-ups/info/2" in response.url
    payload = response_json(response)
    assert_success_result(payload)
    assert_keys(payload, ["topUpInfos", "minAmount", "maxAmount", "amountFactor"])
    min_amount = assert_int(payload, "minAmount")
    max_amount = assert_int(payload, "maxAmount")
    amount_factor = assert_int(payload, "amountFactor")
    assert min_amount == IRANCELL_MIN_AMOUNT
    assert max_amount == IRANCELL_MAX_AMOUNT
    assert amount_factor == IRANCELL_AMOUNT_FACTOR
    assert isinstance(payload["topUpInfos"], list) and payload["topUpInfos"]
    direct = next(item for item in payload["topUpInfos"] if item["chargeType"] == 2)
    assert_int(direct, "chargeType")
    assert_str(direct, "description")
    assert isinstance(direct.get("chargePackages"), list) and direct["chargePackages"]
    for package in direct["chargePackages"]:
        assert_int(package, "amount")


@then("the amount range error is visible")
def amount_range_error_is_visible(logged_in_page: Page, settings: Settings) -> None:
    text = normalize_fa(_topup(logged_in_page, settings).sheet_text())
    expected = normalize_fa(
        f"مبلغ وارد شده باید بین {rial_label(IRANCELL_MIN_AMOUNT).replace(' ریال', '')} "
        f"و {rial_label(IRANCELL_MAX_AMOUNT).replace(' ریال', '')} ریال باشد"
    )
    assert expected in text


@then("the amount factor error is visible")
def amount_factor_error_is_visible(logged_in_page: Page, settings: Settings) -> None:
    text = normalize_fa(_topup(logged_in_page, settings).sheet_text())
    expected = normalize_fa(f"مبلغ وارد شده باید مضرب عدد {rial_label(IRANCELL_AMOUNT_FACTOR).replace(' ریال', '')} باشد")
    assert expected in text


@then(parsers.parse("the ticket response status is {status:d}"))
def ticket_response_status_is(scenario_data: dict[str, Any], status: int) -> None:
    if "mocked_ticket_status" in scenario_data:
        assert scenario_data["mocked_ticket_status"] == status
        return
    assert_status(scenario_data["ticket_response"], status)


@then("the ticket result message matches the UI")
def ticket_result_message_matches_ui(
    logged_in_page: Page,
    scenario_data: dict[str, Any],
) -> None:
    if "mocked_ticket_payload" in scenario_data:
        message = scenario_data["mocked_ticket_payload"]["result"]["message"]
    else:
        payload = response_json(scenario_data["ticket_response"])
        message = payload["result"]["message"]
    expect(logged_in_page.get_by_text(message)).to_be_visible()
    assert normalize_fa(message) in normalize_fa(logged_in_page.locator("body").inner_text())


@then("the user stays on the top-up form")
def user_stays_on_topup_form(logged_in_page: Page) -> None:
    assert "/top-up" in logged_in_page.url
    assert "/confirm" not in logged_in_page.url
    expect(logged_in_page.get_by_role("button", name="خرید شارژ")).to_be_visible()


@then("the offline retry page is visible")
def offline_retry_page_is_visible(logged_in_page: Page) -> None:
    expect(logged_in_page.get_by_text(OFFLINE_TITLE)).to_be_visible()
    expect(logged_in_page.get_by_role("button", name=OFFLINE_RETRY)).to_be_visible()


@then("only one ticket request is sent")
def only_one_ticket_request_is_sent(scenario_data: dict[str, Any]) -> None:
    assert len(scenario_data["ticket_posts"]) == 1


@then("the confirm page is open")
def confirm_page_is_open(logged_in_page: Page) -> None:
    ConfirmPage(logged_in_page).wait_until_loaded()
    assert "/top-up/confirm" in logged_in_page.url


@then("the confirm ticket stays the same")
def confirm_ticket_stays_the_same(logged_in_page: Page, scenario_data: dict[str, Any]) -> None:
    confirm = ConfirmPage(logged_in_page)
    assert confirm.ticket()
    assert confirm.ticket() == scenario_data["ticket_before_refresh"]
    expect(logged_in_page.get_by_text(DEFAULT_AMOUNT_LABEL).first).to_be_visible()


@then("no new ticket request is sent after refresh")
def no_new_ticket_after_refresh(scenario_data: dict[str, Any]) -> None:
    assert scenario_data["ticket_posts"] == []


@then("the default pay button is the credit shortcut")
def default_pay_button_is_credit(logged_in_page: Page) -> None:
    expect(logged_in_page.get_by_role("button", name=CREDIT_PAY_BUTTON)).to_be_visible()
    assert ConfirmPage(logged_in_page).method() != "PAYMENT_IPG"


@then("the confirm method is internet payment")
def confirm_method_is_internet_payment(logged_in_page: Page) -> None:
    assert ConfirmPage(logged_in_page).method() == "PAYMENT_IPG"


@then("the pay button is confirm and pay")
def pay_button_is_confirm_and_pay(logged_in_page: Page) -> None:
    expect(logged_in_page.get_by_role("button", name=IPG_PAY_BUTTON)).to_be_visible()


@then("no select request is sent")
def no_select_request_is_sent(logged_in_page: Page, scenario_data: dict[str, Any]) -> None:
    logged_in_page.wait_for_timeout(500)
    assert scenario_data["select_posts"] == []


def _continue_and_store_ticket(
    page: Page,
    topup: TopUpPage,
    scenario_data: dict[str, Any],
    wait_confirm: bool,
) -> None:
    def capture() -> None:
        if wait_confirm:
            topup.continue_to_confirm()
            ConfirmPage(page).wait_until_loaded()
        else:
            topup.click_continue()

    response = wait_for_response(page, "/app-pay/ticket", capture, method="POST")
    scenario_data["ticket_response"] = response
    if wait_confirm:
        scenario_data["ticket"] = ConfirmPage(page).ticket()
