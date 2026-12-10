"""CartPage Page Object for shopping cart and checkout step 1 operations."""

import re
from playwright.sync_api import Locator, Page

from pages.base_page import BasePage


class CartPage(BasePage):
    """Page Object representing the shopping cart (/checkout) view."""

    def __init__(self, page: Page, base_url: str, route_prefix: str = "") -> None:
        super().__init__(page, base_url, route_prefix)

        self.product_titles: Locator = page.get_by_test_id("product-title")
        self.product_quantities: Locator = page.get_by_test_id("product-quantity")
        self.product_prices: Locator = page.get_by_test_id("product-price")
        self.line_prices: Locator = page.get_by_test_id("line-price")
        self.cart_total: Locator = page.get_by_test_id("cart-total")
        self.proceed_step1_button: Locator = page.get_by_test_id("proceed-1")
        self.continue_shopping_button: Locator = page.get_by_test_id("continue-shopping")
        self.remove_item_buttons: Locator = page.locator("tbody a.btn-danger")

    def open(self) -> None:
        """Navigate directly to the cart/checkout page."""
        self.navigate("/checkout")

    def update_item_quantity(self, quantity: int, row_index: int = 0) -> None:
        """Update the quantity of a cart line item and press Enter to trigger recalculation."""
        qty_field = self.product_quantities.nth(row_index)
        qty_field.fill(str(quantity))
        qty_field.press("Enter")

    def remove_item(self, row_index: int = 0) -> None:
        """Click the remove ('X') button for a cart line item."""
        self.remove_item_buttons.nth(row_index).click()

    @staticmethod
    def _parse_currency(text: str) -> float:
        match = re.search(r"[\d.]+", text.replace(",", ""))
        return float(match.group()) if match else 0.0

    def get_unit_price_value(self, row_index: int = 0) -> float:
        """Return the numeric unit price of the specified cart row."""
        return self._parse_currency(self.product_prices.nth(row_index).inner_text())

    def get_line_price_value(self, row_index: int = 0) -> float:
        """Return the numeric line subtotal of the specified cart row."""
        return self._parse_currency(self.line_prices.nth(row_index).inner_text())

    def get_cart_total_value(self) -> float:
        """Return the numeric total amount of the cart."""
        return self._parse_currency(self.cart_total.inner_text())
