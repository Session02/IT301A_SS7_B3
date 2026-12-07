"""Kiểm tra tự viết cho bài Pharmacity Order Cleanup (7 mục)."""
import inspect
import random
import subprocess
import sys
import time

import don_thuoc as dt

results = []


def check(name, condition):
    results.append((name, bool(condition)))
    print(("ĐẠT  " if condition else "TRƯỢT"), name)


def code_of(func):
    # Mã nguồn hàm đã bỏ chú thích (để kiểm tra các lời gọi bị cấm)
    return "\n".join(line.split("#")[0] for line in inspect.getsource(func).splitlines())


def orders_of(*specs):
    return [[code, status, 1000] for code, status in specs]


sample = dt.make_orders()
check("1. make_orders: 9 đơn, 2 đơn hủy, PC1003 và PC1005 gửi trùng liền nhau; mỗi lần gọi là list mới",
      len(sample) == 9 and sum(o[1] == "HUY" for o in sample) == 2
      and [o[0] for o in sample].count("PC1003") == 2 and [o[0] for o in sample].count("PC1005") == 3
      and dt.make_orders() is not sample)

orders = dt.make_orders()
same_object = orders
result = dt.compact(orders)
check("2. compact: tại chỗ, đơn giữ lại giữ thứ tự, trả về (7 đơn giữ lại, 6 lần gán)",
      result == (7, 6) and orders is same_object and len(orders) == 9
      and [o[0] for o in orders[:7]] == ["PC1001", "PC1003", "PC1003", "PC1004", "PC1005", "PC1005", "PC1005"]
      and dt.compact([]) == (0, 0))

orders = dt.make_orders()
removed = dt.drop_cancelled(orders)
mixed = orders_of(("A", "MOI"), ("B", "HUY"), ("C", "MOI"), ("D", "HUY"), ("E", "HUY"), ("F", "MOI"))
removed_mixed = dt.drop_cancelled(mixed)
check("3. drop_cancelled: bỏ đúng số đơn hủy, các đơn còn lại giữ thứ tự nhận; rỗng và toàn hủy không lỗi",
      removed == 2 and len(orders) == 7 and all(o[1] == "MOI" for o in orders)
      and removed_mixed == 3 and [o[0] for o in mixed] == ["A", "C", "F"]
      and dt.drop_cancelled([]) == 0 and dt.drop_cancelled(orders_of(("X", "HUY"))) == 1)

orders = dt.make_orders()
merged = dt.merge_duplicates(orders)
aba = orders_of(("A", "MOI"), ("B", "MOI"), ("A", "MOI"))
check("4. merge_duplicates: 9 đơn mẫu gộp 3 còn 6; A, B, A không gộp gì; rỗng, một đơn không lỗi",
      merged == 3 and [o[0] for o in orders] == ["PC1001", "PC1002", "PC1003", "PC1004", "PC1005", "PC1006"]
      and dt.merge_duplicates(aba) == 0 and len(aba) == 3
      and dt.merge_duplicates([]) == 0 and dt.merge_duplicates(orders_of(("A", "MOI"))) == 0)

reverse_ok = True
for n in range(0, 8):
    items = [[f"X{i}", "MOI", i] for i in range(n)]
    expected = list(reversed(items))
    target = items
    reverse_ok = reverse_ok and dt.reverse_in_place(items) is None and items == expected and items is target
banned = ("pop(", "remove(", "insert(", ".reverse(", "[::-1]", "reversed(")
all_src = "\n".join(code_of(f) for f in (dt.compact, dt.drop_cancelled, dt.merge_duplicates, dt.reverse_in_place))
check("5. reverse_in_place đúng với 0 đến 7 đơn (tại chỗ, trả None); không dùng pop/remove/insert/reverse()/[::-1]/reversed()",
      reverse_ok and not any(w in all_src for w in banned))

random.seed(4)
big = [[f"PC{i % 10000:04d}", "HUY" if i % 2 else "MOI", i] for i in range(200000)]
expected_big = [o for o in big if o[1] != "HUY"]
start = time.perf_counter()
removed_big = dt.drop_cancelled(big)
elapsed = time.perf_counter() - start
check("6. 200.000 đơn, bỏ 100.000 đơn hủy dưới 2 giây, kết quả giống cách lọc thông thường",
      removed_big == 100000 and big == expected_big and elapsed < 2)


def run_main(lines):
    return subprocess.run([sys.executable, "main.py"], input="\n".join(lines) + "\n",
                          capture_output=True, text=True, timeout=20).stdout


out = run_main(["4", "2", "3", "pc1005", "4", "1", "1", "2", "PC12", "2", "pc1007", "-5",
                "3", "PC9999", "3", "PC1002", "4", "9", "4", "3", "x", "5"])
expected = [
    "Đã gộp 3 đơn trùng. Còn 6 đơn.", "Đã hủy 1 đơn.", "Đã bỏ 3 đơn hủy. Còn 3 đơn.",
    "1. PC1001 | MOI | 120.000đ", dt.MSG_BAD_CODE, dt.MSG_BAD_AMOUNT,
    "Lỗi: Không có đơn PC9999", "Lỗi: Không có đơn PC1002",
    "Lựa chọn không hợp lệ.", "Đã đảo thứ tự danh sách.",
    "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.",
]
# hủy hết 4 mã đang MOI rồi bỏ đơn hủy: danh sách rỗng; sau đó xem, đảo, gộp đều không được lỗi
out_empty = run_main(["3", "PC1001", "3", "PC1003", "3", "PC1004", "3", "PC1005", "4", "1",
                      "1", "4", "3", "4", "2", "5"])
check("7. main.py chạy đúng chuỗi màn hình mẫu của đề; danh sách rỗng không lỗi; không dừng vì lỗi",
      all(e in out for e in expected) and "Traceback" not in out + out_empty
      and "Đã bỏ 9 đơn hủy. Còn 0 đơn." in out_empty and "Chưa có đơn nào." in out_empty
      and "Đã đảo thứ tự danh sách." in out_empty and "Đã gộp 0 đơn trùng. Còn 0 đơn." in out_empty)

passed = sum(ok for _, ok in results)
print(f"\nĐạt {passed}/{len(results)} mục")
sys.exit(0 if passed == len(results) else 1)
