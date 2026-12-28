"""Smoke check that login can create and reuse a saved session."""

from playwright.sync_api import Page, expect

from pages.hub_page import HubPage
from utils.config import Settings


def test_logged_in_session_can_open_topup(logged_in_page: Page, settings: Settings) -> None:
    hub = HubPage(logged_in_page, settings.base_url)
    hub.open_from_nav()
    hub.open_topup()
    expect(logged_in_page.get_by_role("button", name="خرید شارژ")).to_be_visible()
    assert settings.storage_state_path.exists()
