"""Chương trình menu dòng lệnh lịch sử ví ZaloPay. Chạy: python main.py"""
from vi_dien_tu import make_txs, make_big_txs, money, balance, largest_spend, add_tx, benchmark, recursion_fails

SIZES = (200, 400, 800)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== ZALOPAY - LỊCH SỬ VÍ =====")
    print("1. Xem số dư và khoản chi lớn nhất")
    print("2. Nạp hoặc chi")
    print("3. Nạp lịch sử dài (giả lập)")
    print("4. Đo đệ quy và vòng lặp")
    print("5. Thoát")


def summary(txs):
    """Chức năng 1: in "Số dư: <tiền> (tính bằng <cách>, <n> giao dịch)" và khoản chi lớn nhất."""
    total, method = balance(txs)
    count = len(txs)
    print(f"Số dư: {money(total)} (tính bằng {method}, {count} giao dịch)")
    if method == "đệ quy":
        best_spend = largest_spend(txs)
        if best_spend is not None:
            print(f"Khoản chi lớn nhất: {best_spend[0]} {money(best_spend[2])}")
        else:
            print("Khoản chi lớn nhất: chưa có giao dịch chi")


def benchmark_menu():
    """Chức năng 4: bảng thời gian với n = 200, 400, 800 và kết quả thử đệ quy với 5.000 giao dịch."""
    rows = benchmark(SIZES)
    print("n | đệ quy (ms) | vòng lặp (ms)")
    for n, rec_ms, loop_ms in rows:
        print(f"{n} | {rec_ms:.3f} | {loop_ms:.3f}")
    status = "gặp RecursionError" if recursion_fails(5000) else "chạy được"
    print(f"Đệ quy với 5000 giao dịch: {status}")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lựa chọn sai in thông báo và hỏi lại."""
    txs = make_txs()
    while True:
        show_menu()
        choice = input("Chọn chức năng (1-5): ").strip()
        match choice:
            case "1":
                summary(txs)
            case "2":
                kind_text = input("Loại (NAP/CHI): ")
                amount_text = input("Số tiền (đồng): ")
                try:
                    new_tx = add_tx(txs, kind_text, amount_text)
                    new_balance, _ = balance(txs)
                    print(f"Đã ghi {new_tx[0]}. Số dư: {money(new_balance)}")
                except ValueError as error:
                    print(f"Lỗi: {error}")
            case "3":
                txs.extend(make_big_txs(20000))
                print(f"Đã nạp lịch sử {len(txs)} giao dịch.")
            case "4":
                benchmark_menu()
            case "5":
                print("Đã đăng xuất ví. Tạm biệt!")
                break
            case _:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()