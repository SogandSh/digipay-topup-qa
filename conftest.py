"""Shared pytest fixtures for Digipay top-up tests."""

import logging

import pytest
from playwright.sync_api import BrowserContext, Page

from utils.config import Settings, get_settings
from utils.session import IPHONE_UA, ensure_logged_in

logging.basicConfig(level=logging.INFO)


@pytest.fixture(scope="session")
def settings() -> Settings:
    return get_settings()


@pytest.fixture
def browser_context_args(browser_context_args: dict, settings: Settings) -> dict:
    context_args = {
        **browser_context_args,
        "viewport": {"width": 390, "height": 844},
        "user_agent": IPHONE_UA,
        "is_mobile": True,
        "has_touch": True,
    }
    if settings.storage_state_path.exists():
        context_args["storage_state"] = str(settings.storage_state_path)
    return context_args


@pytest.fixture
def logged_in_page(page: Page, context: BrowserContext, settings: Settings) -> Page:
    ensure_logged_in(page, context, settings)
    return page
