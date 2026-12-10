"""AccountPage Page Object for customer account dashboard and profile."""

from playwright.sync_api import Locator, Page

from pages.base_page import BasePage


class AccountPage(BasePage):
    """Page Object representing /account and /account/profile views."""

    def __init__(self, page: Page, base_url: str, route_prefix: str = "") -> None:
        super().__init__(page, base_url, route_prefix)

        # Account dashboard links
        self.page_title: Locator = page.get_by_test_id("page-title")
        self.nav_favorites: Locator = page.get_by_test_id("nav-favorites")
        self.nav_profile: Locator = page.get_by_test_id("nav-profile")
        self.nav_invoices: Locator = page.get_by_test_id("nav-invoices")
        self.nav_messages: Locator = page.get_by_test_id("nav-messages")

        # Profile form fields
        self.first_name_input: Locator = page.get_by_test_id("first-name")
        self.last_name_input: Locator = page.get_by_test_id("last-name")
        self.email_input: Locator = page.get_by_test_id("email")
        self.phone_input: Locator = page.get_by_test_id("phone")
        self.city_input: Locator = page.get_by_test_id("city")
        self.state_input: Locator = page.get_by_test_id("state")
        self.country_input: Locator = page.get_by_test_id("country")
        self.update_profile_button: Locator = page.get_by_test_id("update-profile-submit")
        self.update_success_alert: Locator = page.locator(".alert-success")

    def open(self) -> None:
        """Navigate to the My Account overview page."""
        self.navigate("/account")

    def open_profile(self) -> None:
        """Navigate to the My Profile page."""
        self.navigate("/account/profile")

    def update_phone(self, phone: str) -> None:
        """Update phone number on the profile form and submit."""
        self.phone_input.fill(phone)
        self.update_profile_button.click()
