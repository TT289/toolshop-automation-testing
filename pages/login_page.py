"""LoginPage Page Object for customer authentication."""

from playwright.sync_api import Locator, Page

from pages.base_page import BasePage


class LoginPage(BasePage):
    """Page Object representing the Toolshop login page (/auth/login)."""

    def __init__(self, page: Page, base_url: str, route_prefix: str = "") -> None:
        super().__init__(page, base_url, route_prefix)

        self.login_form: Locator = page.get_by_test_id("login-form")
        self.email_input: Locator = page.get_by_test_id("email")
        self.password_input: Locator = page.get_by_test_id("password")
        self.login_submit_button: Locator = page.get_by_test_id("login-submit")
        self.login_error: Locator = page.get_by_test_id("login-error")
        self.register_link: Locator = page.get_by_test_id("register-link")
        self.forgot_password_link: Locator = page.get_by_test_id("forgot-password-link")

    def open(self) -> None:
        """Navigate directly to the login page."""
        self.navigate("/auth/login")

    def login(self, email: str, password: str) -> None:
        """Fill email & password and click the Login submit button."""
        self.email_input.fill(email)
        self.password_input.fill(password)
        self.login_submit_button.click()

    def click_register_link(self) -> None:
        """Click the 'Register your account' link."""
        self.register_link.click()
