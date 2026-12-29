"""Login once, then reuse the saved browser session."""

from __future__ import annotations

import logging
import os

from playwright.sync_api import BrowserContext, Page, expect

from pages.login_page import LoginPage
from utils.config import Settings

logger = logging.getLogger(__name__)

IPHONE_UA = (
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) "
    "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 "
    "Mobile/15E148 Safari/604.1"
)


def is_login_page(page: Page) -> bool:
    return "/auth/login" in page.url or page.get_by_text("خوش آمدید!").count() > 0


def wait_for_app_ready(page: Page) -> None:
    page.wait_for_function(
        """() => {
          const text = document.body ? document.body.innerText : '';
          return text.includes('خوش آمدید') || text.includes('خدمات') || location.pathname.includes('/auth/login');
        }""",
        timeout=30000,
    )


def wait_for_logged_in(page: Page) -> None:
    expect(page.get_by_text("خدمات", exact=True).last).to_be_visible(timeout=30000)
    if is_login_page(page):
        raise AssertionError("Digipay redirected back to the login page")


def wait_for_session_check(page: Page) -> None:
    """Digipay may briefly show the app shell, then redirect if the token is invalid."""
    try:
        page.wait_for_url("**/auth/login", timeout=8000)
    except Exception:
        wait_for_logged_in(page)


def _running_in_ci() -> bool:
    return os.getenv("CI", "").strip().lower() in {"1", "true", "yes"}


def login_with_otp(page: Page, settings: Settings) -> None:
    if _running_in_ci():
        raise AssertionError(
            "Saved Digipay session is missing or expired. "
            "Log in locally, refresh STORAGE_STATE_B64, and rerun CI."
        )

    login = LoginPage(page, settings.base_url)
    login.open()
    login.submit_phone(settings.phone)

    if settings.otp:
        logger.info("Submitting OTP from environment")
        login.submit_otp(settings.otp)
    else:
        logger.info("Enter the SMS OTP in the headed browser, then click تایید و ادامه")
        page.wait_for_url(lambda url: "/auth/login" not in url, timeout=120000)

    wait_for_logged_in(page)


def ensure_logged_in(page: Page, context: BrowserContext, settings: Settings) -> None:
    page.goto(settings.base_url, wait_until="domcontentloaded")
    wait_for_app_ready(page)

    wait_for_session_check(page)

    if is_login_page(page):
        logger.info("No valid session found; logging in")
        login_with_otp(page, settings)
    else:
        try:
            wait_for_logged_in(page)
            logger.info("Reused existing Digipay session")
        except AssertionError:
            logger.info("Saved session looks expired; logging in again")
            login_with_otp(page, settings)

    context.storage_state(path=str(settings.storage_state_path))
    logger.info("Saved session to %s", settings.storage_state_path.name)
