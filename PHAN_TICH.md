# Phân tích và thiết kế: soạn tin Zalo

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| Menu chính | Lựa chọn `"1"`–`"6"` (`str`, tự `strip()`) | Điều hướng tới chức năng tương ứng; `"6"` -> `Đã lưu bản nháp. Tạm biệt!` rồi thoát | Nhập sai (`"x"`, rỗng) -> `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.` (không dừng) |
| `1. Xem tin nhắn` | Không cần nhập thêm | `Tin nhắn: <nội dung>` (khởi đầu: `Tin nhắn: Chào anh Hùng`) | **Bẫy 3 (rỗng):** in `Tin nhắn: (trống)` |
| `2. Gõ một từ` | Một từ (`str`, sau `strip()` dài `1..20` và không chứa khoảng trắng) | Thêm vào cuối tin nhắn, đẩy `("gõ", từ)` vào `undo_stack`, xóa `redo_stack`, in `Tin nhắn: <nội dung>` | **Bẫy 2:** thao tác mới làm mất lịch sử chờ làm lại; **Bẫy 5:** trống/`"   "`/`"hai từ"`/`> 20` ký tự -> `Lỗi: Mỗi lần gõ một từ, 1 đến 20 ký tự` |
| `3. Xóa từ cuối` | Không cần nhập thêm | Bỏ từ cuối, đẩy `("xóa", từ)` vào `undo_stack`, xóa `redo_stack`, in `Đã xóa "<từ>". Tin nhắn: <nội dung>` | **Bẫy 5:** tin nhắn rỗng -> `Lỗi: Tin nhắn đang trống` |
| `4. Hoàn tác` | Không cần nhập thêm | Đảo thao tác đỉnh `undo_stack` (gõ -> bỏ cuối; xóa -> trả lại cuối), chuyển sang `redo_stack`, in `Đã hoàn tác (<thao tác> "<từ>"). Tin nhắn: <nội dung>` | **Bẫy 1:** hoàn tác `"xóa"` khôi phục lại từ cuối; **Bẫy 3:** hết thao tác -> `Lỗi: Không có thao tác để hoàn tác` |
| `5. Làm lại` | Không cần nhập thêm | Thực hiện lại thao tác đỉnh `redo_stack`, chuyển về `undo_stack`, in `Đã làm lại (<thao tác> "<từ>"). Tin nhắn: <nội dung>` | **Bẫy 2:** sau khi gõ/xóa mới hoặc chưa từng hoàn tác -> `Lỗi: Không có thao tác để làm lại` |
| `ArrayStack` | `push(v)`, `pop()`, `peek()`, `is_empty()`, `size()` | `peek()` trả đỉnh không làm đổi `size()` (**Bẫy 4**) | `pop()` / `peek()` khi rỗng -> `IndexError("ngăn xếp rỗng")` |

## 2. Luồng chương trình

```text
KHỞI TẠO draft = Draft()
CHO MỖI TỪ TRONG ("Chào", "anh", "Hùng"):
    type_word(draft, từ)     # Ban đầu có sẵn 3 thao tác ("gõ", ...) trong undo_stack

LẶP VÔ HẠN:
    HIỂN THỊ show_menu()
    ĐỌC choice = input().strip()   # EOFError -> THOÁT

    - "1": IN f"Tin nhắn: {draft.text()}"
    - "2": ĐỌC text -> THỬ type_word(draft, text) -> IN Tin nhắn / Lỗi
    - "3": THỬ removed = delete_word(draft) -> IN Đã xóa / Lỗi
    - "4": THỬ action, word = undo(draft) -> IN Đã hoàn tác / Lỗi
    - "5": THỬ action, word = redo(draft) -> IN Đã làm lại / Lỗi
    - "6": IN "Đã lưu bản nháp. Tạm biệt!" rồi THOÁT
    - Khác: IN "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6."
```

**Cơ chế dùng 2 ngăn xếp (`undo_stack`, `redo_stack`):**
- Khi gõ từ mới (`type_word`) hoặc xóa từ (`delete_word`): đẩy cặp `("gõ", từ)` / `("xóa", từ)` lên đỉnh `undo_stack` và **làm rỗng `redo_stack`** (`while not redo_stack.is_empty(): redo_stack.pop()`), vì người dùng vừa rẽ sang nhánh soạn mới.
- Khi `undo`: pop `(action, word)` từ `undo_stack`; nếu `action == "gõ"` thì `words.pop()`, nếu `action == "xóa"` thì `words.append(word)`, rồi push `(action, word)` vào `redo_stack`.
- Khi `redo`: pop `(action, word)` từ `redo_stack`; nếu `action == "gõ"` thì `words.append(word)`, nếu `action == "xóa"` thì `words.pop()`, rồi push `(action, word)` lại `undo_stack`.

## 3. Hai ngăn xếp sau từng thao tác

Theo dõi trạng thái tin nhắn và hai ngăn xếp từ trạng thái khởi đầu của màn hình mẫu đến lúc minh họa hoàn tác xóa + gõ đè nhánh làm lại (bộ kiểm thử mẫu):

| Thao tác | Tin nhắn | Ngăn xếp hoàn tác (đáy -> đỉnh) | Ngăn xếp làm lại (đáy -> đỉnh) |
|---|---|---|---|
| Khởi tạo (`Chào`, `anh`, `Hùng`) | `Chào anh Hùng` | `[('gõ','Chào'), ('gõ','anh'), ('gõ','Hùng')]` | `[]` |
| `3` (Xóa `"Hùng"`) | `Chào anh` | `[('gõ','Chào'), ('gõ','anh'), ('gõ','Hùng'), ('xóa','Hùng')]` | `[]` |
| `2` (Gõ `"Lan"`) | `Chào anh Lan` | `[('gõ','Chào'), ('gõ','anh'), ('gõ','Hùng'), ('xóa','Hùng'), ('gõ','Lan')]` | `[]` |
| `4` (Hoàn tác `gõ "Lan"`) | `Chào anh` | `[('gõ','Chào'), ('gõ','anh'), ('gõ','Hùng'), ('xóa','Hùng')]` | `[('gõ','Lan')]` |
| `4` (Hoàn tác `xóa "Hùng"`) | `Chào anh Hùng` | `[('gõ','Chào'), ('gõ','anh'), ('gõ','Hùng')]` | `[('gõ','Lan'), ('xóa','Hùng')]` |
| `5` (Làm lại `xóa "Hùng"`) | `Chào anh` | `[('gõ','Chào'), ('gõ','anh'), ('gõ','Hùng'), ('xóa','Hùng')]` | `[('gõ','Lan')]` |
| `2` (Gõ `"ơi"`) | `Chào anh ơi` | `[('gõ','Chào'), ('gõ','anh'), ('gõ','Hùng'), ('xóa','Hùng'), ('gõ','ơi')]` | `[]` (bị xóa sạch!) |

## 4. Đỉnh ở cuối hay ở đầu list

Trong Python, `list` được cài bằng mảng động liên tiếp nên chi phí đặt đỉnh ngăn xếp ở **cuối list** khác hẳn **đầu list**:

| Vị trí đỉnh trong `list` | Thao tác `push` | Thao tác `pop` | Lý do |
|---|---|---|---|
| **Cuối list (`-1`)** — cách dùng trong `ArrayStack` | `append(value)` -> $O(1)$ khấu hao | `pop()` -> $O(1)$ | Thêm hoặc bớt phần tử ngay sau cùng, **không phải dịch chuyển** bất kỳ phần tử nào đứng trước. |
| **Đầu list (`0`)** | `insert(0, value)` -> $O(n)$ | `pop(0)` -> $O(n)$ | Mỗi lần thêm hoặc lấy ở chỉ số `0` đều buộc toàn bộ $n$ phần tử (hoặc $n - 1$ phần tử còn lại) phải dịch sang phải/trái 1 ô. |

Do đó, đỉnh ngăn xếp phải đặt ở **cuối list** để cả `push`, `pop` và `peek` đều chạy trong thời gian hằng số $O(1)$.
