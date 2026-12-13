"""Nghiệp vụ soạn tin nhắn có hoàn tác, làm lại trên ứng dụng Zalo.

Tin nhắn nháp là list các từ. Mỗi thao tác ("gõ", từ) hoặc ("xóa", từ) được đẩy vào ngăn xếp hoàn tác;
hoàn tác chuyển thao tác sang ngăn xếp làm lại. Ngăn xếp cài bằng list (ArrayStack), thêm, lấy ở cuối list.
"""


class ArrayStack:
    """Ngăn xếp cài bằng list _items: đỉnh là phần tử cuối list."""

    def __init__(self):
        self._items = []

    def _ensure_not_empty(self):
        if self.is_empty():
            raise IndexError("ngăn xếp rỗng")

    def push(self, value):
        """Đặt value lên đỉnh."""
        self._items.append(value)

    def pop(self):
        """Lấy và trả về phần tử ở đỉnh; rỗng báo IndexError("ngăn xếp rỗng")."""
        self._ensure_not_empty()
        return self._items.pop()

    def peek(self):
        """Trả về phần tử ở đỉnh, không lấy ra; rỗng báo IndexError("ngăn xếp rỗng")."""
        self._ensure_not_empty()
        return self._items[-1]

    def is_empty(self):
        """True nếu ngăn xếp không có phần tử."""
        return len(self._items) == 0

    def size(self):
        """Số phần tử."""
        return len(self._items)


class Draft:
    """Có sẵn. Tin nhắn nháp: words, ngăn xếp hoàn tác undo_stack, ngăn xếp làm lại redo_stack."""

    def __init__(self):
        self.words = []
        self.undo_stack = ArrayStack()
        self.redo_stack = ArrayStack()

    def text(self):
        """Có sẵn. Nội dung tin nhắn, "(trống)" nếu chưa có từ nào."""
        return " ".join(self.words) if self.words else "(trống)"


def _record_action(draft, action, word):
    """Lưu thao tác mới vào undo_stack và xóa sạch redo_stack vì nhánh lịch sử cũ không còn hiệu lực."""
    draft.undo_stack.push((action, word))
    while not draft.redo_stack.is_empty():
        draft.redo_stack.pop()


def _transfer_action(draft, source_stack, dest_stack, is_undo, empty_message):
    """Thực thi bước hoàn tác hoặc làm lại và chuyển cặp (thao tác, từ) giữa hai ngăn xếp."""
    if source_stack.is_empty():
        raise ValueError(empty_message)
    action, word = source_stack.pop()
    # Hoàn tác một lần xóa phải trả lại từ, còn làm lại một lần gõ cũng thêm từ vào cuối
    should_add = (action == "xóa") if is_undo else (action == "gõ")
    if should_add:
        draft.words.append(word)
    else:
        draft.words.pop()
    dest_stack.push((action, word))
    return (action, word)


def type_word(draft, text):
    """Gõ thêm một từ vào cuối: bỏ khoảng trắng hai đầu, 1 đến 20 ký tự, không chứa khoảng trắng; sai báo
    ValueError("Mỗi lần gõ một từ, 1 đến 20 ký tự"). Ghi ("gõ", từ) vào ngăn xếp hoàn tác, xóa sạch ngăn xếp làm lại. Trả về từ."""
    word = text.strip() if isinstance(text, str) else ""
    if not (1 <= len(word) <= 20) or any(ch.isspace() for ch in word):
        raise ValueError("Mỗi lần gõ một từ, 1 đến 20 ký tự")

    draft.words.append(word)
    _record_action(draft, "gõ", word)
    return word


def delete_word(draft):
    """Xóa từ cuối; tin nhắn trống báo ValueError("Tin nhắn đang trống"). Ghi ("xóa", từ), xóa sạch ngăn xếp làm lại. Trả về từ."""
    if not draft.words:
        raise ValueError("Tin nhắn đang trống")

    removed_word = draft.words.pop()
    _record_action(draft, "xóa", removed_word)
    return removed_word


def undo(draft):
    """Hoàn tác thao tác gần nhất (gõ thì bỏ từ cuối, xóa thì thêm lại từ), chuyển thao tác sang ngăn xếp làm lại.
    Không còn báo ValueError("Không có thao tác để hoàn tác"). Trả về thao tác."""
    return _transfer_action(
        draft,
        draft.undo_stack,
        draft.redo_stack,
        True,
        "Không có thao tác để hoàn tác",
    )


def redo(draft):
    """Làm lại thao tác vừa hoàn tác, chuyển nó về ngăn xếp hoàn tác. Không còn báo ValueError("Không có thao tác để làm lại").
    Trả về thao tác."""
    return _transfer_action(
        draft,
        draft.redo_stack,
        draft.undo_stack,
        False,
        "Không có thao tác để làm lại",
    )
