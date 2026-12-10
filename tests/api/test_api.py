"""REST API test suite built exclusively with Playwright APIRequestContext."""

from __future__ import annotations

from typing import Any, Callable

import pytest
from playwright.sync_api import APIRequestContext


@pytest.mark.smoke
@pytest.mark.api
def test_api_status_get_returns_valid_json_schema(
    api_request_context: APIRequestContext,
) -> None:
    """
    Mục tiêu: Kiểm tra endpoint GET /status trả về mã 200 và đúng cấu trúc kiểu dữ liệu JSON.
    Tiền điều kiện: API_URL hoạt động bình thường.
    Kết quả mong đợi: Status 200 và JSON có các trường version, environment, app_name kiểu chuỗi (str).
    """
    response = api_request_context.get("/status")
    assert response.status == 200, f"Expected 200 OK, got {response.status}"

    body = response.json()
    assert isinstance(body, dict)
    for field in ("version", "environment", "app_name"):
        assert field in body, f"Missing '{field}' in /status response."
        assert isinstance(body[field], str) and len(body[field]) > 0


@pytest.mark.smoke
@pytest.mark.api
def test_api_products_get_returns_valid_paginated_schema(
    api_request_context: APIRequestContext,
) -> None:
    """
    Mục tiêu: Kiểm tra GET /products trả về cấu trúc phân trang và đúng kiểu dữ liệu từng sản phẩm.
    Tiền điều kiện: API_URL có dữ liệu sản phẩm.
    Kết quả mong đợi: Status 200, current_page là int, data là list không rỗng, mỗi phần tử có id, name (str), price (number).
    """
    response = api_request_context.get("/products?page=1")
    assert response.status == 200

    body = response.json()
    assert isinstance(body.get("current_page"), int)
    assert isinstance(body.get("data"), list)
    assert len(body["data"]) > 0, "Expected non-empty product list."

    sample = body["data"][0]
    assert "id" in sample and sample["id"] is not None
    assert isinstance(sample.get("name"), str) and len(sample["name"]) > 0
    assert isinstance(sample.get("price"), (int, float))
    assert isinstance(sample.get("description"), str)


@pytest.mark.regression
@pytest.mark.api
def test_api_product_invalid_id_returns_404_not_found(
    api_request_context: APIRequestContext,
) -> None:
    """
    Mục tiêu: Kiểm tra lỗi 4xx khi truy vấn một sản phẩm không tồn tại bằng GET /products/{id}.
    Tiền điều kiện: Sử dụng một mã ID sản phẩm không tồn tại trên hệ thống.
    Kết quả mong đợi: API trả về HTTP 404 cùng thông báo lỗi dạng JSON.
    """
    response = api_request_context.get("/products/nonexistent-product-id-99999")
    assert response.status == 404, f"Expected 404 Not Found, got {response.status}"

    body = response.json()
    assert isinstance(body, dict)
    assert "message" in body


@pytest.mark.smoke
@pytest.mark.api
def test_api_auth_register_and_login_returns_bearer_token(
    api_request_context: APIRequestContext,
    create_user_via_api: Callable[..., dict[str, str]],
) -> None:
    """
    Mục tiêu: Kiểm tra luồng POST /users/register và POST /users/login trả về JWT access_token.
    Tiền điều kiện: Tạo tài khoản mới với mật khẩu ngẫu nhiên đủ mạnh qua API.
    Kết quả mong đợi: Đăng nhập trả về HTTP 200 cùng access_token kiểu chuỗi và token_type là bearer.
    """
    user = create_user_via_api()

    login_response = api_request_context.post(
        "/users/login",
        data={"email": user["email"], "password": user["password"]},
    )
    assert login_response.status == 200, (
        f"Login failed with status {login_response.status}: {login_response.text()}"
    )

    body = login_response.json()
    assert isinstance(body.get("access_token"), str) and len(body["access_token"]) > 20
    assert str(body.get("token_type", "")).lower() == "bearer"


@pytest.mark.regression
@pytest.mark.api
def test_api_users_me_with_token_returns_profile_without_password(
    api_request_context: APIRequestContext,
    create_user_via_api: Callable[..., dict[str, str]],
) -> None:
    """
    Mục tiêu: Kiểm tra xác thực bằng Bearer token qua GET /users/me và kiểm tra bảo mật dữ liệu trả về.
    Tiền điều kiện: Đăng ký và đăng nhập tài khoản riêng để lấy JWT access_token.
    Kết quả mong đợi: Status 200, thông tin email/first_name khớp tài khoản và phản hồi KHÔNG lộ trường password.
    """
    user = create_user_via_api(first_name="Khoa", last_name="Le")
    login_res = api_request_context.post(
        "/users/login",
        data={"email": user["email"], "password": user["password"]},
    )
    assert login_res.status == 200
    token = login_res.json()["access_token"]

    me_response = api_request_context.get(
        "/users/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert me_response.status == 200, f"Expected 200 OK, got {me_response.status}"

    profile = me_response.json()
    assert profile.get("email") == user["email"]
    assert profile.get("first_name") == user["first_name"]
    assert "password" not in profile, (
        "Security vulnerability: GET /users/me must NOT expose the user's password field!"
    )


@pytest.mark.regression
@pytest.mark.api
def test_api_users_me_without_token_returns_401_unauthorized(
    api_request_context: APIRequestContext,
) -> None:
    """
    Mục tiêu: Kiểm tra lỗi 401 Unauthorized khi gọi endpoint yêu cầu xác thực mà không truyền token.
    Tiền điều kiện: Gửi request GET /users/me không có header Authorization.
    Kết quả mong đợi: API từ chối truy cập với mã trạng thái HTTP 401.
    """
    response = api_request_context.get("/users/me")
    assert response.status == 401, f"Expected 401 Unauthorized, got {response.status}"


@pytest.mark.regression
@pytest.mark.api
def test_api_messages_post_creates_contact_message(
    api_request_context: APIRequestContext,
    test_data: dict[str, Any],
) -> None:
    """
    Mục tiêu: Kiểm tra phương thức POST /messages gửi tin nhắn liên hệ thành công.
    Tiền điều kiện: Dữ liệu liên hệ hợp lệ (nội dung >= 50 ký tự) đọc từ test_data.json.
    Kết quả mong đợi: API trả về 200 hoặc 201 và lưu đúng nội dung subject/message.
    """
    contact = test_data["contact_submission"]
    payload = {
        "name": f"{contact['first_name']} {contact['last_name']}",
        "email": contact["email"],
        "subject": contact["subject"],
        "message": contact["message"],
    }
    response = api_request_context.post("/messages", data=payload)
    assert response.status in (200, 201), (
        f"Expected 200/201 creating message, got {response.status}: {response.text()}"
    )
    body = response.json()
    assert body.get("subject") == contact["subject"]
    assert body.get("message") == contact["message"]

@pytest.mark.regression
@pytest.mark.api
def test_api_categories_get_returns_valid_list(
    api_request_context: APIRequestContext,
) -> None:
    """
    Mục tiêu: Kiểm tra endpoint GET /categories trả về danh sách danh mục sản phẩm hợp lệ.
    Tiền điều kiện: API_URL hoạt động bình thường.
    Kết quả mong đợi: Status 200, dữ liệu là danh sách khác rỗng và mỗi phần tử có id, name, slug.
    """
    response = api_request_context.get("/categories")
    assert response.status == 200

    categories = response.json()
    assert isinstance(categories, list) and len(categories) > 0
    sample = categories[0]
    assert "id" in sample and sample["id"] is not None
    assert isinstance(sample.get("name"), str) and len(sample["name"]) > 0
    assert isinstance(sample.get("slug"), str) and len(sample["slug"]) > 0


@pytest.mark.regression
@pytest.mark.api
def test_api_brands_get_returns_valid_list(
    api_request_context: APIRequestContext,
) -> None:
    """
    Mục tiêu: Kiểm tra endpoint GET /brands trả về danh sách thương hiệu hợp lệ.
    Tiền điều kiện: API_URL hoạt động bình thường.
    Kết quả mong đợi: Status 200, dữ liệu là danh sách khác rỗng và mỗi phần tử có id, name, slug.
    """
    response = api_request_context.get("/brands")
    assert response.status == 200

    brands = response.json()
    assert isinstance(brands, list) and len(brands) > 0
    sample = brands[0]
    assert "id" in sample and sample["id"] is not None
    assert isinstance(sample.get("name"), str) and len(sample["name"]) > 0
    assert isinstance(sample.get("slug"), str) and len(sample["slug"]) > 0
