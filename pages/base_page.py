"""BasePage containing shared navigation, URL building, and header/footer locators."""

import re

from playwright.sync_api import Locator, Page


class BasePage:
    """Base Page Object inherited by all Toolshop page classes.

    Contains only locators and reusable interaction methods (zero assertions).
    """

    def __init__(self, page: Page, base_url: str, route_prefix: str = "") -> None:
        self.page = page
        self.base_url = base_url.rstrip("/")
        self.route_prefix = route_prefix.rstrip("/")

        # Shared Navigation & Header locators (prioritizing data-test / role)
        self.navbar: Locator = page.locator("nav.navbar")
        self.nav_home: Locator = page.get_by_test_id("nav-home")
        self.nav_categories: Locator = page.get_by_test_id("nav-categories")
        self.nav_contact: Locator = page.get_by_test_id("nav-contact")
        self.nav_sign_in: Locator = page.get_by_test_id("nav-sign-in")
        self.nav_cart: Locator = page.get_by_test_id("nav-cart")
        self.cart_quantity_badge: Locator = page.get_by_test_id("cart-quantity")
        # PROD uses data-test="nav-menu", BUGGY uses data-test="nav-user-menu"
        self.nav_user_menu: Locator = page.locator(
            "[data-test='nav-menu'], [data-test='nav-user-menu']"
        )
        self.nav_my_account: Locator = page.get_by_test_id("nav-my-account")
        self.nav_my_profile: Locator = page.get_by_test_id("nav-my-profile")
        self.nav_sign_out: Locator = page.get_by_test_id("nav-sign-out")

        # Shared Footer & Toast locators (role-based locator works on both hosted and Docker builds)
        self.footer_github_link: Locator = page.get_by_role(
            "link", name=re.compile(r"GitHub", re.I)
        ).first
        self.toast_message: Locator = page.locator(".toast-message, [role='alert']")

    def build_url(self, path: str = "/") -> str:
        """Build an absolute URL respecting BASE_URL and ROUTE_PREFIX (e.g., '/#' on BUGGY)."""
        clean_path = path.lstrip("/")
        if not clean_path:
            return f"{self.base_url}{self.route_prefix}/"
        return f"{self.base_url}{self.route_prefix}/{clean_path}"

    def navigate(self, path: str = "/") -> None:
        """Navigate to a relative path on the configured Toolshop environment."""
        self.page.goto(self.build_url(path), wait_until="domcontentloaded")

    def click_nav_home(self) -> None:
        """Click Home link in top navigation bar."""
        self.nav_home.click()

    def click_nav_contact(self) -> None:
        """Click Contact link in top navigation bar."""
        self.nav_contact.click()

    def click_nav_sign_in(self) -> None:
        """Click Sign in link in top navigation bar."""
        self.nav_sign_in.click()

    def click_nav_cart(self) -> None:
        """Click shopping cart icon in top navigation bar."""
        self.nav_cart.click()

    def open_github_footer_in_new_tab(self) -> Page:
        """Click the GitHub link in the footer and return the newly opened tab Page."""
        self.footer_github_link.scroll_into_view_if_needed()
        with self.page.context.expect_page() as new_page_info:
            self.footer_github_link.click()
        new_page = new_page_info.value
        new_page.wait_for_load_state("domcontentloaded")
        return new_page

    def sign_out(self) -> None:
        """Open user menu dropdown and click Sign out."""
        self.nav_user_menu.click()
        self.nav_sign_out.click()
