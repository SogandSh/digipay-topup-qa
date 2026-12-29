"""Shared pytest fixtures for Digipay top-up tests."""

import hashlib
import logging
from pathlib import Path
from typing import Any

import pytest
from playwright.sync_api import BrowserContext, Page
from utils.config import Settings, get_settings
from utils.session import IPHONE_UA, ensure_logged_in

pytest_plugins = ["steps.topup_steps", "steps.designed_topup_steps"]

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


@pytest.fixture
def scenario_data() -> dict[str, Any]:
    return {}


@pytest.fixture
def output_path(pytestconfig: pytest.Config, request: pytest.FixtureRequest) -> str:
    """Keep Playwright artifact folders short enough for Windows MAX_PATH."""
    output_dir = Path(pytestconfig.getoption("--output")).absolute()
    node_hash = hashlib.sha1(request.node.nodeid.encode("utf-8")).hexdigest()[:10]
    safe_name = "".join(
        ch if ch.isascii() and (ch.isalnum() or ch in "-_") else "-"
        for ch in request.node.name
    )
    safe_name = "-".join(part for part in safe_name.split("-") if part)[:48]
    return str(output_dir / f"{safe_name}-{node_hash}")
