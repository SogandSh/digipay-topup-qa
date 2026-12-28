"""Load Digipay test settings from environment variables."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env", override=True)


def _read(name: str, default: str = "") -> str:
    return os.getenv(name, default).strip()


def _required(name: str) -> str:
    value = _read(name)
    if not value:
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value


class Settings:
    """Runtime settings for the Digipay top-up tests."""

    def __init__(self) -> None:
        self.base_url = _required("DIGIPAY_BASE_URL").rstrip("/")
        self.api_base_url = _required("DIGIPAY_API_BASE_URL").rstrip("/")
        self.phone = _required("DIGIPAY_PHONE")
        self.otp = _read("DIGIPAY_OTP")
        self.topup_phone = _read("TOPUP_PHONE") or self.phone
        self.fake_topup_phone = _read("DIGIPAY_FAKE_TOPUP_PHONE", "09000000000")
        self.access_token = _read("DIGIPAY_ACCESS_TOKEN")
        self.refresh_token = _read("DIGIPAY_REFRESH_TOKEN")
        self.storage_state_path = PROJECT_ROOT / "storage_state.json"
        self.slow_mo_ms = int(_read("SLOW_MO_MS", "500"))


def get_settings() -> Settings:
    return Settings()
