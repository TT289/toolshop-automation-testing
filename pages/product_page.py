"""ProductPage Page Object for product detail view and add-to-cart actions."""

import re
from playwright.sync_api import Locator, Page

from pages.base_page import BasePage


class ProductPage(BasePage):
    """Page Object representing a single product detail page."""

    def __init__(self, page: Page, base_url: str, route_prefix: str = "") -> None:
        super().__init__(page, base_url, route_prefix)

        self.product_name: Locator = page.get_by_test_id("product-name")
        self.unit_price: Locator = page.get_by_test_id("unit-price")
        self.product_description: Locator = page.get_by_test_id("product-description")
        self.quantity_input: Locator = page.get_by_test_id("quantity")
        self.increase_quantity_button: Locator = page.get_by_test_id("increase-quantity")
        self.decrease_quantity_button: Locator = page.get_by_test_id("decrease-quantity")
        self.add_to_cart_button: Locator = page.get_by_test_id("add-to-cart")
        self.add_to_favorites_button: Locator = page.get_by_test_id("add-to-favorites")
        self.out_of_stock_label: Locator = page.get_by_test_id("out-of-stock")

    def increase_quantity(self, times: int = 1) -> None:
        """Click the '+' quantity button the specified number of times."""
        for _ in range(times):
            self.increase_quantity_button.click()

    def decrease_quantity(self, times: int = 1) -> None:
        """Click the '-' quantity button the specified number of times."""
        for _ in range(times):
            self.decrease_quantity_button.click()

    def set_quantity(self, quantity: int) -> None:
        """Fill the quantity input directly."""
        self.quantity_input.fill(str(quantity))

    def add_to_cart(self) -> None:
        """Click the 'Add to cart' button."""
        self.add_to_cart_button.click()

    def get_unit_price_value(self) -> float:
        """Parse and return the numeric unit price displayed on the product page."""
        raw = self.unit_price.inner_text()
        match = re.search(r"[\d.]+", raw.replace(",", ""))
        return float(match.group()) if match else 0.0
