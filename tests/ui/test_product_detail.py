"""UI tests for product detail page, quantity controls, and add-to-cart flow."""

from __future__ import annotations

import pytest
from playwright.sync_api import expect

from pages.home_page import HomePage
from pages.product_page import ProductPage


@pytest.mark.smoke
@pytest.mark.ui
def test_product_detail_open_in_stock_displays_complete_info(
    home_page: HomePage, product_page: ProductPage
) -> None:
    """
    Mục tiêu: Kiểm tra trang chi tiết sản phẩm hiển thị đúng tên, giá, mô tả và nút thêm vào giỏ.
    Tiền điều kiện: Trang chủ có ít nhất một sản phẩm còn hàng.
    Kết quả mong đợi: Tên sản phẩm khớp thẻ đã chọn, giá > 0, mô tả không rỗng và nút Add to cart khả dụng.
    """
    home_page.open()
    expect(home_page.product_names.first).to_be_visible()

    selected_name = home_page.open_first_in_stock_product()

    expect(product_page.product_name).to_have_text(selected_name)
    expect(product_page.unit_price).to_be_visible()
    expect(product_page.product_description).to_be_visible()
    expect(product_page.add_to_cart_button).to_be_enabled()

    assert product_page.get_unit_price_value() > 0, "Unit price should be greater than 0."
    assert len(product_page.product_description.inner_text().strip()) > 0


@pytest.mark.smoke
@pytest.mark.ui
def test_product_detail_add_to_cart_shows_success_toast_and_badge(
    home_page: HomePage, product_page: ProductPage
) -> None:
    """
    Mục tiêu: Kiểm tra hành vi thêm sản phẩm vào giỏ hàng từ trang chi tiết.
    Tiền điều kiện: Đang ở trang chi tiết của một sản phẩm còn hàng.
    Kết quả mong đợi: Hiển thị thông báo 'Product added to shopping cart.' và biểu tượng giỏ hàng tăng lên 1.
    """
    home_page.open()
    expect(home_page.product_names.first).to_be_visible()
    home_page.open_first_in_stock_product()
    expect(product_page.add_to_cart_button).to_be_enabled()

    product_page.add_to_cart()

    expect(product_page.toast_message.first).to_be_visible()
    expect(product_page.toast_message.first).to_contain_text("Product added to shopping cart")
    expect(product_page.cart_quantity_badge).to_have_text("1")


@pytest.mark.regression
@pytest.mark.ui
def test_product_detail_increase_quantity_updates_input_and_cart_badge(
    home_page: HomePage, product_page: ProductPage
) -> None:
    """
    Mục tiêu: Kiểm tra nút tăng số lượng (+) trên trang chi tiết sản phẩm.
    Tiền điều kiện: Đang ở trang chi tiết sản phẩm còn hàng với số lượng mặc định là 1.
    Kết quả mong đợi: Nhấn nút (+) tăng giá trị ô số lượng lên 2 và thêm vào giỏ cập nhật badge thành 2.
    """
    home_page.open()
    expect(home_page.product_names.first).to_be_visible()
    home_page.open_first_in_stock_product()
    expect(product_page.quantity_input).to_have_value("1")

    product_page.increase_quantity(times=1)
    expect(product_page.quantity_input).to_have_value("2")

    product_page.add_to_cart()
    expect(product_page.cart_quantity_badge).to_have_text("2")
