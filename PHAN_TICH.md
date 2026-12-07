# Phân tích: Pharmacity Order Cleanup CLI

Mỗi đơn là `[mã đơn, trạng thái "MOI" hoặc "HUY", số tiền]`, xếp theo thời gian nhận. Gọi n là số đơn trong danh sách.

## 1. Input / Output của từng chức năng

| Chức năng | Input | Output trường hợp thường | Các bẫy |
|---|---|---|---|
| 1. Xem danh sách | không có | `1. PC1001 \| MOI \| 120.000đ` ... | Danh sách rỗng: `Chưa có đơn nào.` (không lỗi) |
| 2. Nhận đơn | mã đơn, số tiền | `Đã nhận đơn PC1007: 15.000đ.`, đơn vào cuối danh sách với trạng thái MOI | Mã sai dạng (không phải `PC` + 4 chữ số): `Lỗi: Mã đơn phải gồm PC và 4 chữ số`. Số tiền không phải số nguyên dương: `Lỗi: Số tiền phải là số nguyên dương`. Mã gõ chữ thường (`pc1007`) được chuẩn hóa. Cho phép nhận trùng mã vì ứng dụng có thể gửi trùng, sẽ gộp sau |
| 3. Hủy đơn | mã đơn | `Đã hủy 1 đơn.` (mọi đơn mã đó đang MOI chuyển sang HUY) | Mã sai dạng: lỗi mã đơn. Không có đơn mã đó: `Lỗi: Không có đơn <MÃ>`. Có nhưng đã hủy hết: `Lỗi: Đơn <MÃ> đã hủy` |
| 4.1 Bỏ đơn hủy | không có | `Đã bỏ <k> đơn hủy. Còn <n> đơn.` | Các đơn còn lại giữ nguyên thứ tự nhận. Danh sách rỗng hoặc toàn hủy: không lỗi |
| 4.2 Gộp đơn trùng liền nhau | không có | `Đã gộp <k> đơn trùng. Còn <n> đơn.` (giữ đơn đầu mỗi nhóm) | Chỉ gộp đơn **liền nhau**: `A, B, A` không gộp gì. Rỗng, một đơn: không lỗi |
| 4.3 Đảo thứ tự | không có | `Đã đảo thứ tự danh sách.` | Rỗng, một đơn: giữ nguyên, không lỗi |
| Menu phụ sai | | `Lựa chọn không hợp lệ.` | |
| 5. Thoát | không có | `Tạm biệt!` | Menu chính sai: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

Hai đơn được coi là trùng khi **cùng mã đơn** (ứng dụng gửi cùng một đơn nhiều lần liền nhau).

## 2. Luồng chương trình

```
orders = make_orders()
lặp mãi:
    in menu chính, nhập lựa chọn
    5: in lời tạm biệt, dừng
    1: in từng đơn (hoặc "Chưa có đơn nào." nếu rỗng)
    2: nhập mã -> sai dạng thì báo lỗi
       nhập số tiền -> không phải số nguyên dương thì báo lỗi
       receive_order: thêm [mã, "MOI", tiền] vào cuối
    3: nhập mã -> sai dạng thì báo lỗi
       không có đơn mã đó: báo "Không có đơn"
       cancel_order: đổi MOI thành HUY; nếu không đổi được đơn nào: báo "đã hủy"
    4: hỏi thao tác 1, 2 hoặc 3
       1: drop_cancelled  -> in số đơn bỏ và số đơn còn lại
       2: merge_duplicates -> in số đơn gộp và số đơn còn lại
       3: reverse_in_place -> in thông báo đã đảo
       khác: "Lựa chọn không hợp lệ."
    khác: thông báo menu chính sai
```

Mọi lỗi nhập đều in thông báo rồi quay lại menu chính, chương trình không dừng.

## 3. Chạy tay `compact` trên 9 đơn mẫu

`compact` dồn đơn không hủy lên đầu, giữ thứ tự, trong một lượt, dùng **hai chỉ số**: `read` đọc từng đơn từ 0 đến n - 1; `write` là ô sẽ ghi đơn giữ lại tiếp theo (luôn `write <= read`). Chỉ gán `orders[write] = orders[read]` khi `read != write`, để không gán thừa vào chính nó. Ký hiệu `1001M` là đơn PC1001 trạng thái MOI, `1002H` là đơn PC1002 trạng thái HUY.

Danh sách ban đầu: `[1001M, 1002H, 1003M, 1003M, 1004M, 1005M, 1005M, 1005M, 1006H]`

| `read` | Đơn đọc | Thao tác | `write` sau bước | Số lần gán | Danh sách sau bước |
|---|---|---|---|---|---|
| 0 | 1001M | `read == write`, không gán | 1 | 0 | `[1001M, 1002H, 1003M, 1003M, 1004M, 1005M, 1005M, 1005M, 1006H]` |
| 1 | 1002H | đơn hủy, bỏ qua | 1 | 0 | (không đổi) |
| 2 | 1003M | `orders[1] = orders[2]` | 2 | 1 | `[1001M, 1003M, 1003M, 1003M, 1004M, 1005M, 1005M, 1005M, 1006H]` |
| 3 | 1003M | `orders[2] = orders[3]` | 3 | 2 | `[1001M, 1003M, 1003M, 1003M, 1004M, ...]` |
| 4 | 1004M | `orders[3] = orders[4]` | 4 | 3 | `[1001M, 1003M, 1003M, 1004M, 1004M, 1005M, ...]` |
| 5 | 1005M | `orders[4] = orders[5]` | 5 | 4 | `[1001M, 1003M, 1003M, 1004M, 1005M, 1005M, 1005M, 1005M, 1006H]` |
| 6 | 1005M | `orders[5] = orders[6]` | 6 | 5 | (như trên) |
| 7 | 1005M | `orders[6] = orders[7]` | 7 | 6 | (như trên) |
| 8 | 1006H | đơn hủy, bỏ qua | 7 | 6 | (như trên) |

Kết thúc: `compact` trả về `(7, 6)`: **7 đơn giữ lại**, **6 lần gán**. Các ô từ chỉ số 7 trở đi (`1005M, 1006H`) là phần thừa, `drop_cancelled` cắt đuôi bằng `del orders[7:]` một lần, còn `[1001M, 1003M, 1003M, 1004M, 1005M, 1005M, 1005M]`: 7 đơn, giữ đúng thứ tự nhận.

## 4. So sánh bỏ đơn hủy bằng `remove` và bằng dồn tại chỗ

**Cách cũ:** `for order in orders[:]: if order[1] == "HUY": orders.remove(order)`. Mỗi lần `remove` (a) tìm đơn từ đầu danh sách và (b) dịch mọi phần tử phía sau vị trí xóa lên một ô.

Với trường hợp xấu là đơn hủy nằm xen kẽ (n/2 đơn hủy, đơn hủy thứ m nằm ở vị trí m + 1 khi danh sách còn n - m đơn), số phần tử phải dịch là:

`Σ (n - 2m - 2)` với m từ 0 đến n/2 - 1, bằng **n²/4 - n/2** (đã kiểm chứng bằng mô phỏng ở n = 5.000, 10.000 và 20.000).

| n | Phần tử bị dịch (`remove`) | Gán của `compact` | Thời gian `remove` | Thời gian `drop_cancelled` |
|---|---|---|---|---|
| 5.000 | 6.247.500 | 2.499 | 39,1 ms | 0,36 ms |
| 10.000 | 24.995.000 | 4.999 | 165,2 ms | 0,69 ms |
| 20.000 | 99.990.000 | 9.999 | 1.089,4 ms | 1,54 ms |
| 40.000 | 399.980.000 | 19.999 | 6.916,5 ms | 2,88 ms |
| 200.000 | 9.999.900.000 (gần 10 tỷ) | 99.999 | cỡ vài phút (ước tính theo bình phương, chưa chạy thật) | 15,6 ms |

(Thời gian đo trên máy mình, Python 3.13.18; một lần chạy mỗi mốc, nên chỉ dùng để thấy xu hướng, không phải con số chính xác.)

- **Cách cũ: O(n²)** thời gian: n gấp đôi thì thời gian tăng khoảng 4 đến 6 lần (39 ms, 165 ms, 1.089 ms, 6.917 ms). Đó là lý do ngày khuyến mãi có hàng trăm nghìn đơn thì treo.
- **`compact`: O(n)** thời gian, bộ nhớ phụ O(1). Mỗi đơn được đọc đúng một lần và gán nhiều nhất một lần: n gấp đôi thì thời gian gấp đôi (0,36 lên 0,69 lên 1,54 lên 2,88 ms), và 200.000 đơn xong trong 15,6 ms, dưới yêu cầu 2 giây rất xa.

**Vì sao `del orders[k:]` ở cuối chỉ chạy một lần là chấp nhận được?** Vì đây là một thao tác duy nhất xóa cả **phần đuôi**: phía sau đoạn bị xóa không còn phần tử nào nên **không có phần tử nào phải dịch**, chi phí chỉ là O(n - k) để giải phóng các tham chiếu thừa, không vượt quá O(n), và chỉ trả một lần. Khác với `remove`: mỗi lần xóa ở giữa lại bắt dịch cả phần phía sau, và lặp lại hàng trăm nghìn lần.

## 5. Hai hàm còn lại

**`merge_duplicates`** (một lượt, hai chỉ số): `write` là ô của đơn giữ lại cuối cùng. Với mỗi đơn đọc được ở `read = 1, 2, ...`, nếu mã **khác** mã của `orders[write]` thì đó là đơn đầu của nhóm mới: tăng `write` rồi gán. Vì so với đơn giữ lại cuối cùng (không so với toàn bộ danh sách), `A, B, A` không bị gộp (đơn A thứ hai khác B). Cuối cùng `del orders[write + 1:]` một lần. Thời gian O(n), bộ nhớ phụ O(1).

**`reverse_in_place`** (hai chỉ số đi vào giữa): `left = 0`, `right = n - 1`; khi `left < right` thì hoán đổi `orders[left]` với `orders[right]`, rồi `left += 1`, `right -= 1`. Chỉ có ⌊n/2⌋ lần hoán đổi; rỗng hoặc một đơn thì không làm gì. Thời gian O(n), bộ nhớ phụ O(1), không dùng `reverse()`, `[::-1]` hay `reversed()`.

## 6. Kiểm tra bằng thực nghiệm

`kiem_tra.py` kiểm tra thêm: 200.000 đơn (100.000 đơn hủy xen kẽ) bỏ đơn hủy dưới 2 giây và kết quả giống hệt cách lọc thông thường; `reverse_in_place` đúng với danh sách 0 đến 7 đơn; mã nguồn bốn hàm dọn dẹp không chứa `pop(`, `remove(`, `insert(`, `.reverse(`, `[::-1]`, `reversed(`; và chạy `main.py` với đúng chuỗi thao tác của màn hình mẫu trong đề (gộp 3 đơn còn 6, hủy `pc1005`, bỏ 3 đơn hủy còn 3).
