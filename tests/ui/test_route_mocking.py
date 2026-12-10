"""UI tests demonstrating network interception and API mocking via page.route()."""

from __future__ import annotations

import json

import pytest
from playwright.sync_api import Route, expect

from pages.home_page import HomePage


@pytest.mark.regression
@pytest.mark.mock
@pytest.mark.ui
def test_route_block_images_renders_catalog_without_image_resources(
    home_page: HomePage,
) -> None:
    """
    Mục tiêu: Kiểm thử chặn tải tài nguyên hình ảnh bằng page.route() và xác minh giao diện vẫn hoạt động.
    Tiền điều kiện: Đăng ký bộ chặn request có resource_type == 'image' trước khi mở trang chủ.
    Kết quả mong đợi: Các request hình ảnh bị chặn thành công, nhưng danh sách tên và giá sản phẩm vẫn hiển thị đầy đủ.
    """
    blocked_image_urls: list[str] = []

    def _block_images(route: Route) -> None:
        if route.request.resource_type == "image":
            blocked_image_urls.append(route.request.url)
            route.abort()
        else:
            route.continue_()

    home_page.page.route("**/*", _block_images)
    home_page.open()

    expect(home_page.product_names.first).to_be_visible()
    expect(home_page.product_prices.first).to_be_visible()

    assert len(blocked_image_urls) > 0, "Expected at least one image request to be intercepted."
    assert len(home_page.get_product_names()) > 0, "Product catalog text should still render."


@pytest.mark.regression
@pytest.mark.mock
@pytest.mark.ui
def test_route_mock_empty_products_displays_no_results_state(
    home_page: HomePage, api_base_url: str
) -> None:
    """
    Mục tiêu: Giả lập API /products trả về danh sách rỗng bằng page.route() và kiểm tra giao diện.
    Tiền điều kiện: Chặn endpoint GET /products của API_URL và trả về HTTP 200 với mảng data rỗng.
    Kết quả mong đợi: Không có thẻ sản phẩm nào được hiển thị và giao diện hiển thị thông báo không có sản phẩm.
    """
    empty_payload = {
        "current_page": 1,
        "data": [],
        "from": None,
        "last_page": 1,
        "per_page": 9,
        "to": None,
        "total": 0,
    }

    home_page.page.route(
        f"{api_base_url}/products*",
        lambda route: route.fulfill(
            status=200,
            content_type="application/json",
            body=json.dumps(empty_payload),
        ),
    )

    home_page.open()
    expect(home_page.no_results_message).to_be_visible()
    expect(home_page.no_results_message).to_contain_text("There are no products found")
    expect(home_page.product_names).to_have_count(0)


@pytest.mark.regression
@pytest.mark.mock
@pytest.mark.ui
def test_route_mock_products_server_error_handles_500_gracefully(
    home_page: HomePage, api_base_url: str
) -> None:
    """
    Mục tiêu: Giả lập API /products trả về lỗi 500 Internal Server Error bằng page.route().
    Tiền điều kiện: Chặn endpoint GET /products của API_URL và trả về mã trạng thái 500.
    Kết quả mong đợi: Trang không bị treo trắng, thanh điều hướng và ô tìm kiếm vẫn hiển thị, 0 sản phẩm được render.
    """
    home_page.page.route(
        f"{api_base_url}/products*",
        lambda route: route.fulfill(
            status=500,
            content_type="application/json",
            body=json.dumps({"message": "Internal Server Error"}),
        ),
    )

    home_page.open()
    expect(home_page.navbar).to_be_visible()
    expect(home_page.search_input).to_be_visible()
    expect(home_page.product_names).to_have_count(0)
