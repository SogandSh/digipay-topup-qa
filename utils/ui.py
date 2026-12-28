"""UI helpers for Digipay Angular inputs."""

from playwright.sync_api import Locator


def fill_angular_input(locator: Locator, value: str) -> None:
    """Set an input value and fire the events Angular listens to."""
    locator.evaluate(
        """(el, nextValue) => {
          el.focus();
          el.value = nextValue;
          el.dispatchEvent(new Event('input', { bubbles: true }));
          el.dispatchEvent(new Event('change', { bubbles: true }));
        }""",
        value,
    )
