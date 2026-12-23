from ban_chay import make_sales, sales_report, add_sale, benchmark


def show_menu():
    print()
    print("===== FPT SHOP - MẪU MÁY BÁN CHẠY =====")
    print("1. Xem báo cáo bán chạy")
    print("2. Thêm dòng bán")
    print("3. Đo bản cũ và bản mới")
    print("4. Thoát")


def main():
    sales = make_sales()
    while True:
        show_menu()
        choice = input("Chọn chức năng (1-4): ").strip()
        if choice == "1":
            if not sales:
                print("Chưa có dòng bán")
            else:
                lines = sales_report(sales)
                if not lines:
                    print("Chưa có dòng bán")
                else:
                    for line in lines:
                        print(line)
        elif choice == "2":
            model = input("Mã mẫu máy: ")
            qty = input("Số lượng: ")
            line_no = add_sale(sales, model, qty)
            print(f"Đã thêm dòng {line_no}")
        elif choice == "3":
            print("n | bản cũ (ms) | bản mới (ms)")
            for n, ms_old, ms_new in benchmark((500, 1000, 2000)):
                print(f"{n} | {ms_old:.1f} | {ms_new:.1f}")
        elif choice == "4":
            print("Tạm biệt!")
            return
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.")


if __name__ == "__main__":
    main()
