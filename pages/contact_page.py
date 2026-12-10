"""ContactPage Page Object for the Toolshop customer contact form."""

from pathlib import Path
from playwright.sync_api import Locator, Page

from pages.base_page import BasePage


class ContactPage(BasePage):
    """Page Object representing the Contact Us page (/contact)."""

    def __init__(self, page: Page, base_url: str, route_prefix: str = "") -> None:
        super().__init__(page, base_url, route_prefix)

        self.first_name_input: Locator = page.get_by_test_id("first-name")
        self.last_name_input: Locator = page.get_by_test_id("last-name")
        self.email_input: Locator = page.get_by_test_id("email")
        self.subject_select: Locator = page.get_by_test_id("subject")
        self.message_textarea: Locator = page.get_by_test_id("message")
        self.attachment_input: Locator = page.get_by_test_id("attachment")
        self.submit_button: Locator = page.get_by_test_id("contact-submit")
        self.success_alert: Locator = page.locator(".alert-success")
        self.error_alert: Locator = page.locator(".alert-danger")

    def open(self) -> None:
        """Navigate directly to the Contact page."""
        self.navigate("/contact")

    def fill_contact_form(
        self,
        first_name: str,
        last_name: str,
        email: str,
        subject: str,
        message: str,
    ) -> None:
        """Fill all contact form fields (wait for form render before checking guest fields)."""
        # Ensure the Contact form has rendered before checking visibility of guest-only inputs
        self.subject_select.wait_for(state="visible")
        if self.first_name_input.is_visible():
            self.first_name_input.fill(first_name)
        if self.last_name_input.is_visible():
            self.last_name_input.fill(last_name)
        if self.email_input.is_visible():
            self.email_input.fill(email)
        self.subject_select.select_option(subject)
        self.message_textarea.fill(message)

    def upload_attachment(self, file_path: str | Path) -> None:
        """Upload an attachment file (Toolshop accepts 0-byte .txt files)."""
        self.attachment_input.set_input_files(str(file_path))

    def submit(self) -> None:
        """Submit the contact form."""
        self.submit_button.click()
