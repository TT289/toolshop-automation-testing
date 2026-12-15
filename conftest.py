"""Pytest configuration, global fixtures, storage_state auth, and Playwright setup."""

from __future__ import annotations

import json
import os
import secrets
import string
from pathlib import Path
from typing import Any, Callable, Generator

import pytest
from dotenv import load_dotenv
from playwright.sync_api import APIRequestContext, Browser, BrowserContext, Page, Playwright

from pages.account_page import AccountPage
from pages.cart_page import CartPage
from pages.contact_page import ContactPage
from pages.home_page import HomePage
from pages.login_page import LoginPage
from pages.product_page import ProductPage
from pages.register_page import RegisterPage

# Load environment variables from .env if present (local development)
load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parent
DATA_DIR = PROJECT_ROOT / "data"


# ---------------------------------------------------------------------------
# Environment Helpers (All URLs come strictly from environment variables)
# ---------------------------------------------------------------------------


def get_base_url() -> str:
    """Return frontend BASE_URL strictly from environment variable (.env or CI)."""
    value = os.getenv("BASE_URL", "").strip()
    if not value:
        raise RuntimeError(
            "BASE_URL environment variable is not set. Copy .env.example to .env or export BASE_URL."
        )
    return value.rstrip("/")


def get_api_url() -> str:
    """Return backend API_URL strictly from environment variable (.env or CI)."""
    value = os.getenv("API_URL", "").strip()
    if not value:
        raise RuntimeError(
            "API_URL environment variable is not set. Copy .env.example to .env or export API_URL."
        )
    return value.rstrip("/")


def get_route_prefix() -> str:
    """Return optional URL route prefix (empty on PROD, '/#' on BUGGY)."""
    return os.getenv("ROUTE_PREFIX", "").rstrip("/")


def is_flat_address_api() -> bool:
    """Detect whether the target API expects legacy flat address fields (BUGGY)."""
    explicit = os.getenv("API_ADDRESS_STYLE", "").strip().lower()
    if explicit == "flat":
        return True
    if explicit == "nested":
        return False
    # Automatically adapt when ROUTE_PREFIX indicates hash-routed BUGGY environment
    return "#" in get_route_prefix()


def generate_strong_password(length: int = 16) -> str:
    """Generate a random strong password that satisfies Toolshop password rules.

    Toolshop rejects passwords appearing in data breach lists (e.g., welcome01).
    Combining random high-entropy characters guarantees uniqueness and complexity.
    """
    alphabet = string.ascii_letters + string.digits
    core = "".join(secrets.choice(alphabet) for _ in range(length - 4))
    return f"Qa!9{core}Zx@"


def build_register_payload(
    email: str | None = None,
    password: str | None = None,
    first_name: str = "Linh",
    last_name: str = "Pham",
    city: str = "Hanoi",
) -> tuple[dict[str, Any], dict[str, str]]:
    """Build a registration JSON payload adapted to PROD (nested) or BUGGY (flat).

    Returns:
        Tuple of (api_payload, user_metadata)
    """
    unique_id = secrets.token_hex(5)
    user_email = email or f"qa_auto_{unique_id}@example.com"
    user_password = password or generate_strong_password()

    metadata = {
        "email": user_email,
        "password": user_password,
        "first_name": first_name,
        "last_name": last_name,
        "full_name": f"{first_name} {last_name}",
        "city": city,
        "state": "HN",
        "country": "VN",
        "postal_code": "10000",
        "street": "123 Automation Way",
        "phone": "0912345678",
        "dob": "1996-04-20",
    }

    if is_flat_address_api():
        payload: dict[str, Any] = {
            "first_name": metadata["first_name"],
            "last_name": metadata["last_name"],
            "address": metadata["street"],
            "city": metadata["city"],
            "state": metadata["state"],
            "country": metadata["country"],
            "postcode": metadata["postal_code"],
            "phone": metadata["phone"],
            "dob": metadata["dob"],
            "email": metadata["email"],
            "password": metadata["password"],
        }
    else:
        payload = {
            "first_name": metadata["first_name"],
            "last_name": metadata["last_name"],
            "address": {
                "street": metadata["street"],
                "city": metadata["city"],
                "state": metadata["state"],
                "country": metadata["country"],
                "postal_code": metadata["postal_code"],
            },
            "phone": metadata["phone"],
            "dob": metadata["dob"],
            "email": metadata["email"],
            "password": metadata["password"],
        }

    return payload, metadata


# ---------------------------------------------------------------------------
# Pytest Hook to Track Test Outcomes (for custom auth_context trace/screenshot)
# ---------------------------------------------------------------------------


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo[Any]):
    """Attach test phase reports (setup/call/teardown) onto the pytest item."""
    outcome = yield
    rep = outcome.get_result()
    setattr(item, f"rep_{rep.when}", rep)


# ---------------------------------------------------------------------------
# Session-Scoped Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture(scope="session", autouse=True)
def configure_test_id_attribute(playwright: Playwright) -> None:
    """Configure Playwright globally to resolve get_by_test_id() via 'data-test'."""
    playwright.selectors.set_test_id_attribute("data-test")


@pytest.fixture(scope="session")
def app_base_url() -> str:
    """Frontend base URL read from BASE_URL environment variable."""
    return get_base_url()


@pytest.fixture(scope="session")
def api_base_url() -> str:
    """Backend API URL read from API_URL environment variable."""
    return get_api_url()


@pytest.fixture(scope="session")
def route_prefix() -> str:
    """Route prefix ('/#' on BUGGY, empty string on PROD)."""
    return get_route_prefix()


@pytest.fixture(scope="session")
def test_data() -> dict[str, Any]:
    """Load structured test data from data/test_data.json."""
    with (DATA_DIR / "test_data.json").open(encoding="utf-8") as fp:
        return json.load(fp)


@pytest.fixture(scope="session")
def empty_attachment_path() -> Path:
    """Return path to the 0-byte attachment file accepted by Toolshop Contact form."""
    path = DATA_DIR / "empty_attachment.txt"
    if not path.exists():
        path.write_bytes(b"")
    return path


@pytest.fixture(scope="session")
def api_request_context(
    playwright: Playwright, api_base_url: str
) -> Generator[APIRequestContext, None, None]:
    """Session-scoped Playwright APIRequestContext configured with API_URL."""
    context = playwright.request.new_context(
        base_url=api_base_url,
        extra_http_headers={"Accept": "application/json"},
    )
    yield context
    context.dispose()


@pytest.fixture(scope="session")
def registered_user(api_request_context: APIRequestContext) -> dict[str, str]:
    """Register a dedicated test account once per session via API.

    Ensures tests never mutate shared accounts (customer@, customer2@, admin@).
    """
    payload, metadata = build_register_payload()
    response = api_request_context.post("/users/register", data=payload)
    assert response.status in (200, 201), (
        f"Failed to register test user via API: {response.status} - {response.text()}"
    )
    body = response.json()
    metadata["id"] = str(body.get("id", ""))
    return metadata


@pytest.fixture(scope="session")
def auth_storage_state(
    browser: Browser,
    app_base_url: str,
    route_prefix: str,
    registered_user: dict[str, str],
    tmp_path_factory: pytest.TempPathFactory,
) -> dict[str, Any]:
    """Log in once per session and persist storage_state (plus sessionStorage token for BUGGY).

    PROD stores 'auth-token' in localStorage (saved natively by storage_state).
    BUGGY stores 'auth-token' in sessionStorage, so we also capture it here and
    restore it via context.add_init_script() in function-scoped auth_context.
    """
    state_dir = tmp_path_factory.mktemp("auth_state")
    state_path = state_dir / "storage_state.json"

    context = browser.new_context(viewport={"width": 1280, "height": 900})
    page = context.new_page()

    login_page = LoginPage(page, app_base_url, route_prefix)
    login_page.open()
    login_page.login(registered_user["email"], registered_user["password"])

    # Wait until login completes and redirects away from /auth/login to /account
    page.wait_for_url("**/account**", timeout=20000)

    context.storage_state(path=str(state_path))
    session_token = page.evaluate("() => window.sessionStorage.getItem('auth-token')")

    context.close()
    return {
        "state_path": str(state_path),
        "session_token": session_token,
        "user": registered_user,
    }


# ---------------------------------------------------------------------------
# Function-Scoped Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture(scope="function")
def browser_context_args(browser_context_args: dict[str, Any]) -> dict[str, Any]:
    """Standardize desktop viewport for deterministic slider and layout interactions."""
    return {
        **browser_context_args,
        "viewport": {"width": 1280, "height": 900},
    }


@pytest.fixture(scope="function")
def create_user_via_api(
    api_request_context: APIRequestContext,
) -> Callable[..., dict[str, str]]:
    """Function-scoped factory fixture to create fresh isolated users via API."""

    def _create(**kwargs: Any) -> dict[str, str]:
        payload, metadata = build_register_payload(**kwargs)
        response = api_request_context.post("/users/register", data=payload)
        assert response.status in (200, 201), (
            f"API user registration failed: {response.status} - {response.text()}"
        )
        metadata["id"] = str(response.json().get("id", ""))
        return metadata

    return _create


@pytest.fixture(scope="function")
def auth_context(
    browser: Browser,
    browser_context_args: dict[str, Any],
    auth_storage_state: dict[str, Any],
    request: pytest.FixtureRequest,
) -> Generator[BrowserContext, None, None]:
    """Create a fresh isolated BrowserContext initialized from saved storage_state."""
    context = browser.new_context(
        **browser_context_args,
        storage_state=auth_storage_state["state_path"],
    )

    # Restore sessionStorage auth token once per session when running against BUGGY
    session_token = auth_storage_state.get("session_token")
    if session_token:
        context.add_init_script(
            f"""
            if (!window.sessionStorage.getItem('__qa_token_seeded')) {{
                window.sessionStorage.setItem('auth-token', {json.dumps(session_token)});
                window.sessionStorage.setItem('__qa_token_seeded', '1');
            }}
            """
        )

    tracing_mode = request.config.getoption("--tracing", default="off")
    if tracing_mode in ("on", "retain-on-failure"):
        context.tracing.start(screenshots=True, snapshots=True, sources=True)

    yield context

    failed = hasattr(request.node, "rep_call") and request.node.rep_call.failed
    output_dir = Path(request.config.getoption("--output", default="test-results"))
    test_slug = (
        request.node.nodeid.replace("::", "-")
        .replace("/", "-")
        .replace("\\", "-")
        .replace(".py", "-py")
    )
    artifact_dir = output_dir / test_slug

    if tracing_mode == "on" or (tracing_mode == "retain-on-failure" and failed):
        artifact_dir.mkdir(parents=True, exist_ok=True)
        context.tracing.stop(path=str(artifact_dir / "trace.zip"))
    elif tracing_mode == "retain-on-failure":
        context.tracing.stop()

    context.close()


@pytest.fixture(scope="function")
def auth_page(
    auth_context: BrowserContext, request: pytest.FixtureRequest
) -> Generator[Page, None, None]:
    """Authenticated Page created inside a fresh function-scoped auth_context."""
    page = auth_context.new_page()
    yield page

    failed = hasattr(request.node, "rep_call") and request.node.rep_call.failed
    screenshot_mode = request.config.getoption("--screenshot", default="off")
    if failed and screenshot_mode in ("on", "only-on-failure"):
        output_dir = Path(request.config.getoption("--output", default="test-results"))
        test_slug = (
            request.node.nodeid.replace("::", "-")
            .replace("/", "-")
            .replace("\\", "-")
            .replace(".py", "-py")
        )
        artifact_dir = output_dir / test_slug
        artifact_dir.mkdir(parents=True, exist_ok=True)
        page.screenshot(path=str(artifact_dir / "test-failed-1.png"), full_page=True)

    page.close()


# ---------------------------------------------------------------------------
# Page Object Fixtures (Unauthenticated & Authenticated)
# ---------------------------------------------------------------------------


@pytest.fixture(scope="function")
def home_page(page: Page, app_base_url: str, route_prefix: str) -> HomePage:
    return HomePage(page, app_base_url, route_prefix)


@pytest.fixture(scope="function")
def product_page(page: Page, app_base_url: str, route_prefix: str) -> ProductPage:
    return ProductPage(page, app_base_url, route_prefix)


@pytest.fixture(scope="function")
def cart_page(page: Page, app_base_url: str, route_prefix: str) -> CartPage:
    return CartPage(page, app_base_url, route_prefix)


@pytest.fixture(scope="function")
def login_page(page: Page, app_base_url: str, route_prefix: str) -> LoginPage:
    return LoginPage(page, app_base_url, route_prefix)


@pytest.fixture(scope="function")
def register_page(page: Page, app_base_url: str, route_prefix: str) -> RegisterPage:
    return RegisterPage(page, app_base_url, route_prefix)


@pytest.fixture(scope="function")
def contact_page(page: Page, app_base_url: str, route_prefix: str) -> ContactPage:
    return ContactPage(page, app_base_url, route_prefix)


@pytest.fixture(scope="function")
def account_page(page: Page, app_base_url: str, route_prefix: str) -> AccountPage:
    return AccountPage(page, app_base_url, route_prefix)


@pytest.fixture(scope="function")
def auth_account_page(auth_page: Page, app_base_url: str, route_prefix: str) -> AccountPage:
    return AccountPage(auth_page, app_base_url, route_prefix)


@pytest.fixture(scope="function")
def auth_home_page(auth_page: Page, app_base_url: str, route_prefix: str) -> HomePage:
    return HomePage(auth_page, app_base_url, route_prefix)
