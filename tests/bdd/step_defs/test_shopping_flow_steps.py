"""Step definitions for shopping_flow.feature using pytest-bdd and Page Objects."""

from __future__ import annotations

from pathlib import Path

import pytest
from playwright.sync_api import expect
from pytest_bdd import given, parsers, scenarios, then, when

from pages.cart_page import CartPage
from pages.home_page import HomePage
from pages.product_page import ProductPage

FEATURE_PATH = Path(__file__).resolve().parents[1] / "features" / "shopping_flow.feature"
scenarios(str(FEATURE_PATH))


@pytest.fixture
def bdd_context() -> dict[str, float]:
    """Shared per-scenario dictionary to pass captured product price across steps."""
    return {}


@given("the customer is on the Toolshop home page")
def step_open_home_page(home_page: HomePage) -> None:
    """Open Toolshop home page and ensure products are loaded."""
    home_page.open()
    expect(home_page.product_names.first).to_be_visible()


@when(parsers.parse('the customer searches for "{product_name}"'))
def step_search_product(home_page: HomePage, product_name: str) -> None:
    """Search for the specified product name on the home page."""
    home_page.search_product(product_name)
    expect(home_page.product_names.first).to_be_visible()


@when(parsers.parse('the customer opens the product "{product_name}" from search results'))
def step_open_product_detail(
    home_page: HomePage,
    product_page: ProductPage,
    product_name: str,
    bdd_context: dict[str, float],
) -> None:
    """Open the product detail page and record its unit price."""
    home_page.open_product_by_name(product_name)
    expect(product_page.product_name).to_contain_text(product_name)
    expect(product_page.unit_price).to_be_visible()
    bdd_context["unit_price"] = product_page.get_unit_price_value()


@when(parsers.parse("the customer sets product quantity to {quantity:d} and adds it to the cart"))
def step_add_product_to_cart(product_page: ProductPage, quantity: int) -> None:
    """Set desired quantity and click Add to cart."""
    if quantity > 1:
        product_page.increase_quantity(times=quantity - 1)
    expect(product_page.quantity_input).to_have_value(str(quantity))
    product_page.add_to_cart()
    expect(product_page.cart_quantity_badge).to_have_text(str(quantity))


@when("the customer navigates to the shopping cart")
def step_navigate_to_cart(product_page: ProductPage, cart_page: CartPage) -> None:
    """Open the shopping cart from the navigation bar."""
    product_page.click_nav_cart()
    expect(cart_page.product_titles.first).to_be_visible()


@then(
    parsers.parse(
        'the shopping cart should display "{product_name}" with quantity {quantity:d} and accurate subtotal'
    )
)
def step_verify_cart_contents(
    cart_page: CartPage,
    product_name: str,
    quantity: int,
    bdd_context: dict[str, float],
) -> None:
    """Verify product title, quantity, line price, and cart total in the cart."""
    expected_subtotal = bdd_context["unit_price"] * quantity

    expect(cart_page.product_titles.first).to_contain_text(product_name)
    expect(cart_page.product_quantities.first).to_have_value(str(quantity))
    assert cart_page.get_line_price_value(0) == pytest.approx(expected_subtotal, abs=0.01), (
        f"Expected line price ${expected_subtotal:.2f}, got ${cart_page.get_line_price_value(0):.2f}."
    )
    assert cart_page.get_cart_total_value() == pytest.approx(expected_subtotal, abs=0.01), (
        f"Expected cart total ${expected_subtotal:.2f}, got ${cart_page.get_cart_total_value():.2f}."
    )
