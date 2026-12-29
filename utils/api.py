"""Helpers for asserting API traffic produced by the UI."""

import json
from collections.abc import Callable
from typing import Any

from playwright.sync_api import Page, Response, Route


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


def request_json(response: Response) -> Any:
    payload = response.request.post_data
    if not payload:
        return None
    return json.loads(payload)


def assert_status(response: Response, expected: int) -> None:
    assert response.status == expected, (
        f"Expected HTTP {expected} for {response.url}, got {response.status}"
    )


def assert_keys(payload: dict[str, Any], keys: list[str]) -> None:
    missing = [key for key in keys if key not in payload]
    assert not missing, f"Missing keys {missing} in {payload}"


def assert_success_result(payload: dict[str, Any]) -> None:
    result = payload.get("result")
    assert isinstance(result, dict), f"Missing result object in {payload}"
    assert result.get("status") == 0, f"Expected result.status 0, got {result}"
    assert result.get("title") == "SUCCESS", f"Expected SUCCESS title, got {result}"
    assert isinstance(result.get("status"), int), f"result.status must be int, got {result}"
    assert isinstance(result.get("title"), str), f"result.title must be str, got {result}"
    assert isinstance(result.get("message"), str), f"result.message must be str, got {result}"
    assert isinstance(result.get("level"), str), f"result.level must be str, got {result}"


def assert_str(payload: dict[str, Any], key: str) -> str:
    value = payload.get(key)
    assert isinstance(value, str) and value, f"{key} must be a non-empty string, got {value!r}"
    return value


def assert_int(payload: dict[str, Any], key: str) -> int:
    value = payload.get(key)
    assert isinstance(value, int) and not isinstance(value, bool), (
        f"{key} must be an int, got {value!r}"
    )
    return value


def fulfill_json(route: Route, status: int, payload: dict[str, Any]) -> None:
    route.fulfill(status=status, content_type="application/json", json=payload)


class JsonRouteCapture:
    """Read a JSON response body even if the page navigates away immediately."""

    def __init__(self, page: Page) -> None:
        self.page = page
        self.status: int | None = None
        self.payload: dict[str, Any] | None = None

    def watch(self, url_part: str) -> None:
        def handle(route: Route) -> None:
            response = route.fetch()
            body = response.body()
            self.status = response.status
            self.payload = json.loads(body) if body else None
            route.fulfill(response=response, body=body)

        self.page.route(f"**{url_part}**", handle)
