"""Pharmacity Order Cleanup: các hàm nghiệp vụ (không gọi input()/print()).

Mỗi đơn là [mã đơn, trạng thái "MOI" hoặc "HUY", số tiền]; danh sách xếp theo thời gian nhận.
Các hàm dọn dẹp làm TẠI CHỖ, trong MỘT lượt, hai chỉ số (đọc và ghi), không pop/remove/insert.
"""
import re

MSG_BAD_CODE = "Lỗi: Mã đơn phải gồm PC và 4 chữ số"
MSG_BAD_AMOUNT = "Lỗi: Số tiền phải là số nguyên dương"


def make_orders():
    # Bản sao 9 đơn mẫu: 2 đơn hủy (PC1002, PC1006), PC1003 gửi trùng 2 lần, PC1005 gửi trùng 3 lần liền nhau
    return [
        ["PC1001", "MOI", 120000],
        ["PC1002", "HUY", 85000],
        ["PC1003", "MOI", 45000],
        ["PC1003", "MOI", 45000],
        ["PC1004", "MOI", 230000],
        ["PC1005", "MOI", 60000],
        ["PC1005", "MOI", 60000],
        ["PC1005", "MOI", 60000],
        ["PC1006", "HUY", 99000],
    ]


def normalize_code(text):
    # Chuẩn hóa mã đơn (bỏ khoảng trắng, viết hoa); không đúng dạng PC + 4 chữ số thì trả về None
    code = text.strip().upper()
    return code if re.fullmatch(r"PC[0-9]{4}", code) else None


def parse_amount(text):
    # Chuỗi -> số nguyên dương; không hợp lệ thì trả về None
    text = text.strip()
    if not re.fullmatch(r"[0-9]+", text) or int(text) <= 0:
        return None
    return int(text)


def format_money(amount):
    # 120000 -> "120.000"
    return f"{amount:,}".replace(",", ".")


def receive_order(orders, code, amount):
    # Nhận đơn mới ở cuối danh sách (trạng thái MOI). Cho phép trùng mã vì ứng dụng có thể gửi trùng, sẽ gộp sau
    orders.append([code, "MOI", amount])


def cancel_order(orders, code):
    # Hủy đơn: mọi đơn mã đó đang "MOI" chuyển sang "HUY". Trả về số đơn đã hủy
    # (0 nghĩa là không có đơn mã đó đang MOI; dùng has_code để biết là không có hay đã hủy hết)
    changed = 0
    for order in orders:
        if order[0] == code and order[1] == "MOI":
            order[1] = "HUY"
            changed += 1
    return changed


def has_code(orders, code):
    # Có đơn nào mang mã này không (bất kể trạng thái)
    for order in orders:
        if order[0] == code:
            return True
    return False


def compact(orders):
    # Dồn các đơn không hủy lên đầu danh sách TẠI CHỖ, giữ thứ tự giữa chúng, trong MỘT lượt.
    # Hai chỉ số: read đọc từng đơn, write là ô sẽ ghi đơn giữ lại tiếp theo (luôn write <= read).
    # Trả về (số đơn giữ lại, số lần gán). Chỉ gán khi read khác write (tránh gán thừa vào chính nó).
    # Hàm KHÔNG cắt đuôi: các ô từ chỉ số "số đơn giữ lại" trở đi là rác, người gọi tự xóa.
    write = 0
    assignments = 0
    for read in range(len(orders)):
        if orders[read][1] != "HUY":      # đơn còn hiệu lực thì giữ lại
            if read != write:
                orders[write] = orders[read]
                assignments += 1
            write += 1
    return write, assignments


def drop_cancelled(orders):
    # Bỏ đơn hủy: dồn bằng compact rồi cắt đuôi MỘT lần. Trả về số đơn đã bỏ
    keep, _ = compact(orders)
    removed = len(orders) - keep
    # del orders[keep:] chạy đúng một lần ở cuối và chỉ xóa phần đuôi (không có phần tử nào phía sau phải dịch)
    del orders[keep:]
    return removed


def merge_duplicates(orders):
    # Gộp đơn trùng mã LIỀN NHAU, giữ đơn đầu mỗi nhóm; A, B, A không gộp gì. Một lượt, tại chỗ.
    # write là ô của đơn giữ lại cuối cùng; một đơn là trùng nếu cùng mã với đơn giữ lại cuối cùng.
    # Trả về số đơn đã gộp (bỏ)
    if not orders:
        return 0
    write = 0
    for read in range(1, len(orders)):
        if orders[read][0] != orders[write][0]:
            write += 1
            if read != write:
                orders[write] = orders[read]
    removed = len(orders) - (write + 1)
    del orders[write + 1:]
    return removed


def reverse_in_place(orders):
    # Đảo thứ tự tại chỗ bằng hai chỉ số đi vào giữa: left từ đầu, right từ cuối, hoán đổi rồi tiến lại gần nhau.
    # Danh sách rỗng hoặc một đơn thì không làm gì. Thời gian O(n), bộ nhớ phụ O(1)
    left, right = 0, len(orders) - 1
    while left < right:
        orders[left], orders[right] = orders[right], orders[left]
        left += 1
        right -= 1
