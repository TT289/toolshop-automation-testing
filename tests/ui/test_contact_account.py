"""UI tests for Contact form (0-byte file upload), Account Profile (storage_state), and header UI."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
from playwright.sync_api import expect

from pages.account_page import AccountPage
from pages.contact_page import ContactPage
from pages.home_page import HomePage


@pytest.mark.regression
@pytest.mark.ui
def test_contact_form_submit_with_empty_file_shows_success_message(
    contact_page: ContactPage,
    test_data: dict[str, Any],
    empty_attachment_path: Path,
) -> None:
    """
    Mục tiêu: Kiểm thử gửi biểu mẫu Liên hệ (Contact) kèm tệp đính kèm rỗng 0 byte.
    Tiền điều kiện: Có tệp .txt rỗng 0 byte trong thư mục data/empty_attachment.txt.
    Kết quả mong đợi: Gửi biểu mẫu thành công và hiển thị thông báo xác nhận từ hệ thống.
    """
    assert empty_attachment_path.stat().st_size == 0, "Attachment file must be 0 bytes."
    contact_info = test_data["contact_submission"]

    contact_page.open()
    contact_page.fill_contact_form(
        first_name=contact_info["first_name"],
        last_name=contact_info["last_name"],
        email=contact_info["email"],
        subject=contact_info["subject"],
        message=contact_info["message"],
    )
    contact_page.upload_attachment(empty_attachment_path)
    contact_page.submit()

    expect(contact_page.success_alert).to_be_visible()
    expect(contact_page.success_alert).to_contain_text("Thanks for your message")


@pytest.mark.regression
@pytest.mark.ui
def test_account_profile_storage_state_displays_registered_user_details(
    auth_account_page: AccountPage,
    registered_user: dict[str, str],
) -> None:
    """
    Mục tiêu: Kiểm tra trang hồ sơ tài khoản hiển thị đúng thông tin đã đăng ký (tái sử dụng storage_state).
    Tiền điều kiện: Phiên trình duyệt được khởi tạo từ storage_state đã đăng nhập bằng tài khoản riêng.
    Kết quả mong đợi: Họ, tên, email và thành phố trên biểu mẫu Profile khớp hoàn toàn với dữ liệu đăng ký.
    """
    auth_account_page.open_profile()
    expect(auth_account_page.first_name_input).to_be_visible()

    expect(auth_account_page.first_name_input).to_have_value(registered_user["first_name"])
    expect(auth_account_page.last_name_input).to_have_value(registered_user["last_name"])
    expect(auth_account_page.email_input).to_have_value(registered_user["email"])
    expect(auth_account_page.city_input).to_have_value(registered_user["city"])


@pytest.mark.regression
@pytest.mark.ui
def test_navigation_header_labels_display_correct_text(home_page: HomePage) -> None:
    """
    Mục tiêu: Kiểm tra các nhãn điều hướng và nút tìm kiếm hiển thị đúng chính tả tiếng Anh chuẩn.
    Tiền điều kiện: Mở trang chủ Toolshop.
    Kết quả mong đợi: Liên kết liên hệ hiển thị 'Contact' và nút tìm kiếm hiển thị 'Search'.
    """
    home_page.open()
    expect(home_page.nav_contact).to_have_text("Contact")
    expect(home_page.search_submit_button).to_have_text("Search")
