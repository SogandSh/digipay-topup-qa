"""BDD steps for the fixed Digipay top-up flow."""

from __future__ import annotations

from typing import Any

from playwright.sync_api import Page, expect
from pytest_bdd import given, then, when

from pages.confirm_page import ConfirmPage
from pages.gateway_page import GatewayPage
from pages.hub_page import HubPage
from pages.receipt_page import ReceiptPage
from pages.topup_page import TopUpPage
from test_data.topup import (
    DEFAULT_AMOUNT_LABEL,
    DEFAULT_AMOUNT_RIAL,
    DIRECT_CHARGE_LABEL,
    DIRECT_CHARGE_TYPE,
    INTERNET_GATEWAY_LABEL,
    IRANCELL_OPERATOR_ID,
    OPERATORS,
    POSTPAID_CELL_NUMBER_TYPE,
)
from utils.api import (
    JsonRouteCapture,
    assert_keys,
    assert_status,
    assert_success_result,
    request_json,
    response_json,
    wait_for_response,
)
from utils.config import Settings
from utils.text import only_digits


@given("the user is logged in")
def user_is_logged_in(logged_in_page: Page) -> None:
    expect(logged_in_page.get_by_text("خدمات", exact=True).last).to_be_visible()


@when("the user opens the top-up mini-app")
def open_topup_mini_app(
    logged_in_page: Page,
    settings: Settings,
    scenario_data: dict[str, Any],
) -> None:
    hub = HubPage(logged_in_page, settings.base_url)
    hub.open_from_nav()
    response = wait_for_response(
        logged_in_page,
        "/top-ups/operators",
        hub.open_topup,
        method="GET",
    )
    scenario_data["operators_response"] = response


@then("the operator list matches the operators API")
def operator_list_matches_api(logged_in_page: Page, scenario_data: dict[str, Any]) -> None:
    response = scenario_data["operators_response"]
    assert_status(response, 200)
    payload = response_json(response)
    assert_success_result(payload)
    assert_keys(payload, ["topUpOperators"])
    api_names = [item["description"] for item in payload["topUpOperators"]]
    ui_names = TopUpPage(logged_in_page, "").operator_names()
    assert api_names == OPERATORS
    assert ui_names == api_names
    for item in payload["topUpOperators"]:
        assert isinstance(item["description"], str)
        assert isinstance(item["operatorId"], str)


@when("the user starts an Irancell postpaid top-up")
def start_irancell_postpaid_topup(
    logged_in_page: Page,
    settings: Settings,
    scenario_data: dict[str, Any],
) -> None:
    topup = TopUpPage(logged_in_page, settings.base_url)
    topup.fill_phone(settings.topup_phone)
    topup.select_operator("ایرانسل")
    topup.start_purchase()
    topup.select_sim_type("دائمی")
    topup.select_amount(DEFAULT_AMOUNT_LABEL)

    def is_ticket(response) -> bool:
        return "/app-pay/ticket" in response.url and response.request.method == "POST"

    def is_features(response) -> bool:
        return "/app-pay/features" in response.url and response.request.method == "POST"

    with logged_in_page.expect_response(is_ticket) as ticket_pending:
        with logged_in_page.expect_response(is_features) as features_pending:
            topup.continue_to_confirm()
            ConfirmPage(logged_in_page).wait_until_loaded()

    scenario_data["ticket_response"] = ticket_pending.value
    scenario_data["features_response"] = features_pending.value


@then("the confirm page shows amount, charge type, and phone number")
def confirm_page_shows_topup_details(logged_in_page: Page, settings: Settings) -> None:
    body = logged_in_page.locator("body").inner_text()
    assert DEFAULT_AMOUNT_LABEL in body
    assert DIRECT_CHARGE_LABEL in body
    assert only_digits(settings.topup_phone) in only_digits(body)
    expect(logged_in_page.get_by_text("شارژ ایرانسل")).to_be_visible()


@then("the payment ticket and methods match the selected top-up")
def payment_ticket_and_methods_match(
    settings: Settings,
    scenario_data: dict[str, Any],
) -> None:
    ticket_response = scenario_data["ticket_response"]
    features_response = scenario_data["features_response"]

    assert_status(ticket_response, 200)
    ticket_request = request_json(ticket_response)
    ticket_payload = response_json(ticket_response)
    assert ticket_request["targetedCellNumber"] == settings.topup_phone
    assert ticket_request["operatorId"] == IRANCELL_OPERATOR_ID
    assert ticket_request["chargePackage"]["amount"] == DEFAULT_AMOUNT_RIAL
    assert ticket_request["chargeType"] == DIRECT_CHARGE_TYPE
    assert ticket_request["cellNumberType"] == POSTPAID_CELL_NUMBER_TYPE
    assert_keys(ticket_payload, ["ticket"])
    assert isinstance(ticket_payload["ticket"], str) and ticket_payload["ticket"]

    assert_status(features_response, 200)
    features_payload = response_json(features_response)
    assert features_payload["amount"] == DEFAULT_AMOUNT_RIAL
    titles = [item["title"] for item in features_payload["features"]]
    assert INTERNET_GATEWAY_LABEL in titles
    scenario_data["ticket"] = ticket_payload["ticket"]


@when("the user pays through the internet gateway")
def pay_through_internet_gateway(
    logged_in_page: Page,
    scenario_data: dict[str, Any],
) -> None:
    capture = JsonRouteCapture(logged_in_page)
    capture.watch("/app-pay/select")
    confirm = ConfirmPage(logged_in_page)
    confirm.select_internet_gateway()
    confirm.confirm_and_pay()
    GatewayPage(logged_in_page).wait_until_loaded()
    scenario_data["select_capture"] = capture


@then("the payment select response is successful and contains a pay URL")
def payment_select_response_is_successful(scenario_data: dict[str, Any]) -> None:
    capture = scenario_data["select_capture"]
    assert capture.status == 200
    payload = capture.payload
    assert isinstance(payload, dict)
    assert_success_result(payload)
    assert_keys(payload, ["payUrl", "redirectUrl", "ticket", "amount"])
    assert payload["amount"] == DEFAULT_AMOUNT_RIAL
    assert payload["ticket"] == scenario_data["ticket"]
    assert "/top-ups/pay/ipg/" in payload["payUrl"]
    assert payload["redirectUrl"].endswith("/payment/result/top-up")


@when("the user cancels on the bank gateway")
def cancel_on_bank_gateway(logged_in_page: Page) -> None:
    GatewayPage(logged_in_page).cancel()
    ReceiptPage(logged_in_page).wait_until_loaded()


@then("the failed receipt shows the amount and tracking code")
def failed_receipt_shows_amount_and_tracking_code(
    logged_in_page: Page,
    settings: Settings,
) -> None:
    receipt = ReceiptPage(logged_in_page)
    body = receipt.body_text()
    assert "ناموفق" in body
    assert only_digits(settings.topup_phone) in only_digits(body)
    assert str(DEFAULT_AMOUNT_RIAL) in only_digits(body)
    tracking_code = receipt.tracking_code()
    assert tracking_code, "Receipt tracking code was empty"
    assert "app.mydigipay.com" in logged_in_page.url
