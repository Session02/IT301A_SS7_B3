from don_thuoc import (
    MSG_BAD_AMOUNT, MSG_BAD_CODE,
    cancel_order, drop_cancelled, format_money, has_code, make_orders, merge_duplicates,
    normalize_code, parse_amount, receive_order, reverse_in_place,
)

MAIN_MENU = """===== PHARMACITY - ĐƠN ONLINE TRONG NGÀY =====
1. Xem danh sách đơn
2. Nhận đơn
3. Hủy đơn
4. Dọn danh sách
5. Thoát"""
BAD_SUB = "Lựa chọn không hợp lệ."
BAD_MAIN = "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."


def show_orders(orders):
    if not orders:
        print("Chưa có đơn nào.")
        return
    for index, (code, status, amount) in enumerate(orders, start=1):
        print(f"{index}. {code} | {status} | {format_money(amount)}đ")


def add_order(orders):
    code = normalize_code(input("Mã đơn: "))
    if code is None:
        print(MSG_BAD_CODE)
        return
    amount = parse_amount(input("Số tiền (đồng): "))
    if amount is None:
        print(MSG_BAD_AMOUNT)
        return
    receive_order(orders, code, amount)
    print(f"Đã nhận đơn {code}: {format_money(amount)}đ.")


def cancel(orders):
    code = normalize_code(input("Mã đơn: "))
    if code is None:
        print(MSG_BAD_CODE)
        return
    if not has_code(orders, code):
        print(f"Lỗi: Không có đơn {code}")
        return
    changed = cancel_order(orders, code)
    print(f"Đã hủy {changed} đơn." if changed else f"Lỗi: Đơn {code} đã hủy")


def cleanup(orders):
    print("1. Bỏ đơn hủy  2. Gộp đơn trùng liền nhau  3. Đảo thứ tự")
    choice = input("Chọn thao tác: ").strip()
    if choice == "1":
        removed = drop_cancelled(orders)
        print(f"Đã bỏ {removed} đơn hủy. Còn {len(orders)} đơn.")
    elif choice == "2":
        removed = merge_duplicates(orders)
        print(f"Đã gộp {removed} đơn trùng. Còn {len(orders)} đơn.")
    elif choice == "3":
        reverse_in_place(orders)
        print("Đã đảo thứ tự danh sách.")
    else:
        print(BAD_SUB)


def main():
    orders = make_orders()
    handlers = {"1": show_orders, "2": add_order, "3": cancel, "4": cleanup}
    first = True
    while True:
        if not first:
            print()
        first = False
        print(MAIN_MENU)
        try:
            choice = input("Chọn chức năng (1-5): ").strip()
            if choice == "5":
                print("Tạm biệt!")
                return
            if choice in handlers:
                handlers[choice](orders)
            else:
                print(BAD_MAIN)
        except EOFError:  # hết dữ liệu nhập thì thoát êm
            return


if __name__ == "__main__":
    main()
