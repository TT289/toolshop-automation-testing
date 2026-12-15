## Mô tả thay đổi
- Nêu rõ các file đã thêm/sửa và mục đích thay đổi.

## Kết quả kiểm thử & CI
- Local (`pytest -n 4` trên PROD):
- GitHub Actions CI run: *(dán link lượt chạy trong tab Checks)*

## Checklist trước khi merge
- [ ] Không hard-code URL trong `tests/`, `pages/`, `conftest.py`
- [ ] Không dùng `time.sleep()` hay `wait_for_timeout()`
- [ ] Không viết `assert` / `expect()` trong `pages/`
- [ ] Không commit `.env`, `.venv/`, `__pycache__/`, `test-results/`, `report*.html`
- [ ] Đủ docstring 3 ý (Mục tiêu, Tiền điều kiện, Kết quả mong đợi) và đúng quy tắc đặt tên test
