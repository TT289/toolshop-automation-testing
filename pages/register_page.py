"""RegisterPage Page Object for new customer registration."""

from playwright.sync_api import Locator, Page

from pages.base_page import BasePage


class RegisterPage(BasePage):
    """Page Object representing the Toolshop customer registration page (/auth/register)."""

    def __init__(self, page: Page, base_url: str, route_prefix: str = "") -> None:
        super().__init__(page, base_url, route_prefix)

        self.first_name_input: Locator = page.get_by_test_id("first-name")
        self.last_name_input: Locator = page.get_by_test_id("last-name")
        self.dob_input: Locator = page.get_by_test_id("dob")
        # PROD uses data-test="street" & "postal_code"; BUGGY uses "address" & "postcode"
        self.street_input: Locator = page.locator(
            "[data-test='street'], [data-test='address']"
        )
        self.house_number_input: Locator = page.get_by_test_id("house_number")
        self.postal_code_input: Locator = page.locator(
            "[data-test='postal_code'], [data-test='postcode']"
        )
        self.city_input: Locator = page.get_by_test_id("city")
        self.state_input: Locator = page.get_by_test_id("state")
        self.country_select: Locator = page.get_by_test_id("country")
        self.phone_input: Locator = page.get_by_test_id("phone")
        self.email_input: Locator = page.get_by_test_id("email")
        self.password_input: Locator = page.get_by_test_id("password")
        self.register_submit_button: Locator = page.get_by_test_id("register-submit")
        self.register_error: Locator = page.get_by_test_id("register-error")

    def open(self) -> None:
        """Navigate directly to the registration page."""
        self.navigate("/auth/register")

    def fill_registration_form(
        self,
        first_name: str,
        last_name: str,
        dob: str,
        street: str,
        postal_code: str,
        city: str,
        state: str,
        country: str,
        phone: str,
        email: str,
        password: str,
        house_number: str = "42",
    ) -> None:
        """Populate all fields on the registration form across PROD and BUGGY layouts."""
        self.first_name_input.fill(first_name)
        self.last_name_input.fill(last_name)
        self.dob_input.fill(dob)
        self.country_select.select_option(country)
        self.postal_code_input.fill(postal_code)
        if self.house_number_input.is_visible():
            self.house_number_input.fill(house_number)
        self.street_input.fill(street)
        self.city_input.fill(city)
        self.state_input.fill(state)
        self.phone_input.fill(phone)
        self.email_input.fill(email)
        self.password_input.fill(password)

    def submit(self) -> None:
        """Submit the customer registration form."""
        self.register_submit_button.click()
