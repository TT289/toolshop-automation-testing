"""UI tests for login, invalid login handling, and sign out flows."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Callable

import pytest
from playwright.sync_api import expect

from pages.home_page import HomePage
from pages.login_page import LoginPage

DATA_FILE = Path(__file__).resolve().parents[2] / "data" / "test_data.json"
with DATA_FILE.open(encoding="utf-8") as _fp:
    _TEST_DATA = json.load(_fp)


@pytest.mark.smoke
@pytest.mark.ui
def test_auth_login_valid_credentials_displays_user_name_in_header(
    login_page: LoginPage,
    create_user_via_api: Callable[..., dict[str, str]],
) -> None:
    """
    Mục tiêu: Kiểm tra đăng nhập thành công bằng tài khoản riêng tạo qua API.
    Tiền điều kiện: Tài khoản mới với mật khẩu ngẫu nhiên đủ mạnh đã được đăng ký qua API.
    Kết quả mong đợi: Điều hướng sang trang /account và thanh điều hướng hiển thị đúng họ tên người dùng.
    """
    user = create_user_via_api(first_name="An", last_name="Tran")

    login_page.open()
    login_page.login(user["email"], user["password"])

    expect(login_page.page).to_have_url(re.compile(r"/account"))
    expect(login_page.nav_user_menu).to_be_visible()
    expect(login_page.nav_user_menu).to_contain_text(user["full_name"])


@pytest.mark.regression
@pytest.mark.ui
@pytest.mark.parametrize(
    "invalid_case",
    _TEST_DATA["invalid_login_cases"],
    ids=lambda c: c["case_id"],
)
def test_auth_login_invalid_credentials_displays_error_message(
    login_page: LoginPage, invalid_case: dict[str, str]
) -> None:
    """
    Mục tiêu: Kiểm tra đăng nhập thất bại với thông tin không hợp lệ (không dùng tài khoản mẫu).
    Tiền điều kiện: Mở trang đăng nhập /auth/login.
    Kết quả mong đợi: Hiển thị thông báo lỗi đăng nhập và giữ nguyên tại trang /auth/login.
    """
    login_page.open()
    login_page.login(invalid_case["email"], invalid_case["password"])

    expect(login_page.login_error).to_be_visible()
    expect(login_page.login_error).to_contain_text("Invalid email or password")
    expect(login_page.page).to_have_url(re.compile(r"/auth/login"))


@pytest.mark.regression
@pytest.mark.ui
def test_auth_sign_out_restores_sign_in_link(auth_home_page: HomePage) -> None:
    """
    Mục tiêu: Kiểm tra đăng xuất từ phiên đã đăng nhập bằng storage_state.
    Tiền điều kiện: Context đã khởi tạo từ storage_state của tài khoản đã đăng nhập.
    Kết quả mong đợi: Sau khi đăng xuất, nút 'Sign in' xuất hiện trở lại trên thanh điều hướng.
    """
    auth_home_page.open()
    expect(auth_home_page.nav_user_menu).to_be_visible()

    auth_home_page.sign_out()

    expect(auth_home_page.nav_sign_in).to_be_visible()
