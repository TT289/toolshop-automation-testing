"""UI tests for shopping cart calculations, quantity updates, and item removal."""

from __future__ import annotations

import pytest
from playwright.sync_api import expect

from pages.cart_page import CartPage
from pages.home_page import HomePage
from pages.product_page import ProductPage


@pytest.mark.smoke
@pytest.mark.ui
def test_cart_added_item_displays_accurate_line_price_and_total(
    home_page: HomePage, product_page: ProductPage, cart_page: CartPage
) -> None:
    """
    Mục tiêu: Kiểm tra giỏ hàng hiển thị chính xác tên sản phẩm, đơn giá, thành tiền dòng và tổng tiền.
    Tiền điều kiện: Thêm 1 sản phẩm còn hàng vào giỏ từ trang chi tiết.
    Kết quả mong đợi: Tên khớp sản phẩm đã thêm, line-price bằng đơn giá và cart-total bằng đơn giá.
    """
    home_page.open()
    expect(home_page.product_names.first).to_be_visible()
    selected_name = home_page.open_first_in_stock_product()
    expect(product_page.unit_price).to_be_visible()
    expected_price = product_page.get_unit_price_value()

    product_page.add_to_cart()
    expect(product_page.cart_quantity_badge).to_have_text("1")

    product_page.click_nav_cart()
    expect(cart_page.product_titles.first).to_contain_text(selected_name)
    expect(cart_page.product_quantities.first).to_have_value("1")

    line_price = cart_page.get_line_price_value(0)
    cart_total = cart_page.get_cart_total_value()
    assert line_price == pytest.approx(expected_price, abs=0.01), (
        f"Expected line price ${expected_price:.2f}, got ${line_price:.2f}."
    )
    assert cart_total == pytest.approx(expected_price, abs=0.01), (
        f"Expected cart total ${expected_price:.2f}, got ${cart_total:.2f}."
    )


@pytest.mark.regression
@pytest.mark.ui
def test_cart_update_quantity_recalculates_line_price_and_total(
    home_page: HomePage, product_page: ProductPage, cart_page: CartPage
) -> None:
    """
    Mục tiêu: Kiểm tra cập nhật số lượng trong giỏ hàng tính lại thành tiền và tổng tiền chính xác.
    Tiền điều kiện: Giỏ hàng đã có 1 sản phẩm với số lượng 1.
    Kết quả mong đợi: Khi đổi số lượng sang 2, thành tiền dòng và tổng tiền đều nhân đôi.
    """
    home_page.open()
    expect(home_page.product_names.first).to_be_visible()
    home_page.open_first_in_stock_product()
    expect(product_page.unit_price).to_be_visible()
    unit_price = product_page.get_unit_price_value()

    product_page.add_to_cart()
    expect(product_page.cart_quantity_badge).to_have_text("1")

    product_page.click_nav_cart()
    expect(cart_page.product_titles.first).to_be_visible()

    cart_page.update_item_quantity(2, row_index=0)
    expected_double = f"${unit_price * 2:.2f}"
    expect(cart_page.cart_total).to_contain_text(expected_double)
    expect(cart_page.line_prices.first).to_contain_text(expected_double)


@pytest.mark.regression
@pytest.mark.ui
def test_cart_remove_item_empties_cart(
    home_page: HomePage, product_page: ProductPage, cart_page: CartPage
) -> None:
    """
    Mục tiêu: Kiểm tra chức năng xóa sản phẩm khỏi giỏ hàng.
    Tiền điều kiện: Giỏ hàng đang chứa 1 sản phẩm.
    Kết quả mong đợi: Sau khi bấm nút xóa, sản phẩm biến mất khỏi danh sách giỏ hàng.
    """
    home_page.open()
    expect(home_page.product_names.first).to_be_visible()
    home_page.open_first_in_stock_product()
    expect(product_page.add_to_cart_button).to_be_enabled()

    product_page.add_to_cart()
    expect(product_page.cart_quantity_badge).to_have_text("1")

    product_page.click_nav_cart()
    expect(cart_page.product_titles).to_have_count(1)

    cart_page.remove_item(row_index=0)
    expect(cart_page.product_titles).to_have_count(0)
