# Báo Cáo Lỗi Regression Trên Môi Trường BUGGY (`BUG_REPORT.md`)

## 1. Tổng quan kiểm thử hồi quy (Regression Summary)

Bộ kiểm thử tự động gồm **38 test cases** (UI, Data-Driven, API, Route/Mocking và BDD) được xây dựng và kiểm chứng đạt **100% PASS trên môi trường PROD**, sau đó chạy nguyên trạng (**không sửa bất kỳ test case hay assertion nào**) trên môi trường **BUGGY** chỉ bằng cách thay đổi cấu hình biến môi trường:

```bash
BASE_URL=https://with-bugs.practicesoftwaretesting.com
API_URL=https://api-with-bugs.practicesoftwaretesting.com
ROUTE_PREFIX=/#
API_ADDRESS_STYLE=flat
```

| Môi trường | Tổng số test | Passed | Failed | Tỷ lệ Pass | Báo cáo minh họa |
| --- | :---: | :---: | :---: | :---: | --- |
| **PROD** (`practicesoftwaretesting.com`) | 38 | 38 | 0 | **100%** | ![PROD HTML Report](screenshots/prod_html_report.png) |
| **BUGGY** (`with-bugs.practicesoftwaretesting.com`) | 38 | 23 | 15 | 60.5% | ![BUGGY HTML Report](screenshots/buggy_html_report.png) |

### Phân loại 15 test fail trên BUGGY (theo quy tắc Mục 3.13)

- **11 lỗi thật riêng biệt (Real Defects — đã gộp các test fail do cùng một nguyên nhân gốc):** 14 test fail.
  - `BUG-02` làm fail 3 test cùng nguyên nhân gốc (Cart line-price `$00.00`) → chỉ tính **1 lỗi**.
  - `BUG-04` làm fail 2 test cùng nguyên nhân gốc (Nút `+` tăng số lượng không hoạt động) → chỉ tính **1 lỗi**.
- **1 khác biệt môi trường / phiên bản giao diện (Environment / Version Difference — KHÔNG tính là lỗi):** 1 test fail (`test_route_mock_empty_products_displays_no_results_state`), được tách riêng minh bạch tại [Mục 3](#3-phân-loại-khác-biệt-môi-trường-không-tính-là-lỗi).

---

## 2. Danh sách lỗi thật phát hiện trên BUGGY (11 lỗi)

### BUG-01: API `GET /users/me` để lộ trường `password` (hash mật khẩu) trong JSON phản hồi

- **Mã lỗi:** `BUG-01`
- **Chức năng:** API Xác thực & Hồ sơ người dùng (`GET /users/me`)
- **Mức độ nghiêm trọng:** Critical (Bảo mật)
- **Các bước tái hiện:**
  1. Gọi `POST /users/register` tạo tài khoản mới qua `API_URL`.
  2. Gọi `POST /users/login` lấy JWT `access_token`.
  3. Gọi `GET /users/me` với header `Authorization: Bearer <access_token>`.
- **Kết quả mong đợi:** Phản hồi HTTP 200 trả về thông tin hồ sơ người dùng (`id`, `first_name`, `last_name`, `email`, địa chỉ...) và **không bao gồm** trường `password`.
- **Kết quả thực tế:** Phản hồi JSON trả về trực tiếp trường `"password"` chứa chuỗi băm mật khẩu của người dùng: `{'id': 7, 'first_name': 'Khoa', 'last_name': 'Le', ..., 'password': '<hash>'}`.
- **Test phát hiện:** `tests/api/test_api.py::test_api_users_me_with_token_returns_profile_without_password`
- **Bằng chứng:** Log lỗi assertion trong báo cáo HTML (`reports/buggy-report.html` / ![BUGGY Report](screenshots/buggy_html_report.png)).

---

### BUG-02: Thành tiền từng dòng trong giỏ hàng (`line-price`) luôn hiển thị `$00.00`

- **Mã lỗi:** `BUG-02`
- **Chức năng:** Giỏ hàng (Cart — hiển thị thành tiền dòng sản phẩm)
- **Mức độ nghiêm trọng:** High
- **Các bước tái hiện:**
  1. Truy cập trang chủ BUGGY, mở một sản phẩm còn hàng (ví dụ: `Combination Pliers` giá `$14.15` hoặc `Bolt Cutters` giá `$48.41`).
  2. Nhấn **Add to cart** và mở trang giỏ hàng (`/#/checkout`).
  3. Quan sát cột thành tiền của dòng sản phẩm (`data-test="line-price"`), sau đó thử tăng số lượng lên `2`.
- **Kết quả mong đợi:** Thành tiền dòng (`line-price`) phải bằng `đơn giá × số lượng` (ví dụ `$14.15` cho SL 1, `$28.30` cho SL 2).
- **Kết quả thực tế:** Cột `data-test="line-price"` luôn hiển thị cứng `$00.00` cả khi mới thêm lẫn sau khi cập nhật số lượng.
- **Test phát hiện (cùng 1 nguyên nhân gốc, chỉ tính 1 lỗi):**
  - `tests/ui/test_cart.py::test_cart_added_item_displays_accurate_line_price_and_total`
  - `tests/ui/test_cart.py::test_cart_update_quantity_recalculates_line_price_and_total`
  - `tests/bdd/step_defs/test_shopping_flow_steps.py::test_search_product_inspect_detail_add_to_cart_and_verify_cart[Bolt Cutters-1]`
- **Bằng chứng:**
  - Trace: `test-results/buggy/tests-ui-test-cart-py-test-cart-added-item-displays-accurate-line-price-and-total-chromium/trace.zip`
  - Screenshot:

  ![BUG-02 Cart line-price $00.00](screenshots/bug02_cart_line_price_zero.png)

---

### BUG-03: Nút xóa sản phẩm trong giỏ hàng không xóa được sản phẩm

- **Mã lỗi:** `BUG-03`
- **Chức năng:** Giỏ hàng (Cart — xóa sản phẩm)
- **Mức độ nghiêm trọng:** High
- **Các bước tái hiện:**
  1. Mở một sản phẩm còn hàng và nhấn **Add to cart**.
  2. Mở trang giỏ hàng (`/#/checkout`), xác nhận có 1 sản phẩm trong bảng.
  3. Nhấn nút xóa màu đỏ (`a.btn-danger`) ở cuối dòng sản phẩm.
- **Kết quả mong đợi:** Dòng sản phẩm bị xóa khỏi giỏ hàng (số lượng dòng sản phẩm trở về `0`).
- **Kết quả thực tế:** Sản phẩm vẫn giữ nguyên trong bảng giỏ hàng (số lượng dòng vẫn là `1`).
- **Test phát hiện:** `tests/ui/test_cart.py::test_cart_remove_item_empties_cart`
- **Bằng chứng:**
  - Trace: `test-results/buggy/tests-ui-test-cart-py-test-cart-remove-item-empties-cart-chromium/trace.zip`
  - Screenshot:

  ![BUG-03 Cart remove item failed](screenshots/bug03_cart_remove_item_failed.png)

---

### BUG-04: Nút tăng số lượng (`+`) trên trang chi tiết sản phẩm không hoạt động

- **Mã lỗi:** `BUG-04`
- **Chức năng:** Chi tiết sản phẩm (Product Detail — điều chỉnh số lượng)
- **Mức độ nghiêm trọng:** High
- **Các bước tái hiện:**
  1. Mở trang chi tiết của bất kỳ sản phẩm còn hàng nào (mặc định ô số lượng là `1`).
  2. Nhấn nút tăng số lượng `+` (`data-test="increase-quantity"`).
- **Kết quả mong đợi:** Giá trị trong ô số lượng (`data-test="quantity"`) tăng từ `1` lên `2`.
- **Kết quả thực tế:** Giá trị trong ô số lượng không thay đổi, bị kẹt ở `1`.
- **Test phát hiện (cùng 1 nguyên nhân gốc, chỉ tính 1 lỗi):**
  - `tests/ui/test_product_detail.py::test_product_detail_increase_quantity_updates_input_and_cart_badge`
  - `tests/bdd/step_defs/test_shopping_flow_steps.py::test_search_product_inspect_detail_add_to_cart_and_verify_cart[Claw Hammer-2]`
- **Bằng chứng:**
  - Trace: `test-results/buggy/tests-ui-test-product-detail-py-test-product-detail-increase-quantity-updates-input-and-cart-badge-chromium/trace.zip`
  - Screenshot:

  ![BUG-04 Increase quantity stuck at 1](screenshots/bug04_increase_quantity_stuck.png)

---

### BUG-05: Thêm sản phẩm vào giỏ hàng hiển thị thông báo lỗi `"Oeps, something went wrong."`

- **Mã lỗi:** `BUG-05`
- **Chức năng:** Chi tiết sản phẩm (Add to Cart — Toast phản hồi)
- **Mức độ nghiêm trọng:** Medium
- **Các bước tái hiện:**
  1. Mở trang chi tiết của một sản phẩm còn hàng.
  2. Nhấn nút **Add to cart** (`data-test="add-to-cart"`).
- **Kết quả mong đợi:** Hệ thống hiển thị thông báo thành công chứa `"Product added to shopping cart."`.
- **Kết quả thực tế:** Hệ thống hiển thị toast lỗi màu đỏ (`class="toast bg-danger"`) với nội dung sai chính tả `"Oeps, something went wrong."` mặc dù giỏ hàng vẫn tăng lên `1`.
- **Test phát hiện:** `tests/ui/test_product_detail.py::test_product_detail_add_to_cart_shows_success_toast_and_badge`
- **Bằng chứng:**
  - Trace: `test-results/buggy/tests-ui-test-product-detail-py-test-product-detail-add-to-cart-shows-success-toast-and-badge-chromium/trace.zip`
  - Screenshot:

  ![BUG-05 Add to cart error toast](screenshots/bug05_add_to_cart_error_toast.png)

---

### BUG-06: Thanh trượt lọc giá (Price Range Slider) không lọc sản phẩm theo mức giá tối đa

- **Mã lỗi:** `BUG-06`
- **Chức năng:** Bộ lọc sản phẩm (Price Range Slider trên trang chủ)
- **Mức độ nghiêm trọng:** High
- **Các bước tái hiện:**
  1. Mở trang chủ BUGGY.
  2. Kéo nút giới hạn giá tối đa trên thanh trượt `ngx-slider` từ `100` xuống `20`.
  3. Quan sát danh sách giá sản phẩm trả về.
- **Kết quả mong đợi:** Tất cả sản phẩm hiển thị phải có giá `<= $20.00`.
- **Kết quả thực tế:** Frontend gửi query API thiếu cận trên (`GET /products?between=price,1&page=0` thay vì `between=price,1,20`), khiến các sản phẩm có giá vượt mức tối đa (ví dụ `Bolt Cutters` giá `$48.41`) vẫn hiển thị.
- **Test phát hiện:** `tests/ui/test_products.py::test_filter_price_slider_limits_product_prices`
- **Bằng chứng:**
  - Trace: `test-results/buggy/tests-ui-test-products-py-test-filter-price-slider-limits-product-prices-chromium/trace.zip`
  - Screenshot:

  ![BUG-06 Price slider not filtering](screenshots/bug06_price_slider_not_filtering.png)

---

### BUG-07: Thanh phân trang (Pagination) không hiển thị trên trang chủ danh sách sản phẩm

- **Mã lỗi:** `BUG-07`
- **Chức năng:** Danh sách sản phẩm & Phân trang (Catalog Pagination)
- **Mức độ nghiêm trọng:** High
- **Các bước tái hiện:**
  1. Mở trang chủ BUGGY (hệ thống có 26 sản phẩm, mỗi trang hiển thị 9 sản phẩm).
  2. Cuộn xuống cuối danh sách sản phẩm để chuyển sang trang 2.
- **Kết quả mong đợi:** Thanh phân trang (các nút số trang và nút Next `»`) hiển thị để người dùng chuyển sang trang tiếp theo.
- **Kết quả thực tế:** Component phân trang hoàn toàn không được render trong DOM, khiến người dùng không thể duyệt các sản phẩm từ trang 2 trở đi.
- **Test phát hiện:** `tests/ui/test_products.py::test_catalog_pagination_next_page_displays_different_products`
- **Bằng chứng:**
  - Trace: `test-results/buggy/tests-ui-test-products-py-test-catalog-pagination-next-page-displays-different-products-chromium/trace.zip`
  - Screenshot:

  ![BUG-07 Missing pagination](screenshots/bug07_missing_pagination.png)

---

### BUG-08: Menu người dùng trên thanh điều hướng hiển thị `"User Data not found"` sau khi đăng nhập

- **Mã lỗi:** `BUG-08`
- **Chức năng:** Xác thực & Thanh điều hướng (Header User Menu)
- **Mức độ nghiêm trọng:** Medium
- **Các bước tái hiện:**
  1. Đăng ký tài khoản mới qua API với `first_name="An"`, `last_name="Tran"`.
  2. Đăng nhập tại `/#/auth/login` bằng tài khoản vừa tạo.
  3. Quan sát tên hiển thị trên thanh điều hướng sau khi chuyển vào `/#/account`.
- **Kết quả mong đợi:** Menu tài khoản trên header hiển thị họ tên người dùng (`An Tran`).
- **Kết quả thực tế:** Menu tài khoản hiển thị thông báo lỗi `"User Data not found"`.
- **Test phát hiện:** `tests/ui/test_auth.py::test_auth_login_valid_credentials_displays_user_name_in_header`
- **Bằng chứng:**
  - Trace: `test-results/buggy/tests-ui-test-auth-py-test-auth-login-valid-credentials-displays-user-name-in-header-chromium/trace.zip`
  - Screenshot:

  ![BUG-08 Header displays User Data not found](screenshots/bug08_header_user_data_not_found.png)

---

### BUG-09: Trang Profile đảo ngược First Name / Last Name và hiển thị `"City not found"`

- **Mã lỗi:** `BUG-09`
- **Chức năng:** Tài khoản & Hồ sơ cá nhân (`/#/account/profile`)
- **Mức độ nghiêm trọng:** High
- **Các bước tái hiện:**
  1. Đăng ký tài khoản với `first_name="Linh"`, `last_name="Pham"`, `city="Hanoi"`.
  2. Đăng nhập và truy cập `/#/account/profile`.
- **Kết quả mong đợi:** Ô **First Name** chứa `"Linh"`, ô **Last Name** chứa `"Pham"`, và ô **City** chứa `"Hanoi"`.
- **Kết quả thực tế:**
  - Ô **First Name** (`data-test="first-name"`) bị gắn nhầm `formcontrolname="last_name"` nên hiển thị `"Pham"`.
  - Ô **Last Name** bị đảo ngược thành `"Linh"`.
  - Ô **City** hiển thị `"City not found"` thay vì `"Hanoi"`.
- **Test phát hiện:** `tests/ui/test_contact_account.py::test_account_profile_storage_state_displays_registered_user_details`
- **Bằng chứng:**
  - Trace: `test-results/buggy/tests-ui-test_contact_account-py-test_account_profile_storage_state_displays_registered_user_details[chromium]/trace.zip`
  - Screenshot:

  ![BUG-09 Profile swapped names and City not found](screenshots/bug09_profile_swapped_names_and_city.png)

---

### BUG-10: Form Liên hệ (Contact) báo lỗi `"Subject is required"` dù đã chọn Subject hợp lệ và đính kèm file 0 byte

- **Mã lỗi:** `BUG-10`
- **Chức năng:** Biểu mẫu Liên hệ (`/#/contact`)
- **Mức độ nghiêm trọng:** High
- **Các bước tái hiện:**
  1. Truy cập `/#/contact`.
  2. Điền đầy đủ First name, Last name, Email hợp lệ.
  3. Chọn Subject = `Customer service` (`customer-service`).
  4. Nhập Message dài trên 50 ký tự và tải lên tệp rỗng 0 byte (`data/empty_attachment.txt`).
  5. Nhấn nút **Send**.
- **Kết quả mong đợi:** Biểu mẫu gửi thành công và hiển thị thông báo xanh `"Thanks for your message! We will contact you shortly."`.
- **Kết quả thực tế:** Validation của trường Subject bị lỗi, hiển thị khung cảnh báo đỏ `"Subject is required"` ngay cả khi `Customer service` đang được chọn, khiến người dùng không thể gửi yêu cầu hỗ trợ.
- **Test phát hiện:** `tests/ui/test_contact_account.py::test_contact_form_submit_with_empty_file_shows_success_message`
- **Bằng chứng:**
  - Trace: `test-results/buggy/tests-ui-test-contact-account-py-test-contact-form-submit-with-empty-file-shows-success-message-chromium/trace.zip`
  - Screenshot:

  ![BUG-10 Contact Subject is required](screenshots/bug10_contact_subject_required.png)

---

### BUG-11: Lỗi chính tả trên thanh điều hướng và nút tìm kiếm (`"Contakt"`, `"Serch"`, `"Sorth"`)

- **Mã lỗi:** `BUG-11`
- **Chức năng:** Giao diện thanh điều hướng & bộ lọc trang chủ
- **Mức độ nghiêm trọng:** Low (UI/Copy)
- **Các bước tái hiện:**
  1. Mở trang chủ BUGGY (`/#/`).
  2. Kiểm tra văn bản trên thanh điều hướng và thanh tìm kiếm/bộ lọc.
- **Kết quả mong đợi:** Liên kết liên hệ hiển thị `"Contact"`, nút tìm kiếm hiển thị `"Search"`, tiêu đề sắp xếp hiển thị `"Sort"`.
- **Kết quả thực tế:** Liên kết hiển thị `"Contakt"`, nút tìm kiếm hiển thị `"Serch"`, tiêu đề bộ lọc hiển thị `"Sorth"` (và danh mục thả xuống có mục `"UNDEFINED"`).
- **Test phát hiện:** `tests/ui/test_contact_account.py::test_navigation_header_labels_display_correct_text`
- **Bằng chứng:**
  - Trace: `test-results/buggy/tests-ui-test-contact-account-py-test-navigation-header-labels-display-correct-text-chromium/trace.zip`
  - Screenshot:

  ![BUG-11 Header and Search typos](screenshots/bug11_header_typos.png)

---

## 3. Phân loại khác biệt môi trường (KHÔNG tính là lỗi)

Theo hướng dẫn đồ án (Mục 2 và Mục 3.13), các test fail chỉ do khác biệt cấu trúc hoặc phiên bản giữa PROD và BUGGY được ghi nhận rõ và **không tính vào số lượng lỗi thật**:

| Test case | Nguyên nhân fail trên BUGGY | Phân loại |
| --- | --- | --- |
| `tests/ui/test_route_mocking.py::test_route_mock_empty_products_displays_no_results_state` | Khi mock `GET /products` trả về `{"data": []}` ngay lúc tải trang chủ, template Angular phiên bản cũ của BUGGY hiển thị vùng danh sách trống (0 sản phẩm) và không render phần tử `data-test="no-results"` như PROD. | **Khác biệt phiên bản giao diện (Không tính là lỗi)** |

### Các khác biệt môi trường đã được xử lý tự động bằng cấu hình/fixture (không sửa test)

| Khác biệt PROD vs BUGGY | Cách xử lý trong `conftest.py` & Page Object |
| --- | --- |
| Đường dẫn BUGGY có tiền tố `/#/` | Sử dụng biến môi trường `ROUTE_PREFIX=/#` trong `BasePage.build_url()` |
| API đăng ký BUGGY dùng địa chỉ phẳng (`address`, `postcode`) thay vì nested (`address: {street, postal_code}`) | Tự động chọn payload trong `conftest.py::build_register_payload()` theo `API_ADDRESS_STYLE` hoặc `ROUTE_PREFIX` |
| BUGGY lưu `auth-token` ở `sessionStorage` thay vì `localStorage` | Fixture `auth_storage_state` đọc thêm `sessionStorage.getItem('auth-token')` và `auth_context` khôi phục một lần qua `add_init_script` |
| BUGGY dùng HTTP `GET` cho `/products` trong khi PROD dùng HTTP `QUERY` | `HomePage._is_products_api_response()` kiểm tra đường dẫn `/products` không phân biệt phương thức HTTP |
