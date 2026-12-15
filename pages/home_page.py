"""HomePage Page Object for product listing, search, sorting, and filtering."""

import re
from playwright.sync_api import Locator, Page

from pages.base_page import BasePage


class HomePage(BasePage):
    """Page Object representing the Toolshop storefront home page."""

    def __init__(self, page: Page, base_url: str, route_prefix: str = "") -> None:
        super().__init__(page, base_url, route_prefix)

        # Search & Sort controls
        self.search_input: Locator = page.get_by_test_id("search-query")
        self.search_submit_button: Locator = page.get_by_test_id("search-submit")
        self.search_reset_button: Locator = page.get_by_test_id("search-reset")
        self.sort_select: Locator = page.get_by_test_id("sort")
        self.search_caption: Locator = page.get_by_test_id("search-caption")

        # Price Range Slider (ngx-slider)
        self.price_slider_bar: Locator = page.locator("ngx-slider .ngx-slider-full-bar")
        self.price_slider_min_handle: Locator = page.locator(
            "ngx-slider .ngx-slider-pointer-min"
        )
        self.price_slider_max_handle: Locator = page.locator(
            "ngx-slider .ngx-slider-pointer-max"
        )

        # Product Grid & Pagination
        self.product_cards: Locator = page.locator("a.card")
        self.product_names: Locator = page.get_by_test_id("product-name")
        self.product_prices: Locator = page.get_by_test_id("product-price")
        self.product_images: Locator = page.locator("a.card img")
        self.no_results_message: Locator = page.get_by_test_id("no-results")
        # PROD uses data-test="pagination-next"; BUGGY uses .pagination-next a without data-test
        self.pagination_next: Locator = page.get_by_test_id("pagination-next").or_(
            page.locator(".pagination-next a, a[aria-label='Next']")
        )

    @staticmethod
    def _is_products_api_response(resp) -> bool:
        """Match Toolshop /products API calls across HTTP QUERY (PROD) and GET (BUGGY)."""
        return "/products" in resp.url and "/assets/" not in resp.url

    def open(self) -> None:
        """Open the Toolshop home page."""
        self.navigate("/")

    def search_product(self, keyword: str) -> None:
        """Fill search keyword and submit the search form, waiting for the API response."""
        self.search_input.fill(keyword)
        with self.page.expect_response(self._is_products_api_response):
            self.search_submit_button.click()

    def reset_search(self) -> None:
        """Click the search reset button ('X') to restore the full catalog."""
        with self.page.expect_response(self._is_products_api_response):
            self.search_reset_button.click()

    def sort_by(self, option_value: str) -> None:
        """Select a sort option (e.g., 'price,asc', 'price,desc', 'name,asc', 'name,desc')."""
        with self.page.expect_response(self._is_products_api_response):
            self.sort_select.select_option(option_value)

    def filter_by_category(self, category_name: str) -> None:
        """Check a category filter checkbox by its accessible label and wait for products refresh."""
        checkbox = self.page.get_by_label(category_name, exact=True).first
        checkbox.scroll_into_view_if_needed()
        with self.page.expect_response(self._is_products_api_response):
            checkbox.check()

    def drag_max_price_slider_to_ratio(self, ratio: float) -> int:
        """Drag the upper price slider handle to a horizontal fraction (0.0 - 1.0) of the bar.

        Returns the resulting aria-valuenow integer of the upper slider handle.
        """
        self.price_slider_max_handle.scroll_into_view_if_needed()
        handle_box = self.price_slider_max_handle.bounding_box()
        bar_box = self.price_slider_bar.bounding_box()
        if handle_box is None or bar_box is None:
            raise RuntimeError("Price slider elements did not return a bounding box.")

        start_x = handle_box["x"] + handle_box["width"] / 2
        start_y = handle_box["y"] + handle_box["height"] / 2
        target_x = bar_box["x"] + bar_box["width"] * ratio

        with self.page.expect_response(self._is_products_api_response):
            self.page.mouse.move(start_x, start_y)
            self.page.mouse.down()
            self.page.mouse.move(target_x, start_y, steps=15)
            self.page.mouse.up()

        value = self.price_slider_max_handle.get_attribute("aria-valuenow")
        return int(value) if value is not None else 0

    def get_product_names(self) -> list[str]:
        """Return visible product names on the current page."""
        return [text.strip() for text in self.product_names.all_inner_texts()]

    def get_product_prices(self) -> list[float]:
        """Return visible product prices parsed as floats."""
        prices: list[float] = []
        for raw in self.product_prices.all_inner_texts():
            match = re.search(r"[\d.]+", raw.replace(",", ""))
            if match:
                prices.append(float(match.group()))
        return prices

    def open_product_by_name(self, product_name: str) -> None:
        """Click the product card whose text matches product_name."""
        self.product_cards.filter(has_text=product_name).first.click()

    def open_first_in_stock_product(self) -> str:
        """Click the first product card that is not marked Out of stock and return its name."""
        in_stock_card = self.product_cards.filter(
            has_not=self.page.get_by_test_id("out-of-stock")
        ).first
        name = in_stock_card.get_by_test_id("product-name").inner_text().strip()
        in_stock_card.click()
        return name

    def open_first_out_of_stock_product(self) -> str:
        """Click the first product card marked Out of stock and return its name."""
        oos_card = self.product_cards.filter(
            has=self.page.get_by_test_id("out-of-stock")
        ).first
        name = oos_card.get_by_test_id("product-name").inner_text().strip()
        oos_card.click()
        return name

    def go_to_next_page(self) -> None:
        """Click the next pagination button and wait for the next page of products."""
        self.pagination_next.scroll_into_view_if_needed()
        with self.page.expect_response(self._is_products_api_response):
            self.pagination_next.click()
