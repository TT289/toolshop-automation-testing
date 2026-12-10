# Toolshop Automation Testing Suite (Playwright + Pytest + BDD + CI/CD)

[![Toolshop Automation CI](https://github.com/TT289/toolshop-automation-testing/actions/workflows/ci.yml/badge.svg)](https://github.com/TT289/toolshop-automation-testing/actions/workflows/ci.yml)
[![Python 3.12](https://img.shields.io/badge/Python-3.12-blue.svg)](https://www.python.org/)
[![Playwright](https://img.shields.io/badge/Playwright-Python-green.svg)](https://playwright.dev/python/)
[![Pytest](https://img.shields.io/badge/Pytest-9.x-orange.svg)](https://docs.pytest.org/)

## 1. Giới thiệu dự án

Đồ án cuối kỳ môn **Kiểm thử tự động (Automation Testing)** xây dựng bộ kiểm thử tự động hoàn chỉnh cho hệ thống thương mại điện tử **Toolshop (Practice Software Testing)**:

- **Môi trường PROD (phát triển & kiểm chứng xanh 100%):**
  - Web UI: `https://practicesoftwaretesting.com`
  - REST API: `https://api.practicesoftwaretesting.com`
  - Swagger: `https://api.practicesoftwaretesting.com/api/documentation`
- **Môi trường BUGGY (kiểm thử hồi quy — bắt lỗi thực tế không sửa code test):**
  - Web UI: `https://with-bugs.practicesoftwaretesting.com`
  - REST API: `https://api-with-bugs.practicesoftwaretesting.com`

**Kết quả thực nghiệm đã xác minh:**
- **PROD:** `40/40 passed` (**100% xanh** trên cả 3 trình duyệt Chromium, Firefox, WebKit).
- **BUGGY (chạy nguyên bộ test, chỉ đổi biến môi trường):** `25 passed, 15 failed` — phát hiện **11 lỗi thật riêng biệt** (gồm lỗ hổng bảo mật API lộ trường `password`, sai tính toán thành tiền giỏ hàng `$00.00`, lỗi xóa sản phẩm, lỗi nút `+` tăng số lượng, lỗi thanh trượt lọc giá, mất phân trang, lỗi Profile đảo ngược Họ/Tên & `City not found`, lỗi form Contact `Subject is required`...) được ghi nhận đầy đủ kèm ảnh chụp và trace tại [docs/BUG_REPORT.md](docs/BUG_REPORT.md).

---

## 2. Công nghệ sử dụng

| Công nghệ / Thư viện | Vai trò trong dự án |
| --- | --- |
| **Python 3.12** | Ngôn ngữ lập trình chính |
| **Playwright Python** | Tự động hóa trình duyệt đa nền tảng (Chromium, Firefox, WebKit) & `APIRequestContext` |
| **Pytest & pytest-playwright** | Test runner, fixture lifecycle (`session`, `function`), marker, auto-wait `expect()` |
| **Page Object Model (POM)** | Tách biệt locator/tương tác trang (`pages/`) khỏi kịch bản kiểm thử (`tests/`) |
| **pytest-bdd** | Kiểm thử hướng hành vi (Gherkin `.feature`, `Scenario Outline`, `Examples`) |
| **pytest-html** | Xuất báo cáo HTML tự chứa (`--self-contained-html`) |
| **pytest-rerunfailures** | Tự động chạy lại test fail do lỗi mạng/flaky trên CI (`--reruns`) |
| **pytest-xdist** | Chạy song song đa tiến trình (`-n 4` ở máy cá nhân, giới hạn `-n 2` trên CI) |
| **python-dotenv** | Nạp biến môi trường `BASE_URL`, `API_URL`, `ROUTE_PREFIX` từ file `.env` |
| **GitHub Actions & Docker** | Pipeline CI/CD ma trận 3 trình duyệt trên Toolshop tự dựng bằng Docker |

---

## 3. Cấu trúc thư mục

```text
toolshop-automation/
├── .github/
│   └── workflows/
│       └── ci.yml                       # GitHub Actions CI (PROD matrix 3 browsers + BUGGY job)
├── pages/                               # Page Object Model (KHÔNG chứa assertion)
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

## 4. Hướng dẫn cài đặt

### Bước 1: Tạo môi trường ảo và cài đặt thư viện

```bash
python -m venv .venv

# Windows (PowerShell)
.\.venv\Scripts\Activate.ps1

# Linux / macOS
source .venv/bin/activate

pip install -r requirements.txt
```

### Bước 2: Cài đặt trình duyệt Playwright

```bash
playwright install chromium firefox webkit
```

*(Trên Linux/CI thêm cờ `--with-deps`: `playwright install --with-deps`)*

### Bước 3: Cấu hình biến môi trường

Sao chép `.env.example` thành `.env`:

```bash
cp .env.example .env
```

Mặc định `.env` trỏ tới môi trường **PROD** công khai:

```env
BASE_URL=https://practicesoftwaretesting.com
API_URL=https://api.practicesoftwaretesting.com
ROUTE_PREFIX=
API_ADDRESS_STYLE=nested
```

---

## 5. Hướng dẫn chạy test

### 5.1. Chạy toàn bộ bộ test trên PROD (song song với pytest-xdist + HTML report)

```bash
pytest -n 4 --browser chromium --html=reports/prod-report.html --self-contained-html --tracing=retain-on-failure --screenshot=only-on-failure
```

### 5.2. Chạy theo từng marker

```bash
# Nhóm Smoke test (nhanh, kiểm tra luồng cốt lõi)
pytest -m smoke

# Nhóm Regression
pytest -m regression

# Nhóm API tests (Playwright APIRequestContext)
pytest -m api

# Nhóm UI tests
pytest -m ui

# Nhóm Route & Mocking tests
pytest -m mock

# Nhóm BDD (pytest-bdd)
pytest -m bdd
```

### 5.3. Chạy trên từng trình duyệt (Chromium, Firefox, WebKit)

```bash
# Chromium
pytest --browser chromium

# Firefox
pytest --browser firefox

# WebKit
pytest --browser webkit

# Chạy cả 3 trình duyệt liên tiếp
pytest --browser chromium --browser firefox --browser webkit
```

### 5.4. Chạy Regression trên môi trường BUGGY (không sửa code test)

**Windows PowerShell:**
```powershell
$env:BASE_URL="https://with-bugs.practicesoftwaretesting.com"
$env:API_URL="https://api-with-bugs.practicesoftwaretesting.com"
$env:ROUTE_PREFIX="/#"
$env:API_ADDRESS_STYLE="flat"
pytest -n 4 --browser chromium --output=test-results/buggy --tracing=retain-on-failure --screenshot=only-on-failure --html=reports/buggy-report.html --self-contained-html
```

**Linux / macOS:**
```bash
BASE_URL=https://with-bugs.practicesoftwaretesting.com \
API_URL=https://api-with-bugs.practicesoftwaretesting.com \
ROUTE_PREFIX=/# \
API_ADDRESS_STYLE=flat \
pytest -n 4 --browser chromium --output=test-results/buggy --tracing=retain-on-failure --screenshot=only-on-failure --html=reports/buggy-report.html --self-contained-html
```

### 5.5. Mở Playwright Trace Viewer để gỡ lỗi

Khi test fail, file `trace.zip` được lưu tự động trong `test-results/<ten-test>/trace.zip`. Mở bằng lệnh:

```bash
playwright show-trace test-results/buggy/<ten-test>/trace.zip
```

### 5.6. Giải thích cấu hình CI (`pytest-xdist`, `pytest-rerunfailures`, Docker)

- **Vì sao dùng Toolshop Docker trong CI?** Website công khai `practicesoftwaretesting.com` đặt sau Cloudflare, thường chặn trình duyệt headless chạy từ dải IP máy chủ GitHub Actions. Dùng `toolshop/docker-compose.yml` giúp CI chạy độc lập, ổn định và không bị Cloudflare chặn.
- **Vì sao giới hạn `-n 2` trong CI nhưng dùng `-n 4` ở máy cá nhân?** Runner `ubuntu-latest` miễn phí của GitHub Actions chỉ có 2–4 vCPU và RAM hạn chế; đồng thời 4 container Docker (MariaDB, Laravel API, Nginx, Angular UI) cũng tiêu thụ tài nguyên. Giới hạn `-n 2` tránh quá tải CPU/RAM gây timeout giả.
- **Vì sao bật `--reruns 2 --reruns-delay 2` trong CI?** Giúp xử lý các lỗi chập chờn tạm thời (flaky) do độ trễ mạng hoặc quá tải tức thời khi khởi động dịch vụ, trong khi vẫn giữ lỗi thực tế fail sau khi thử lại.

---

## 6. Bảng danh sách Test Cases (40 Test Cases)

| ID | Nhóm chức năng | Tên test case | Mô tả & Bước thực hiện | Dữ liệu đầu vào | Kết quả mong đợi |
| --- | --- | --- | --- | --- | --- |
| TC-01 | Danh sách SP | `test_catalog_homepage_load_displays_products` | Mở trang chủ → Kiểm tra danh sách thẻ sản phẩm | `BASE_URL` | Hiển thị ≥ 1 sản phẩm, tên khác rỗng, giá > 0 |
| TC-02 | Tìm kiếm (DDT) | `test_search_keyword_from_json_returns_matching_products[pliers]` | Mở trang chủ → Nhập từ khóa → Nhấn Search | `data/test_data.json` (`Pliers`) | Mọi sản phẩm trả về đều chứa `"pliers"` |
| TC-03 | Tìm kiếm (DDT) | `test_search_keyword_from_json_returns_matching_products[hammer]` | Mở trang chủ → Nhập từ khóa → Nhấn Search | `data/test_data.json` (`Hammer`) | Mọi sản phẩm trả về đều chứa `"hammer"` |
| TC-04 | Tìm kiếm (DDT) | `test_search_keyword_from_json_returns_matching_products[saw]` | Mở trang chủ → Nhập từ khóa → Nhấn Search | `data/test_data.json` (`Saw`) | Mọi sản phẩm trả về đều chứa `"saw"` |
| TC-05 | Tìm kiếm | `test_search_reset_button_restores_product_catalog` | Tìm `"Pliers"` → Xác nhận caption tìm kiếm → Bấm Reset (`X`) | `"Pliers"` | Ô tìm kiếm rỗng, ẩn caption, khôi phục số SP ban đầu |
| TC-06 | Phân trang | `test_catalog_pagination_next_page_displays_different_products` | Ghi nhận danh sách trang 1 → Nhấn nút Next | Trang 1 → Trang 2 | Danh sách sản phẩm trang 2 khác trang 1 |
| TC-07 | Sắp xếp (DDT) | `test_sort_products_parametrized_orders_results_correctly[price_asc]` | Mở trang chủ → Chọn sắp xếp Giá thấp đến cao | `price,asc` | Danh sách giá tăng dần |
| TC-08 | Sắp xếp (DDT) | `test_sort_products_parametrized_orders_results_correctly[price_desc]` | Mở trang chủ → Chọn sắp xếp Giá cao đến thấp | `price,desc` | Danh sách giá giảm dần |
| TC-09 | Sắp xếp (DDT) | `test_sort_products_parametrized_orders_results_correctly[name_asc]` | Mở trang chủ → Chọn sắp xếp Tên A–Z | `name,asc` | Danh sách tên tăng dần theo bảng chữ cái |
| TC-10 | Sắp xếp (DDT) | `test_sort_products_parametrized_orders_results_correctly[name_desc]` | Mở trang chủ → Chọn sắp xếp Tên Z–A | `name,desc` | Danh sách tên giảm dần theo bảng chữ cái |
| TC-11 | Bộ lọc danh mục | `test_filter_category_hammer_returns_matching_products` | Mở trang chủ → Tick checkbox danh mục `Hammer` | `Hammer` | Hiển thị ≥ 1 sản phẩm và tất cả đều thuộc loại Hammer |
| TC-12 | Thanh trượt giá | `test_filter_price_slider_limits_product_prices` | Kéo tay cầm max của `ngx-slider` về 15% thanh trượt | Tỷ lệ `0.15` (~$20) | Giá trị thanh trượt ≤ 40 và mọi sản phẩm có giá ≤ max slider |
| TC-13 | Footer / Tab mới | `test_footer_github_link_opens_new_tab` | Cuộn xuống footer → Nhấn liên kết GitHub | `footer-learn-github` | Mở tab mới trỏ tới `github.com/testsmith-io/practice-software-testing` |
| TC-14 | Chi tiết SP | `test_product_detail_open_in_stock_displays_complete_info` | Mở SP còn hàng đầu tiên → Kiểm tra thông tin chi tiết | SP còn hàng bất kỳ | Tên khớp, giá > 0, có mô tả, nút Add to cart khả dụng |
| TC-15 | Chi tiết SP | `test_product_detail_add_to_cart_shows_success_toast_and_badge` | Mở SP còn hàng → Nhấn Add to cart | SL = `1` | Toast `"Product added to shopping cart"` xuất hiện, badge = `1` |
| TC-16 | Chi tiết SP | `test_product_detail_increase_quantity_updates_input_and_cart_badge` | Mở SP còn hàng → Nhấn nút `+` → Nhấn Add to cart | Tăng 1 lần (`1 → 2`) | Ô số lượng = `2`, badge giỏ hàng = `2` |
| TC-17 | Giỏ hàng | `test_cart_added_item_displays_accurate_line_price_and_total` | Thêm 1 SP vào giỏ → Mở giỏ hàng | SL = `1` | Tên khớp, `line-price == unit_price`, `cart-total == unit_price` |
| TC-18 | Giỏ hàng | `test_cart_update_quantity_recalculates_line_price_and_total` | Thêm 1 SP → Mở giỏ → Đổi số lượng sang `2` + Enter | SL = `2` | `line-price` và `cart-total` bằng `unit_price × 2` |
| TC-19 | Giỏ hàng | `test_cart_remove_item_empties_cart` | Thêm 1 SP → Mở giỏ → Nhấn nút xóa (`a.btn-danger`) | Dòng `0` | Sản phẩm biến mất khỏi bảng giỏ hàng (`count == 0`) |
| TC-20 | Xác thực | `test_auth_login_valid_credentials_displays_user_name_in_header` | Tạo user mới qua API → Đăng nhập trên UI | Tài khoản ngẫu nhiên | Chuyển `/account`, header hiển thị đúng họ tên user |
| TC-21 | Xác thực (DDT) | `test_auth_login_invalid_credentials_displays_error_message[nonexistent_email]` | Mở `/auth/login` → Nhập email không tồn tại | `data/test_data.json` | Hiển thị lỗi `"Invalid email or password"`, giữ nguyên `/auth/login` |
| TC-22 | Xác thực (DDT) | `test_auth_login_invalid_credentials_displays_error_message[invalid_password_for_unknown_user]` | Mở `/auth/login` → Nhập tài khoản không hợp lệ | `data/test_data.json` | Hiển thị lỗi `"Invalid email or password"`, giữ nguyên `/auth/login` |
| TC-23 | Xác thực | `test_auth_sign_out_restores_sign_in_link` | Mở trang chủ bằng `auth_page` (`storage_state`) → Bấm Sign out | Session `storage_state` | Nút `Sign in` hiển thị trở lại trên thanh điều hướng |
| TC-24 | Liên hệ (Upload) | `test_contact_form_submit_with_empty_file_shows_success_message` | Mở `/contact` → Điền form → Upload tệp 0 byte → Gửi | `data/empty_attachment.txt` (0 byte) | Hiện thông báo xanh `"Thanks for your message"` |
| TC-25 | Tài khoản | `test_account_profile_storage_state_displays_registered_user_details` | Mở `/account/profile` bằng `storage_state` → Kiểm tra các trường | Tài khoản `registered_user` | First name, Last name, Email, City khớp dữ liệu đăng ký |
| TC-26 | Giao diện Header | `test_navigation_header_labels_display_correct_text` | Mở trang chủ → Kiểm tra văn bản nút Contact và Search | `nav-contact`, `search-submit` | Hiển thị chính xác `"Contact"` và `"Search"` |
| TC-27 | Route / Mocking | `test_route_block_images_renders_catalog_without_image_resources` | Dùng `page.route()` chặn mọi `resource_type == "image"` → Mở trang chủ | Route abort images | Số request ảnh bị chặn > 0, tên và giá SP vẫn hiển thị |
| TC-28 | Route / Mocking | `test_route_mock_empty_products_displays_no_results_state` | Mock `/products*` trả về HTTP 200 với `data: []` → Mở trang chủ | JSON rỗng | Hiện `"There are no products found"`, 0 thẻ SP |
| TC-29 | Route / Mocking | `test_route_mock_products_server_error_handles_500_gracefully` | Mock `/products*` trả về HTTP 500 → Mở trang chủ | Status `500` | Trang không crash, navbar & ô search hiển thị, 0 SP |
| TC-30 | API Testing | `test_api_status_get_returns_valid_json_schema` | Gửi `GET /status` qua `APIRequestContext` | `API_URL/status` | HTTP 200, `version`, `environment`, `app_name` là chuỗi không rỗng |
| TC-31 | API Testing | `test_api_products_get_returns_valid_paginated_schema` | Gửi `GET /products?page=1` | `page=1` | HTTP 200, `current_page: int`, `data: list`, item có `id`, `name`, `price` |
| TC-32 | API Testing | `test_api_product_invalid_id_returns_404_not_found` | Gửi `GET /products/nonexistent-product-id-99999` | ID không tồn tại | HTTP 404 cùng JSON chứa trường `message` |
| TC-33 | API Testing | `test_api_auth_register_and_login_returns_bearer_token` | `POST /users/register` → `POST /users/login` | User & password mạnh ngẫu nhiên | HTTP 201 & 200, nhận `access_token` và `token_type: bearer` |
| TC-34 | API Testing | `test_api_users_me_with_token_returns_profile_without_password` | Gửi `GET /users/me` kèm header `Authorization: Bearer <token>` | JWT token | HTTP 200, email/name khớp, **không lộ trường `password`** |
| TC-35 | API Testing | `test_api_users_me_without_token_returns_401_unauthorized` | Gửi `GET /users/me` không có header Authorization | Không token | HTTP 401 Unauthorized |
| TC-36 | API Testing | `test_api_messages_post_creates_contact_message` | Gửi `POST /messages` với payload hợp lệ | `data/test_data.json` | HTTP 200/201, phản hồi khớp `subject` và `message` |
| TC-37 | BDD (Scenario Outline) | `test_search_product_inspect_detail_add_to_cart_and_verify_cart[Bolt Cutters-1]` | Tìm `Bolt Cutters` → Xem chi tiết → Thêm SL 1 → Kiểm tra giỏ | `Bolt Cutters`, SL `1` | Giỏ hàng hiển thị đúng tên, SL `1`, `line-price` & `cart-total` |
| TC-38 | BDD (Scenario Outline) | `test_search_product_inspect_detail_add_to_cart_and_verify_cart[Claw Hammer-2]` | Tìm `Claw Hammer` → Xem chi tiết → Tăng SL 2 → Thêm → Kiểm tra giỏ | `Claw Hammer`, SL `2` | Giỏ hàng hiển thị đúng tên, SL `2`, `line-price` & `cart-total` |
| TC-39 | API Testing | `test_api_categories_get_returns_valid_list` | Gửi `GET /categories` qua `APIRequestContext` | `API_URL/categories` | HTTP 200, danh sách khác rỗng, phần tử có `id`, `name`, `slug` |
| TC-40 | API Testing | `test_api_brands_get_returns_valid_list` | Gửi `GET /brands` qua `APIRequestContext` | `API_URL/brands` | HTTP 200, danh sách khác rỗng, phần tử có `id`, `name`, `slug` |

---

## 7. Kết quả CI, Báo cáo HTML & Playwright Trace Viewer

### Kết quả GitHub Actions CI (Ma trận 3 trình duyệt PROD xanh + Job BUGGY Regression)
![GitHub Actions CI Results](docs/screenshots/ci_github_actions.png)

### Giao diện Playwright Trace Viewer (phân tích lỗi `BUG-02` trên BUGGY)
![Playwright Trace Viewer](docs/screenshots/trace_viewer.png)

### Báo cáo HTML trên PROD (100% Xanh)
![PROD HTML Report](docs/screenshots/prod_html_report.png)

### Báo cáo HTML Regression trên BUGGY (11 lỗi thật riêng biệt)
![BUGGY HTML Report](docs/screenshots/buggy_html_report.png)

### Minh họa lỗi thực tế phát hiện bởi bộ test (xem đầy đủ 11 lỗi tại [docs/BUG_REPORT.md](docs/BUG_REPORT.md))
![BUG-02 Cart line-price $00.00](docs/screenshots/bug02_cart_line_price_zero.png)

---

## 8. Phân công công việc thành viên (Nhóm 2 sinh viên)

| STT | Họ và tên | MSSV | GitHub | Phụ trách chính | Pull Requests |
| :---: | --- | :---: | :---: | --- | --- |
| 1 | **Phùng Tiến Trung** | `23IT289` | [@TT289](https://github.com/TT289) | Khởi tạo dự án, kiến trúc Page Object Model (`pages/`), fixtures `conftest.py` (`data-test`, `storage_state`, `sessionStorage`), bộ test UI / Data-Driven / Route & Mocking / BDD / API cốt lõi, cấu hình Docker (`toolshop/`) & GitHub Actions CI (`ci.yml`), chạy Regression BUGGY & viết `docs/BUG_REPORT.md`, review & approve PR #4 | PR #1, PR #2, PR #3, PR #5 |
| 2 | **Đặng Công Bằng** | `23IT019` | [@Bang0409](https://github.com/Bang0409) | Mở rộng kiểm thử REST API (`GET /categories`, `GET /brands`) bằng Playwright `APIRequestContext`, kiểm thử chéo trên CI 3 trình duyệt, rà soát bảng test case & `docs/BUG_REPORT.md`, review & approve PR #5 | PR #4 (tạo & merge), Review PR #5 |

---

## 9. Ghi nhận phần có AI hỗ trợ (Minh bạch theo Mục 6)

Dự án có sử dụng trợ lý AI hỗ trợ trong các hạng mục sau (mọi dòng mã đều đã được kiểm tra, chạy thực tế trên PROD/BUGGY và thành viên nắm rõ để giải thích khi vấn đáp):

- Gợi ý cấu trúc chuẩn Page Object Model, fixture tái sử dụng `storage_state` kết hợp khôi phục `sessionStorage` cho môi trường BUGGY.
- Hỗ trợ viết kịch bản kiểm thử UI, Data-Driven, API (`APIRequestContext`), Route/Mocking (`page.route()`), và BDD (`pytest-bdd`).
- Hỗ trợ cấu hình workflow GitHub Actions tích hợp Docker Compose Toolshop (`toolshop/docker-compose.yml`) và trình bày tài liệu `README.md`, `docs/BUG_REPORT.md`.
