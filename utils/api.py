"""Helpers for asserting API traffic produced by the UI."""

from collections.abc import Callable
from typing import Any

from playwright.sync_api import Page, Response


def wait_for_response(
    page: Page,
    url_part: str,
    action: Callable[[], None],
    method: str | None = None,
) -> Response:
    def matches(response: Response) -> bool:
        if url_part not in response.url:
            return False
        if method and response.request.method != method:
            return False
        return True

    with page.expect_response(matches) as pending:
        action()
    return pending.value


def response_json(response: Response) -> Any:
    return response.json()


def assert_status(response: Response, expected: int) -> None:
    assert response.status == expected, (
        f"Expected HTTP {expected} for {response.url}, got {response.status}"
    )


def assert_keys(payload: dict[str, Any], keys: list[str]) -> None:
    missing = [key for key in keys if key not in payload]
    assert not missing, f"Missing keys {missing} in {payload}"
