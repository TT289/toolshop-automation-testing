"""UI tests for product catalog, search, sorting, category filter, price slider, and footer."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest
from playwright.sync_api import expect

from pages.home_page import HomePage

DATA_FILE = Path(__file__).resolve().parents[2] / "data" / "test_data.json"
with DATA_FILE.open(encoding="utf-8") as _fp:
    _TEST_DATA = json.load(_fp)


@pytest.mark.smoke
@pytest.mark.ui
def test_catalog_homepage_load_displays_products(home_page: HomePage) -> None:
    """
    Mục tiêu: Kiểm tra trang chủ tải thành công và hiển thị danh sách sản phẩm.
    Tiền điều kiện: Truy cập trang chủ Toolshop từ biến môi trường BASE_URL.
    Kết quả mong đợi: Có ít nhất 1 sản phẩm hiển thị với tên không rỗng và giá > 0.
    """
    home_page.open()
    expect(home_page.product_names.first).to_be_visible()

    names = home_page.get_product_names()
    prices = home_page.get_product_prices()
    assert len(names) > 0, "Homepage should display at least one product."
    assert all(len(name) > 0 for name in names), "Every product should have a non-empty name."
    assert len(prices) == len(names), "Every product card should display a price."
    assert all(price > 0 for price in prices), "Displayed product prices should be positive."


@pytest.mark.regression
@pytest.mark.ui
@pytest.mark.parametrize(
    "search_case",
    _TEST_DATA["search_keywords"],
    ids=lambda c: c["keyword"].lower(),
)
def test_search_keyword_from_json_returns_matching_products(
    home_page: HomePage, search_case: dict[str, str]
) -> None:
    """
    Mục tiêu: Kiểm thử hướng dữ liệu (Data-Driven) tìm kiếm sản phẩm đọc từ file JSON.
    Tiền điều kiện: Trang chủ hiển thị thanh tìm kiếm và danh sách sản phẩm ban đầu.
    Kết quả mong đợi: Tất cả sản phẩm trả về đều chứa từ khóa tìm kiếm (không phân biệt hoa thường).
    """
    home_page.open()
    expect(home_page.product_names.first).to_be_visible()

    home_page.search_product(search_case["keyword"])
    expect(home_page.product_names.first).to_be_visible()

    names = home_page.get_product_names()
    assert len(names) > 0, f"Expected products matching '{search_case['keyword']}'."
    for name in names:
        assert search_case["expected_substring"] in name.lower(), (
            f"Product '{name}' does not match keyword '{search_case['keyword']}'."
        )


@pytest.mark.regression
@pytest.mark.ui
def test_search_reset_button_restores_product_catalog(home_page: HomePage) -> None:
    """
    Mục tiêu: Kiểm tra nút Reset tìm kiếm ('X') xóa từ khóa và khôi phục danh sách sản phẩm.
    Tiền điều kiện: Người dùng đã tìm kiếm từ khóa 'Pliers' trên trang chủ.
    Kết quả mong đợi: Ô tìm kiếm rỗng và danh sách sản phẩm ban đầu được khôi phục nhiều hơn kết quả lọc.
    """
    home_page.open()
    expect(home_page.product_names.first).to_be_visible()
    initial_count = home_page.product_names.count()

    home_page.search_product("Pliers")
    expect(home_page.search_caption).to_be_visible()
    expect(home_page.search_caption).to_contain_text("Pliers")

    home_page.reset_search()
    expect(home_page.search_input).to_have_value("")
    expect(home_page.search_caption).to_be_hidden()
    expect(home_page.product_names).to_have_count(initial_count)


@pytest.mark.regression
@pytest.mark.ui
def test_catalog_pagination_next_page_displays_different_products(
    home_page: HomePage,
) -> None:
    """
    Mục tiêu: Kiểm tra chức năng phân trang chuyển sang trang 2 hiển thị sản phẩm mới.
    Tiền điều kiện: Trang chủ hiển thị trang 1 với nhiều hơn 1 trang sản phẩm.
    Kết quả mong đợi: Danh sách tên sản phẩm ở trang 2 khác với danh sách ở trang 1.
    """
    home_page.open()
    expect(home_page.product_names.first).to_be_visible()
    page1_names = home_page.get_product_names()

    home_page.go_to_next_page()
    expect(home_page.product_names.first).to_be_visible()
    page2_names = home_page.get_product_names()

    assert len(page2_names) > 0, "Page 2 should display products."
    assert page2_names != page1_names, "Page 2 products should differ from Page 1."


@pytest.mark.regression
@pytest.mark.ui
@pytest.mark.parametrize(
    "sort_case",
    _TEST_DATA["sort_options"],
    ids=lambda c: c["value"].replace(",", "_"),
)
def test_sort_products_parametrized_orders_results_correctly(
    home_page: HomePage, sort_case: dict[str, object]
) -> None:
    """
    Mục tiêu: Kiểm tra sắp xếp sản phẩm theo giá và tên (tăng/giảm dần) bằng parametrize.
    Tiền điều kiện: Trang chủ hiển thị dropdown sắp xếp và danh sách sản phẩm.
    Kết quả mong đợi: Danh sách sản phẩm sau khi chọn tiêu chí được sắp xếp đúng thứ tự yêu cầu.
    """
    home_page.open()
    expect(home_page.product_names.first).to_be_visible()

    home_page.sort_by(str(sort_case["value"]))
    expect(home_page.product_names.first).to_be_visible()

    ascending = bool(sort_case["ascending"])
    if sort_case["field"] == "price":
        prices = home_page.get_product_prices()
        assert len(prices) > 1, "Need multiple products to verify price sorting."
        expected = sorted(prices, reverse=not ascending)
        assert prices == expected, f"Prices not sorted ({sort_case['value']}): {prices}"
    else:
        names = [n.lower() for n in home_page.get_product_names()]
        assert len(names) > 1, "Need multiple products to verify name sorting."
        expected_names = sorted(names, reverse=not ascending)
        assert names == expected_names, f"Names not sorted ({sort_case['value']}): {names}"


@pytest.mark.regression
@pytest.mark.ui
def test_filter_category_hammer_returns_matching_products(home_page: HomePage) -> None:
    """
    Mục tiêu: Kiểm tra bộ lọc danh mục (Category) lọc đúng các sản phẩm thuộc nhóm Hammer.
    Tiền điều kiện: Trang chủ đã tải danh sách sản phẩm và bộ lọc danh mục bên trái.
    Kết quả mong đợi: Hiển thị ít nhất 1 sản phẩm và tất cả sản phẩm đều thuộc loại Hammer.
    """
    home_page.open()
    expect(home_page.product_names.first).to_be_visible()

    home_page.filter_by_category("Hammer")
    expect(home_page.product_names.first).to_be_visible()

    names = home_page.get_product_names()
    assert len(names) > 0, "Category filter 'Hammer' should return at least one product."
    for name in names:
        assert "hammer" in name.lower(), (
            f"Filtered product '{name}' does not belong to category 'Hammer'."
        )


@pytest.mark.regression
@pytest.mark.ui
def test_filter_price_slider_limits_product_prices(home_page: HomePage) -> None:
    """
    Mục tiêu: Kiểm thử thanh trượt lọc giá (Price Range Slider) trên trang chủ.
    Tiền điều kiện: Trang chủ hiển thị thanh trượt giá với phạm vi mặc định 1-100.
    Kết quả mong đợi: Sau khi kéo mức giá tối đa xuống ~15% thanh trượt, mọi sản phẩm
    hiển thị đều có giá nhỏ hơn hoặc bằng giá trị tối đa trên thanh trượt.
    """
    home_page.open()
    expect(home_page.product_names.first).to_be_visible()

    max_price = home_page.drag_max_price_slider_to_ratio(0.15)
    assert 0 < max_price <= 40, f"Expected slider max handle <= 40, got {max_price}."

    expect(home_page.product_prices.first).to_be_visible()
    prices = home_page.get_product_prices()
    assert len(prices) > 0, "Filtered price range should still display affordable products."
    for price in prices:
        assert price <= max_price, (
            f"Product price ${price:.2f} exceeds slider upper limit ${max_price}."
        )


@pytest.mark.regression
@pytest.mark.ui
def test_footer_github_link_opens_new_tab(home_page: HomePage) -> None:
    """
    Mục tiêu: Kiểm thử mở tab mới khi nhấp vào liên kết GitHub ở chân trang (footer).
    Tiền điều kiện: Trang chủ hiển thị đầy đủ khu vực footer.
    Kết quả mong đợi: Một tab trình duyệt mới mở ra và điều hướng tới repository GitHub của Toolshop.
    """
    home_page.open()
    expect(home_page.footer_github_link).to_be_visible()

    new_tab = home_page.open_github_footer_in_new_tab()
    try:
        expect(new_tab).to_have_url(re.compile(r"github\.com/testsmith-io/practice-software-testing"))
    finally:
        new_tab.close()
