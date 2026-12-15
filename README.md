# Toolshop Automation Testing

[![Toolshop Automation CI](https://github.com/TT289/toolshop-automation-testing/actions/workflows/ci.yml/badge.svg)](https://github.com/TT289/toolshop-automation-testing/actions/workflows/ci.yml)
[![Python 3.12](https://img.shields.io/badge/Python-3.12-blue.svg)](https://www.python.org/)
[![Playwright](https://img.shields.io/badge/Playwright-Python-green.svg)](https://playwright.dev/python/)
[![Pytest](https://img.shields.io/badge/Pytest-9.x-orange.svg)](https://docs.pytest.org/)

## 1. Giới thiệu dự án

Đồ án môn **Kiểm thử tự động** kiểm tra các chức năng mua hàng trên Toolshop, từ tìm kiếm sản phẩm đến xác thực tài khoản và cập nhật giỏ hàng. Nhóm chạy cùng một bộ kiểm thử trên hai phiên bản để xác định lỗi hồi quy.

| Môi trường | Website | REST API | Mục đích |
| --- | --- | --- | --- |
| PROD | [Toolshop](https://practicesoftwaretesting.com) | [API PROD](https://api.practicesoftwaretesting.com) | Kiểm tra hành vi mong đợi |
| BUGGY | [Toolshop có lỗi](https://with-bugs.practicesoftwaretesting.com) | [API BUGGY](https://api-with-bugs.practicesoftwaretesting.com) | Tái hiện lỗi và so sánh với PROD |

Bộ kiểm thử hiện có **40 ca**, gồm 26 ca giao diện, 3 ca chặn hoặc giả lập yêu cầu mạng, 9 ca REST API và 2 ca BDD. Các báo cáo HTML ở mục 7 ghi lại lần chạy 38 ca trước khi nhóm bổ sung TC-39 và TC-40.

[Tra cứu API](https://api.practicesoftwaretesting.com/api/documentation) · [Xem lịch sử CI](https://github.com/TT289/toolshop-automation-testing/actions/workflows/ci.yml) · [Đọc báo cáo lỗi](docs/BUG_REPORT.md)

---

## 2. Công nghệ sử dụng

| Công cụ | Vai trò |
| --- | --- |
| Python 3.12, Pytest | Ngôn ngữ và công cụ chạy kiểm thử trong CI |
| Playwright, pytest-playwright | Điều khiển Chromium, Firefox và WebKit. Gửi yêu cầu REST bằng `APIRequestContext` |
| Page Object Model | Tách thao tác trên từng trang trong `pages/` khỏi điều kiện kiểm tra trong `tests/` |
| pytest-bdd | Mô tả luồng mua hàng bằng Gherkin và chạy các bộ dữ liệu trong `Examples` |
| pytest-html | Tạo báo cáo HTML có thể mở trực tiếp trong trình duyệt |
| pytest-xdist, pytest-rerunfailures | Chạy song song và chạy lại ca thất bại theo cấu hình CI |
| python-dotenv | Đọc địa chỉ website, API và cấu hình định tuyến từ `.env` |
| Docker Compose, GitHub Actions | Dựng hai phiên bản Toolshop trong CI và lưu báo cáo của từng lần chạy |

---

## 3. Cấu trúc thư mục

```text
toolshop-automation-testing/
├── .github/
│   └── workflows/
│       └── ci.yml                       # GitHub Actions CI (PROD matrix 3 browsers + BUGGY job)
├── pages/                               # Page Object Model (không chứa assertion)
│   ├── base_page.py                     # URL builder, header/footer chung
│   ├── home_page.py                     # Danh sách, tìm kiếm, sắp xếp, lọc danh mục, thanh trượt giá
│   ├── product_page.py                  # Chi tiết sản phẩm, +/- số lượng, Add to cart
│   ├── cart_page.py                     # Giỏ hàng, cập nhật số lượng, xóa sản phẩm, tổng tiền
│   ├── login_page.py                    # Đăng nhập
│   ├── register_page.py                 # Đăng ký tài khoản
│   ├── contact_page.py                  # Form liên hệ & tải tệp đính kèm 0 byte
│   └── account_page.py                  # Tài khoản & hồ sơ cá nhân (/account, /account/profile)
├── tests/
│   ├── ui/
│   │   ├── test_products.py             # Danh sách, tìm kiếm JSON, reset, phân trang, sort, filter, slider, GitHub tab mới
│   │   ├── test_product_detail.py       # Chi tiết sản phẩm, tăng số lượng, toast thêm giỏ hàng
│   │   ├── test_cart.py                 # Line price, cập nhật số lượng, xóa sản phẩm khỏi giỏ
│   │   ├── test_auth.py                 # Đăng nhập hợp lệ, sai thông tin, đăng xuất (storage_state)
│   │   ├── test_contact_account.py      # Contact upload file 0 byte, Profile (storage_state), nhãn điều hướng
│   │   └── test_route_mocking.py        # page.route(): chặn ảnh, mock danh sách rỗng, mock lỗi 500
│   ├── api/
│   │   └── test_api.py                  # 9 API tests bằng APIRequestContext (GET/POST, 401/404, schema, Bearer token)
│   └── bdd/
│       ├── features/
│       │   └── shopping_flow.feature    # Scenario Outline + Examples (Tìm kiếm → Chi tiết → Giỏ hàng)
│       └── step_defs/
│           └── test_shopping_flow_steps.py
├── data/
│   ├── test_data.json                   # Dữ liệu JSON cho @pytest.mark.parametrize
│   └── empty_attachment.txt             # Tệp rỗng 0 byte dùng cho test Contact upload
├── docs/
│   ├── BUG_REPORT.md                    # Báo cáo chi tiết 11 lỗi thật trên BUGGY + bằng chứng
│   └── screenshots/                     # Ảnh chụp minh chứng lỗi BUGGY, báo cáo HTML, CI và Trace Viewer
├── toolshop/
│   ├── docker-compose.yml               # Cấu hình Docker tự dựng Toolshop (sprint5 / sprint5-with-bugs) cho CI
│   ├── vhost.conf                       # Cấu hình Nginx proxy FastCGI cho Laravel API
│   └── README.md
├── conftest.py                          # Session/function fixtures, data-test setup, storage_state + sessionStorage
├── pytest.ini                           # Cấu hình markers & testpaths
├── requirements.txt                     # Danh sách thư viện Python
├── .env.example                         # Mẫu biến môi trường cho PROD / BUGGY / Docker
├── .gitignore                           # Bỏ qua .venv/, __pycache__/, test-results/, reports/, .env
└── README.md
```

---

## 4. Cài đặt

Các lệnh dưới đây dùng Python 3.12 như trong CI. Nếu đã có mã nguồn, mở terminal tại thư mục chứa `pytest.ini` và bỏ qua bước tải dự án.

```bash
git clone https://github.com/TT289/toolshop-automation-testing.git
cd toolshop-automation-testing
```

### Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m playwright install chromium firefox webkit
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

### Linux và macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m playwright install chromium firefox webkit
test -f .env || cp .env.example .env
```

Trên Linux, dùng `python -m playwright install --with-deps chromium firefox webkit` nếu cần cài thêm thư viện hệ thống.

### Cấu hình PROD mặc định

```dotenv
BASE_URL=https://practicesoftwaretesting.com
API_URL=https://api.practicesoftwaretesting.com
ROUTE_PREFIX=
API_ADDRESS_STYLE=nested
```

---

## 5. Chạy kiểm thử

### 5.1. Kiểm tra cài đặt và chạy trên PROD

Lệnh đầu liệt kê các ca Pytest nhận diện. Lệnh thứ hai mở Chromium và chạy thử một ca trang chủ. Lệnh cuối chạy toàn bộ 40 ca và tạo báo cáo.

```bash
python -m pytest --collect-only -q
python -m pytest tests/ui/test_products.py -k "homepage_load" --headed
python -m pytest -n 4 --browser chromium --html=reports/prod-report.html --self-contained-html --output=test-results/prod --tracing=retain-on-failure --screenshot=only-on-failure
```

### 5.2. Chạy theo phạm vi

| Phạm vi | Lệnh |
| --- | --- |
| Chức năng cốt lõi | `python -m pytest -m smoke` |
| Các ca có nhãn regression | `python -m pytest -m regression` |
| Giao diện | `python -m pytest -m ui` |
| REST API | `python -m pytest -m api` |
| Chặn và giả lập yêu cầu mạng | `python -m pytest -m mock` |
| Kịch bản BDD | `python -m pytest -m bdd` |
| Phân trang và lọc giá (TC-06, TC-12) | `python -m pytest tests/ui/test_products.py -k "pagination or price_slider" --headed --tracing=retain-on-failure --screenshot=only-on-failure --output=test-results/recheck` |
| Danh mục và thương hiệu (TC-39, TC-40) | `python -m pytest tests/api/test_api.py -k "categories or brands" -v` |

### 5.3. Chạy trên từng trình duyệt

```bash
python -m pytest --browser chromium
python -m pytest --browser firefox
python -m pytest --browser webkit
```

Để kiểm tra cả ba trình duyệt trong một lần gọi Pytest, dùng `python -m pytest --browser chromium --browser firefox --browser webkit`.

### 5.4. Chạy trên BUGGY

Dùng cùng phiên bản mã với lần chạy PROD. Chỉ thay đổi biến môi trường và đường dẫn lưu kết quả.

**Windows PowerShell**

```powershell
$env:BASE_URL="https://with-bugs.practicesoftwaretesting.com"
$env:API_URL="https://api-with-bugs.practicesoftwaretesting.com"
$env:ROUTE_PREFIX="/#"
$env:API_ADDRESS_STYLE="flat"
python -m pytest -n 4 --browser chromium --html=reports/buggy-report.html --self-contained-html --output=test-results/buggy --tracing=retain-on-failure --screenshot=only-on-failure
```

Các biến trên có hiệu lực trong phiên PowerShell hiện tại. Để quay về cấu hình trong `.env`, mở terminal mới và kích hoạt lại môi trường ảo.

**Linux và macOS**

```bash
BASE_URL=https://with-bugs.practicesoftwaretesting.com \
API_URL=https://api-with-bugs.practicesoftwaretesting.com \
ROUTE_PREFIX='/#' \
API_ADDRESS_STYLE=flat \
python -m pytest -n 4 --browser chromium --html=reports/buggy-report.html --self-contained-html --output=test-results/buggy --tracing=retain-on-failure --screenshot=only-on-failure
```

### 5.5. Xem báo cáo và phân tích lỗi

Mở `reports/prod-report.html` hoặc `reports/buggy-report.html` trong trình duyệt. Với các lệnh ở mục 5.1 và 5.4, Playwright lưu ảnh chụp và trace của ca giao diện thất bại trong `test-results/prod/` hoặc `test-results/buggy/`.

Lệnh PowerShell sau mở trace đầu tiên của lần chạy lại TC-06 và TC-12 nếu có.

```powershell
$trace = Get-ChildItem -Path .\test-results\recheck -Recurse -Filter trace.zip | Select-Object -First 1
if ($trace) { python -m playwright show-trace $trace.FullName }
```

### 5.6. Cấu hình GitHub Actions

[Quy trình CI](.github/workflows/ci.yml) chạy khi có push lên `main`, pull request vào `main` hoặc khi kích hoạt thủ công. Docker Compose dựng Toolshop trong CI để giảm phụ thuộc vào website công khai.

| Tác vụ | Trình duyệt | Cách chạy |
| --- | --- | --- |
| `test-prod` | Chromium, Firefox, WebKit | Mỗi trình duyệt chạy với 2 tiến trình. Mỗi ca thất bại được chạy lại tối đa 2 lần. Nếu một trình duyệt gặp lỗi, hai trình duyệt còn lại vẫn tiếp tục. |
| `test-buggy` | Chromium | Chạy với 2 tiến trình, thử lại tối đa 1 lần. `continue-on-error: true` cho phép quy trình CI thành công ngay cả khi tác vụ BUGGY thất bại. |

Mỗi tác vụ có giới hạn 15 phút. CI lưu báo cáo HTML và tệp chẩn đoán riêng cho từng môi trường và trình duyệt.

---

## 6. Danh sách 40 ca kiểm thử

### 6.1. Tìm kiếm, lọc và xem sản phẩm

| Mã | Chức năng | Tên ca kiểm thử | Các bước | Dữ liệu đầu vào | Kết quả mong đợi |
| --- | --- | --- | --- | --- | --- |
| TC-01 | Danh sách sản phẩm | `test_catalog_homepage_load_displays_products` | Mở trang chủ → Kiểm tra danh sách thẻ sản phẩm | `BASE_URL` | Hiển thị ≥ 1 sản phẩm, tên khác rỗng, giá > 0 |
| TC-02 | Tìm kiếm (DDT) | `test_search_keyword_from_json_returns_matching_products[pliers]` | Mở trang chủ → Nhập từ khóa → Nhấn Search | `data/test_data.json` (`Pliers`) | Mọi sản phẩm trả về đều chứa `"pliers"` |
| TC-03 | Tìm kiếm (DDT) | `test_search_keyword_from_json_returns_matching_products[hammer]` | Mở trang chủ → Nhập từ khóa → Nhấn Search | `data/test_data.json` (`Hammer`) | Mọi sản phẩm trả về đều chứa `"hammer"` |
| TC-04 | Tìm kiếm (DDT) | `test_search_keyword_from_json_returns_matching_products[saw]` | Mở trang chủ → Nhập từ khóa → Nhấn Search | `data/test_data.json` (`Saw`) | Mọi sản phẩm trả về đều chứa `"saw"` |
| TC-05 | Tìm kiếm | `test_search_reset_button_restores_product_catalog` | Tìm `"Pliers"` → Xác nhận caption tìm kiếm → Bấm Reset (`X`) | `"Pliers"` | Ô tìm kiếm rỗng, ẩn caption, khôi phục số sản phẩm ban đầu |
| TC-06 | Phân trang | `test_catalog_pagination_next_page_displays_different_products` | Ghi nhận danh sách trang 1 → Nhấn nút Next | Trang 1 → Trang 2 | Danh sách sản phẩm trang 2 khác trang 1 |
| TC-07 | Sắp xếp (DDT) | `test_sort_products_parametrized_orders_results_correctly[price_asc]` | Mở trang chủ → Chọn sắp xếp Giá thấp đến cao | `price,asc` | Danh sách giá tăng dần |
| TC-08 | Sắp xếp (DDT) | `test_sort_products_parametrized_orders_results_correctly[price_desc]` | Mở trang chủ → Chọn sắp xếp Giá cao đến thấp | `price,desc` | Danh sách giá giảm dần |
| TC-09 | Sắp xếp (DDT) | `test_sort_products_parametrized_orders_results_correctly[name_asc]` | Mở trang chủ → Chọn sắp xếp Tên A–Z | `name,asc` | Danh sách tên tăng dần theo bảng chữ cái |
| TC-10 | Sắp xếp (DDT) | `test_sort_products_parametrized_orders_results_correctly[name_desc]` | Mở trang chủ → Chọn sắp xếp Tên Z–A | `name,desc` | Danh sách tên giảm dần theo bảng chữ cái |
| TC-11 | Bộ lọc danh mục | `test_filter_category_hammer_returns_matching_products` | Mở trang chủ → Chọn danh mục `Hammer` | `Hammer` | Hiển thị ≥ 1 sản phẩm và tất cả đều thuộc loại Hammer |
| TC-12 | Thanh trượt giá | `test_filter_price_slider_limits_product_prices` | Kéo nút giới hạn trên về vị trí 15% chiều dài thanh trượt | Tỷ lệ `0.15` (khoảng 20 USD) | Giới hạn trên lớn hơn 0 và không quá 40. Có sản phẩm hiển thị và mọi giá đều nằm dưới hoặc bằng giới hạn trên |
| TC-13 | Footer / Tab mới | `test_footer_github_link_opens_new_tab` | Cuộn xuống footer → Nhấn liên kết GitHub | Liên kết GitHub ở chân trang | Mở tab mới trỏ tới `github.com/testsmith-io/practice-software-testing` |
| TC-14 | Chi tiết sản phẩm | `test_product_detail_open_in_stock_displays_complete_info` | Mở sản phẩm còn hàng đầu tiên → Kiểm tra thông tin chi tiết | sản phẩm còn hàng bất kỳ | Tên khớp, giá > 0, có mô tả, nút Add to cart khả dụng |
| TC-15 | Chi tiết sản phẩm | `test_product_detail_add_to_cart_shows_success_toast_and_badge` | Mở sản phẩm còn hàng → Nhấn Add to cart | Số lượng = `1` | Toast `"Product added to shopping cart"` xuất hiện, badge = `1` |
| TC-16 | Chi tiết sản phẩm | `test_product_detail_increase_quantity_updates_input_and_cart_badge` | Mở sản phẩm còn hàng → Nhấn nút `+` → Nhấn Add to cart | Tăng 1 lần (`1 → 2`) | Ô số lượng = `2`, badge giỏ hàng = `2` |

### 6.2. Giỏ hàng, xác thực, liên hệ và hồ sơ

| Mã | Chức năng | Tên ca kiểm thử | Các bước | Dữ liệu đầu vào | Kết quả mong đợi |
| --- | --- | --- | --- | --- | --- |
| TC-17 | Giỏ hàng | `test_cart_added_item_displays_accurate_line_price_and_total` | Thêm 1 sản phẩm vào giỏ → Mở giỏ hàng | Số lượng = `1` | Tên khớp, `line-price == unit_price`, `cart-total == unit_price` |
| TC-18 | Giỏ hàng | `test_cart_update_quantity_recalculates_line_price_and_total` | Thêm 1 sản phẩm → Mở giỏ → Đổi số lượng sang `2` + Enter | Số lượng = `2` | `line-price` và `cart-total` bằng `unit_price × 2` |
| TC-19 | Giỏ hàng | `test_cart_remove_item_empties_cart` | Thêm 1 sản phẩm → Mở giỏ → Nhấn nút xóa (`a.btn-danger`) | Dòng đầu tiên | Sản phẩm biến mất khỏi bảng giỏ hàng (`count == 0`) |
| TC-20 | Xác thực | `test_auth_login_valid_credentials_displays_user_name_in_header` | Tạo user mới qua API → Đăng nhập trên UI | Tài khoản ngẫu nhiên | Chuyển `/account`, header hiển thị đúng họ tên user |
| TC-21 | Xác thực (DDT) | `test_auth_login_invalid_credentials_displays_error_message[nonexistent_email]` | Mở `/auth/login` → Nhập email không tồn tại | `data/test_data.json` | Hiển thị lỗi `"Invalid email or password"`, giữ nguyên `/auth/login` |
| TC-22 | Xác thực (DDT) | `test_auth_login_invalid_credentials_displays_error_message[invalid_password_for_unknown_user]` | Mở `/auth/login` → Nhập tài khoản không hợp lệ | `data/test_data.json` | Hiển thị lỗi `"Invalid email or password"`, giữ nguyên `/auth/login` |
| TC-23 | Xác thực | `test_auth_sign_out_restores_sign_in_link` | Mở trang chủ bằng `auth_page` (`storage_state`) → Bấm Sign out | Session `storage_state` | Nút `Sign in` hiển thị trở lại trên thanh điều hướng |
| TC-24 | Liên hệ (Upload) | `test_contact_form_submit_with_empty_file_shows_success_message` | Mở `/contact` → Điền form → Upload tệp 0 byte → Gửi | `data/empty_attachment.txt` (0 byte) | Hiện thông báo `"Thanks for your message"` |
| TC-25 | Tài khoản | `test_account_profile_storage_state_displays_registered_user_details` | Mở `/account/profile` bằng `storage_state` → Kiểm tra các trường | Tài khoản `registered_user` | First name, Last name, Email, City khớp dữ liệu đăng ký |

### 6.3. Điều hướng và giả lập phản hồi

| Mã | Chức năng | Tên ca kiểm thử | Các bước | Dữ liệu đầu vào | Kết quả mong đợi |
| --- | --- | --- | --- | --- | --- |
| TC-26 | Giao diện Header | `test_navigation_header_labels_display_correct_text` | Mở trang chủ → Kiểm tra văn bản nút Contact và Search | `nav-contact`, `search-submit` | Hiển thị chính xác `"Contact"` và `"Search"` |
| TC-27 | Route / Mocking | `test_route_block_images_renders_catalog_without_image_resources` | Dùng `page.route()` chặn mọi `resource_type == "image"` → Mở trang chủ | Route abort images | Số request ảnh bị chặn > 0, tên và giá sản phẩm vẫn hiển thị |
| TC-28 | Route / Mocking | `test_route_mock_empty_products_displays_no_results_state` | Mock `/products*` trả về HTTP 200 với `data: []` → Mở trang chủ | JSON rỗng | Hiện `"There are no products found"`, 0 thẻ sản phẩm |
| TC-29 | Route / Mocking | `test_route_mock_products_server_error_handles_500_gracefully` | Mock `/products*` trả về HTTP 500 → Mở trang chủ | Status `500` | Trang vẫn hiển thị thanh điều hướng và ô tìm kiếm, không có sản phẩm |

### 6.4. REST API

| Mã | Chức năng | Tên ca kiểm thử | Các bước | Dữ liệu đầu vào | Kết quả mong đợi |
| --- | --- | --- | --- | --- | --- |
| TC-30 | API Testing | `test_api_status_get_returns_valid_json_schema` | Gửi `GET /status` qua `APIRequestContext` | `API_URL/status` | HTTP 200, `version`, `environment`, `app_name` là chuỗi không rỗng |
| TC-31 | API Testing | `test_api_products_get_returns_valid_paginated_schema` | Gửi `GET /products?page=1` | `page=1` | HTTP 200, `current_page` là số nguyên, `data` khác rỗng, sản phẩm đầu có `id`, `name`, `price`, `description` |
| TC-32 | API Testing | `test_api_product_invalid_id_returns_404_not_found` | Gửi `GET /products/nonexistent-product-id-99999` | ID không tồn tại | HTTP 404, JSON chứa trường `message` |
| TC-33 | API Testing | `test_api_auth_register_and_login_returns_bearer_token` | `POST /users/register` → `POST /users/login` | User & password mạnh ngẫu nhiên | HTTP 201 & 200, nhận `access_token` và `token_type: bearer` |
| TC-34 | API Testing | `test_api_users_me_with_token_returns_profile_without_password` | Gửi `GET /users/me` kèm header `Authorization: Bearer <token>` | JWT token | HTTP 200, email/name khớp, **không lộ trường `password`** |
| TC-35 | API Testing | `test_api_users_me_without_token_returns_401_unauthorized` | Gửi `GET /users/me` không có header Authorization | Không token | HTTP 401 Unauthorized |
| TC-36 | API Testing | `test_api_messages_post_creates_contact_message` | Gửi `POST /messages` với payload hợp lệ | `data/test_data.json` | HTTP 200/201, phản hồi khớp `subject` và `message` |

### 6.5. Luồng mua hàng BDD

| Mã | Chức năng | Tên ca kiểm thử | Các bước | Dữ liệu đầu vào | Kết quả mong đợi |
| --- | --- | --- | --- | --- | --- |
| TC-37 | BDD (Scenario Outline) | `test_search_product_inspect_detail_add_to_cart_and_verify_cart[Bolt Cutters-1]` | Tìm `Bolt Cutters` → Xem chi tiết → Thêm 1 sản phẩm → Kiểm tra giỏ | `Bolt Cutters`, số lượng `1` | Giỏ hàng hiển thị đúng tên, số lượng `1`, `line-price` & `cart-total` |
| TC-38 | BDD (Scenario Outline) | `test_search_product_inspect_detail_add_to_cart_and_verify_cart[Claw Hammer-2]` | Tìm `Claw Hammer` → Xem chi tiết → Tăng số lượng lên 2 → Thêm → Kiểm tra giỏ | `Claw Hammer`, số lượng `2` | Giỏ hàng hiển thị đúng tên, số lượng `2`, `line-price` & `cart-total` |

### 6.6. API danh mục và thương hiệu

| Mã | Chức năng | Tên ca kiểm thử | Các bước | Dữ liệu đầu vào | Kết quả mong đợi |
| --- | --- | --- | --- | --- | --- |
| TC-39 | API Testing | `test_api_categories_get_returns_valid_list` | Gửi `GET /categories` qua `APIRequestContext` | `API_URL/categories` | HTTP 200, danh sách khác rỗng, phần tử đầu có `id`, `name`, `slug` |
| TC-40 | API Testing | `test_api_brands_get_returns_valid_list` | Gửi `GET /brands` qua `APIRequestContext` | `API_URL/brands` | HTTP 200, danh sách khác rỗng, phần tử đầu có `id`, `name`, `slug` |

---

## 7. Kết quả kiểm thử và minh chứng

### 7.1. Kết quả theo từng lần chạy

| Ngày | Môi trường và phạm vi | Số ca đã chạy | Đạt | Thất bại |
| --- | --- | ---: | ---: | ---: |
| 10/12/2026 | PROD · Bộ kiểm thử ban đầu (Local) | 38 | 38 | 0 |
| 10/12/2026 | BUGGY · Cùng bộ kiểm thử (Local & CI) | 38 | 23 | 15 |
| 15/12/2026 | PROD · GitHub Actions CI (`#49567063619` · Chromium, Firefox, WebKit) | 40 | 40 | 0 |
| 15/12/2026 | BUGGY · GitHub Actions CI (`#49567063619` · Chromium, `continue-on-error: true`) | 40 | 26 | 14 |

**Bộ 40 ca hiện tại.** Sau khi [PR #4](https://github.com/TT289/toolshop-automation-testing/pull/4) bổ sung TC-39 và TC-40 và [PR #7](https://github.com/TT289/toolshop-automation-testing/pull/7) chuẩn hóa cấu hình biến môi trường + bộ định vị phân trang, toàn bộ **40/40 ca** đều đạt xanh trên cả 3 trình duyệt (`Chromium`, `Firefox`, `WebKit`) trong GitHub Actions CI.

**Phân loại lỗi trên BUGGY.** Theo [báo cáo lỗi](docs/BUG_REPORT.md), các ca thất bại được phân loại thành **10 lỗi thật riêng biệt (`BUG-01` đến `BUG-10`)** (đã gộp trùng nguyên nhân gốc) và tách riêng 2 khác biệt môi trường / phiên bản giao diện (TC-28 `no-results` và khác biệt selector phân trang `.pagination-next a`) không tính vào số lỗi.

### 7.2. Báo cáo và hình ảnh minh chứng

| Minh chứng | Nội dung |
| --- | --- |
| [GitHub Actions CI](docs/screenshots/ci_github_actions.png) | Ba tác vụ PROD thành công trên Chromium, Firefox và WebKit. Tác vụ BUGGY trên Chromium phát hiện lỗi và upload đầy đủ artifact. |
| [Playwright Trace Viewer](docs/screenshots/trace_viewer.png) | Trình xem vết thực thi tái hiện trực quan các bước và lỗi `BUG-02` trong giỏ hàng. |
| [Báo cáo HTML trên PROD](docs/screenshots/prod_html_report.png) | Báo cáo `pytest-html` (`--self-contained-html`) đạt 100% xanh trên PROD. |
| [Báo cáo HTML trên BUGGY](docs/screenshots/buggy_html_report.png) | Báo cáo hồi quy trên BUGGY ghi nhận đầy đủ các ca thất bại kèm chi tiết assertion. |

#### Ảnh kết quả GitHub Actions CI
![GitHub Actions CI – PROD 3 trình duyệt xanh và job BUGGY](docs/screenshots/ci_github_actions.png)

#### Ảnh Playwright Trace Viewer
![Playwright Trace Viewer – Gỡ lỗi BUG-02 trên BUGGY](docs/screenshots/trace_viewer.png)

#### Ví dụ lỗi thực tế BUG-02 (thành tiền dòng hiển thị `$00.00`)
![BUG-02 – Thành tiền hiển thị sai trong giỏ hàng](docs/screenshots/bug02_cart_line_price_zero.png)

---

## 8. Phân công nhiệm vụ (Nhóm 2 thành viên — chia đều 50% / 50%)

Nhóm gồm **2 thành viên**, chia đều khối lượng công việc theo từng nhóm chức năng, phạm vi kiểm thử (mỗi người **20/40 test cases** và **5/10 lỗi BUGGY**), đồng thời thực hiện **review & approve chéo 2 chiều** trên GitHub trước khi hợp nhất vào `main`.

### 8.1. Bảng phân công chi tiết

| Thành viên | Tỷ lệ | Nhóm công việc & Code phụ trách | Phạm vi ca kiểm thử (20 ca / người) | Lỗi BUGGY phụ trách (5 lỗi / người) | Lịch sử Pull Requests |
| --- | :---: | --- | --- | --- | --- |
| **Phùng Tiến Trung**<br>`23IT289` · [@TT289](https://github.com/TT289) | **50%** | - Khởi tạo cấu trúc dự án, `.gitignore`, `pytest.ini`, `conftest.py` (fixtures `session`/`function`, `data-test`, `storage_state` + `sessionStorage`).<br>- Xây dựng Page Objects: `BasePage`, `HomePage`, `ProductPage`, `RegisterPage`.<br>- Viết test UI Danh sách, Tìm kiếm (DDT JSON), Sắp xếp, Lọc danh mục, Thanh trượt giá, Tab mới GitHub, Chi tiết sản phẩm và Route/Mocking (`page.route()`).<br>- Cấu hình Docker (`toolshop/`) & GitHub Actions CI (`ci.yml`), chuẩn hóa kiểm tra Bước 12.<br>- Review & Approve PR của thành viên 2. | **20 ca:** `TC-01` → `TC-16` (Catalog, Search, Filter, Slider, New Tab, Product Detail) và `TC-26` → `TC-29` (Header, Route & Mocking). | **5 lỗi:** `BUG-04`, `BUG-05`, `BUG-06`, `BUG-07`, `BUG-10` (Số lượng `+`, Toast giỏ hàng, Thanh trượt giá, Header `User Data not found`, Lỗi chính tả giao diện). | Mở [#1](https://github.com/TT289/toolshop-automation-testing/pull/1), [#2](https://github.com/TT289/toolshop-automation-testing/pull/2), [#3](https://github.com/TT289/toolshop-automation-testing/pull/3), [#5](https://github.com/TT289/toolshop-automation-testing/pull/5), [#7](https://github.com/TT289/toolshop-automation-testing/pull/7).<br>Review & Approve [#4](https://github.com/TT289/toolshop-automation-testing/pull/4), [#6](https://github.com/TT289/toolshop-automation-testing/pull/6). |
| **Đặng Công Bằng**<br>`23IT019` · [@Bang0409](https://github.com/Bang0409) | **50%** | - Phụ trách nhóm Page Objects nghiệp vụ: `CartPage`, `LoginPage`, `ContactPage`, `AccountPage`.<br>- Phụ trách kiểm thử Giỏ hàng, Xác thực (Đăng nhập/Đăng xuất), Liên hệ (Upload 0 byte), Hồ sơ cá nhân (`storage_state`), luồng BDD (`pytest-bdd`) và mở rộng REST API (`GET /categories`, `GET /brands` bằng `APIRequestContext`).<br>- Thực thi kiểm thử hồi quy chéo trên PROD & BUGGY, kiểm chứng log/trace, tổng hợp bảng test cases & biên tập tài liệu `README.md`, `docs/BUG_REPORT.md`.<br>- Review, Approve & Merge các PR trên nhánh `main` được bảo vệ. | **20 ca:** `TC-17` → `TC-25` (Cart, Auth, Contact, Account) và `TC-30` → `TC-40` (9 ca REST API & 2 kịch bản BDD). | **5 lỗi:** `BUG-01`, `BUG-02`, `BUG-03`, `BUG-08`, `BUG-09` (API lộ `password`, Thành tiền `$00.00`, Xóa sản phẩm giỏ hàng, Profile đảo Họ/Tên & `City not found`, Contact `Subject is required`). | Mở [#4](https://github.com/TT289/toolshop-automation-testing/pull/4), [#6](https://github.com/TT289/toolshop-automation-testing/pull/6).<br>Review, Approve & Merge [#5](https://github.com/TT289/toolshop-automation-testing/pull/5), [#7](https://github.com/TT289/toolshop-automation-testing/pull/7). |

### 8.2. Quy trình phối hợp & kiểm tra chéo
- **Phân chia vấn đáp & bảo vệ:** Mỗi thành viên nắm vững toàn bộ kiến trúc chung của dự án và chịu trách nhiệm trình bày sâu đúng **20 test cases + 5 lỗi BUGGY** mình phụ trách.
- **Kiểm tra chéo (Cross-review):** Mọi thay đổi lên nhánh `main` đều đi qua Pull Request, chạy tự động CI trên cả 3 trình duyệt (`Chromium`, `Firefox`, `WebKit`) + job `BUGGY`, và bắt buộc có **Approval** từ thành viên còn lại theo Ruleset `Protect main`.

---

## 9. Sử dụng AI trong dự án

Nhóm sử dụng trợ lý AI để gợi ý cấu trúc Page Object, cách tái sử dụng phiên đăng nhập và cách tổ chức các ca kiểm thử UI, API, BDD và giả lập phản hồi. AI cũng hỗ trợ soạn cấu hình Docker Compose, GitHub Actions và biên tập README.

Khi phân tích TC-06 và TC-12, nhóm dùng AI để đối chiếu log Pytest với trace và đề xuất điều chỉnh thời gian chờ. Việc kiểm chứng trên website thật cần dựa vào kết quả chạy lại của hai ca này.
