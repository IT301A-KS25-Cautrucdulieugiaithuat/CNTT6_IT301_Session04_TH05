# Phân tích và thiết kế: lịch sử ví ZaloPay

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| **1. Xem số dư và khoản chi lớn nhất** | choice = "1" (str) | - len(txs) <= 500: In Số dư: <tiền> (tính bằng đệ quy, <n> giao dịch) và Khoản chi lớn nhất: <mã> <tiền>.<br>- len(txs) > 500: In Số dư: <tiền> (tính bằng vòng lặp, <n> giao dịch). | - Bẫy 1 (lịch sử dài > 500, VD 20.006 hoặc 100.000 GD): Tự chuyển sang net_loop, không gọi net_rec hay largest_spend để tránh RecursionError.<br>- Bẫy 3 (không có khoản CHI): largest_spend trả None, in Khoản chi lớn nhất: chưa có giao dịch chi; nếu có 2 khoản chi bằng nhau, giữ khoản xuất hiện trước. |
| **2. Nạp hoặc chi** | choice = "2" (str), kind_text (str), amount_text (str) | Đã ghi <mã ZPxxx>. Số dư: <tiền mới> (chi đúng bằng số dư vẫn hợp lệ, số dư còn 0đ). | - Bẫy 4 (sai loại): Lỗi: Loại phải là NAP hoặc CHI<br>- Bẫy 4 (sai tiền <= 0, số thực, chữ, rỗng): Lỗi: Số tiền phải là số nguyên dương<br>- Bẫy 4 (chi vượt số dư): Lỗi: Số dư không đủ: còn <tiền> |
| **3. Nạp lịch sử dài (giả lập)** | choice = "3" (str) | Nối thêm 20.000 giao dịch vào txs và in Đã nạp lịch sử <tổng số GD> giao dịch. | Không có bẫy nhập liệu; danh sách sau khi nối vượt ngưỡng RECURSION_SAFE = 500. |
| **4. Đo đệ quy và vòng lặp** | choice = "4" (str) | In bảng thời gian (ms) cho n = 200, 400, 800 và dòng Đệ quy với 5000 giao dịch: gặp RecursionError. | Bắt ngoại lệ RecursionError trong recursion_fails(5000) để chương trình không bị sập. |
| **5. Thoát** | choice = "5" (str) | Đã đăng xuất ví. Tạm biệt! và kết thúc vòng lặp. | Bẫy 5 (nhập ngoài 1..5, chữ cái, chuỗi rỗng): In Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5. và lặp lại menu. |

## 2. Luồng chương trình

    1. Khởi tạo txs = make_txs() (6 giao dịch mẫu, số dư 411.000đ).
    2. Lặp vô hạn (while True):
       2.1. Hiển thị menu 5 chức năng bằng show_menu().
       2.2. Đọc lựa chọn choice từ bàn phím (loại bỏ khoảng trắng đầu/cuối).
       2.3. Điều hướng theo choice:
            - "1": Gọi balance(txs) -> lấy (số dư, cách tính). In số dư. Nếu cách tính là "đệ quy" (len <= 500), gọi largest_spend(txs) và in kết quả.
            - "2": Nhập loại giao dịch và số tiền -> gọi add_tx(txs, kind, amount). Nếu hợp lệ thì in mã giao dịch và số dư mới; nếu ném ValueError thì bắt lỗi và in "Lỗi: <thông báo>".
            - "3": Nối make_big_txs(20000) vào cuối txs và in tổng số giao dịch hiện có.
            - "4": Gọi benchmark((200, 400, 800)) in bảng so sánh ms, sau đó gọi recursion_fails(5000) và in kết quả.
            - "5": In lời chào tạm biệt và break khỏi vòng lặp.
            - Khác: In thông báo lựa chọn không hợp lệ và quay lại bước 2.1.

## 3. Call stack của net_rec

Hình call stack với 3 giao dịch (txs = [["ZP001", "NAP", 500000], ["ZP002", "CHI", 45000], ["ZP003", "CHI", 120000]]):

    Gọi đi xuống (đẩy frame vào Call Stack):
    net_rec(txs, 0)
     └── 500000 + net_rec(txs, 1)
                   └── -45000 + net_rec(txs, 2)
                                 └── -120000 + net_rec(txs, 3)  <-- Điểm cơ sở (i == 3 == len(txs))

    Trả về đi lên (giải phóng frame khỏi Call Stack):
    net_rec(txs, 3) -> trả về 0
    net_rec(txs, 2) -> -120000 + 0 = -120000
    net_rec(txs, 1) -> -45000 + (-120000) = -165000
    net_rec(txs, 0) -> 500000 + (-165000) = 335000

- **Số khung cùng lúc với n giao dịch, bộ nhớ phụ:** Khi đi tới trường hợp cơ sở (i = n), trên call stack tồn tại đồng thời **n + 1** khung gọi hàm (i = 0, 1, ..., n). Mỗi khung lưu tham chiếu txs, biến cục bộ i, kind, amount, delta và địa chỉ trả về, nên bộ nhớ phụ của đệ quy là $O(n)$.
- **sys.getrecursionlimit() trên máy của bạn:** 1000 (mặc định của CPython). Vì mỗi giao dịch tốn 1 tầng gọi hàm, với 5.000 giao dịch net_rec cần tới 5.001 tầng stack, vượt xa giới hạn 1.000 khung nên Python ném ngoại lệ RecursionError: maximum recursion depth exceeded.

## 4. Đệ quy và vòng lặp

Phiên bản Python, máy đo: Python 3.11 / Windows 11 (CPU Intel Core i5/i7) — *(cập nhật lại số liệu từ chức năng 4 trên máy của bạn)*

| n | Đệ quy (ms) | Vòng lặp (ms) |
|---|---|---|
| 200 | 0.026 | 0.008 |
| 400 | 0.053 | 0.016 |
| 800 | 0.109 | 0.032 |

| Tiêu chí | Đệ quy | Vòng lặp |
|---|---|---|
| Thời gian | $O(n)$, chậm hơn khoảng 3–4 lần do chi phí tạo và hủy stack frame ở mỗi bước. | $O(n)$, nhanh hơn đáng kể vì chỉ cập nhật biến cục bộ trong một khung hàm duy nhất. |
| Bộ nhớ phụ | $O(n)$ do phải giữ $n + 1$ stack frame trên ngăn xếp cho đến khi chạm đáy đệ quy. | $O(1)$ vì chỉ dùng một biến tích lũy total và biến lặp. |
| An toàn với lịch sử dài | Không an toàn; sập chương trình (RecursionError) khi $n$ vượt ngưỡng giới hạn stack (~1.000). | An toàn tuyệt đối; xử lý mượt mà hàng trăm nghìn giao dịch mà không tràn stack. |

**Vì sao không tăng giới hạn đệ quy:**
1. **Rủi ro tràn bộ nhớ ngăn xếp hệ điều hành (Stack Overflow / Segmentation Fault):** sys.setrecursionlimit() chỉ nâng rào cản kiểm tra của trình thông dịch Python chứ không cấp phát thêm bộ nhớ stack của hệ điều hành (C stack). Nếu đặt quá cao và dữ liệu đủ lớn, tiến trình Python sẽ sập đột ngột ở mức hệ thống mà không thể bắt lỗi bằng try...except.
2. **Lãng phí hiệu năng và bộ nhớ:** Bài toán cộng dồn tuyến tính vốn có giải pháp vòng lặp tối ưu hơn về cả tốc độ lẫn bộ nhớ $O(1)$; ép dùng đệ quy sâu làm tăng độ phức tạp không gian lên $O(n)$ một cách không cần thiết.