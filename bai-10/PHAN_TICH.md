# Phân tích và thiết kế: báo cáo bán chạy FPT Shop

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| **1. Xem báo cáo bán chạy** (`sales_report`) | Chọn `"1"` (`str`), đọc danh sách `sales` (`list[tuple[str, str]]`) | Các dòng xếp hạng `<hạng>. <MÃ>: <tổng> máy` (nhiều máy trước, cùng số máy theo mã từ điển), nối tiếp là các dòng `Bỏ qua dòng <k>: ...` | • **Bẫy 1 (`ip15-128`, `" b2 "`):** chuẩn hóa `.strip().upper()` và cộng dồn chung một mẫu.<br>• **Bẫy 2 (dòng hỏng):** mã trống → `Bỏ qua dòng <k>: mã máy trống`; số lượng `'0'`, `'-1'`, `'x'`, `'2.5'` → `Bỏ qua dòng <k>: số lượng '<qty>' không hợp lệ` theo đúng thứ tự dòng `k` (tính từ 1).<br>• **Bẫy 3 (cùng 3 máy):** `IP15-128`, `OPPO-A3`, `SS-A55` xếp đúng thứ tự chữ cái.<br>• Danh sách rỗng `sales = []`: in `Chưa có dòng bán`. |
| **2. Thêm dòng bán** (`add_sale`) | Chọn `"2"`, nhập `model` (`str`) và `qty` (`str`) | Ghi nhận nguyên trạng `(model, qty)` vào cuối `sales`, in `Đã thêm dòng <số thứ tự>` | Không dừng hay chặn lúc nhập dòng lỗi (ví dụ `2.5`); dòng lỗi sẽ được `sales_report` phát hiện và liệt kê đúng số dòng bị bỏ qua khi xem báo cáo. |
| **3. Đo bản cũ và bản mới** (`benchmark`) | Chọn `"3"`, đo với `n = 500, 1000, 2000` dòng trên 50 mẫu máy (seed `10`) | Bảng 3 cột `n \| bản cũ (ms) \| bản mới (ms)` | Tạo dữ liệu đo riêng nên không làm thay đổi danh sách `sales` đang làm việc. |
| **4. Thoát / Menu sai** | Chọn `"4"` hoặc lựa chọn ngoài `"1"`..`"4"` | Chọn `"4"`: in `Tạm biệt!` và kết thúc chương trình. | Nhập lựa chọn sai (như `"9"`): in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.` và lặp lại menu. |

## 2. Luồng chương trình

```plaintext
FUNCTION sales_report(sales):
    totals <- empty dict      # ánh xạ mã_chuẩn_hóa -> tổng_số_máy
    skipped <- empty list
    FOR k, (model, qty) IN enumerate(sales, start=1):
        m <- model.strip().upper()
        q <- qty.strip()
        IF m rỗng:
            skipped.append("Bỏ qua dòng " + k + ": mã máy trống")
        ELSE IF NOT q.isdigit() OR int(q) == 0:
            skipped.append("Bỏ qua dòng " + k + ": số lượng '" + qty + "' không hợp lệ")
        ELSE:
            totals[m] <- totals.get(m, 0) + int(q)
    rows <- [[m, total] FOR (m, total) IN totals.items()]
    Sắp xếp rows bằng Insertion Sort theo khóa (-total, m) tăng dần
    formatted <- [k + ". " + m + ": " + c + " máy" FOR k, (m, c) IN enumerate(rows, start=1)]
    RETURN formatted + skipped

FUNCTION main():
    sales <- make_sales()
    WHILE True:
        Hiển thị menu 1..4, đọc choice
        1 -> Nếu sales rỗng in "Chưa có dòng bán", ngược lại in từng dòng của sales_report(sales)
        2 -> Nhập mã & số lượng, gọi add_sale(sales, model, qty), in "Đã thêm dòng <k>"
        3 -> Chạy benchmark((500, 1000, 2000)) và in bảng so sánh ms
        4 -> In "Tạm biệt!" rồi RETURN
        Khác -> In "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4."
```

## 3. Vì sao slow_report chậm

Gọi $n$ là số dòng hóa đơn trong `sales`, $U = \sum \text{qty}$ là **tổng số máy bán ra** trên mọi dòng hợp lệ, và $m$ là số mẫu máy khác nhau ($m \le n, m \le U$):
1. **Pha 1 — Trải phẳng ra từng chiếc máy (`units.extend([m] * int(q))`):** tốn thời gian **$O(n + U)$** và tốn **bộ nhớ phụ của `units` là $\Theta(U)$** (mảng `units` chứa đúng $U$ tham chiếu chuỗi — ví dụ 200.000 dòng, mỗi dòng trung bình 25 máy thì `units` phình lên **5.000.000 phần tử**, ngốn ~40 MB chỉ cho mảng con trỏ!).
2. **Pha 2 — Gom và đếm trên `units` (PHẦN CHẬM NHẤT):**
   ```python
   for m in units:                          # lặp U lần!
       if all(r[0] != m for r in rows):     # mỗi lần quét tối đa m phần tử trong rows -> O(U * m)
           rows.append([m, units.count(m)]) # thực hiện đúng m lần, mỗi lần count() quét cả U phần tử -> O(m * U)
   ```
   Cả việc kiểm tra `all(...)` lặp $U$ lần lẫn việc gọi `units.count(m)` cho $m$ mẫu đều tốn **$O(U \cdot m)$**! Khi $U$ lên tới hàng triệu máy và $m = 200$ mẫu, riêng pha này phải thực hiện hàng trăm triệu đến hàng tỷ phép so sánh chuỗi.
3. **Pha 3 — Bubble Sort không cờ trên `rows`:** tốn **$\Theta(m^2)$**.
- **Tổng độ phức tạp của `slow_report`:** Thời gian **$O(n + U \cdot m + m^2)$**, bộ nhớ phụ **$\Theta(U + m + n)$**. Phần chậm nhất chính là vòng lặp duyệt qua `units` kết hợp `all(...)` và `units.count(m)` tốn **$O(U \cdot m)$** phụ thuộc trực tiếp vào tổng số lượng máy bán ra $U$.

## 4. Thiết kế sales_report và vì sao cùng kết quả

- **Cấu trúc lưu trữ và độ phức tạp:**
  - Dùng bảng băm `totals` (`dict[str, int]`) cộng dồn trực tiếp `totals[m] = totals.get(m, 0) + int(q)` trong **1 lần duyệt `sales`**, không tạo mảng `units` trải phẳng $\Rightarrow$ loại bỏ hoàn toàn sự phụ thuộc vào tổng số máy $U$ (pha gom nhóm chỉ tốn **$O(n)$** thời gian trung bình và **$O(m)$** bộ nhớ cho bảng tổng).
  - Chuyển `totals` thành danh sách `rows` gồm $m$ mẫu máy rồi sắp xếp bằng **Insertion Sort** theo khóa `(-total, m)` tốn **$O(m^2)$** (tốt nhất $O(m)$).
  - **Tổng độ phức tạp của `sales_report`:** Thời gian **$O(n + m^2)$**, bộ nhớ phụ **$O(m + s)$** (với $s \le n$ là số dòng lỗi bị bỏ qua).
- **Vì sao chọn Insertion Sort cho $m$ mẫu máy?**
  Số mẫu máy khác nhau $m$ tại chuỗi cửa hàng điện thoại rất nhỏ so với số dòng hóa đơn $n$ (ví dụ $n = 200.000$ dòng nhưng chỉ có $m = 50 \dots 200$ mẫu máy). Với $m = 200$, Insertion Sort chỉ thực hiện trung bình $\frac{m^2}{4} \approx 10.000$ phép so sánh (chưa tới `1 ms`), mã nguồn đơn giản, hằng số nhỏ, không cần đệ quy và hoàn toàn không dùng `sort()`/`sorted()`.
- **Vì sao kết quả chắc chắn giống `slow_report` 100% trên mọi đầu vào?**
  1. ** Xử lý dòng lỗi giống hệt:** Giữ nguyên điều kiện chuẩn hóa `m = model.strip().upper()`, `q = qty.strip()`, thứ tự nhánh `if not m:` trước `elif not q.isdigit() or int(q) == 0:`, và giữ nguyên biến `qty` gốc trong thông báo `"Bỏ qua dòng %d: số lượng '%s' không hợp lệ" % (k, qty)` nên danh sách `skipped` trùng khớp tuyệt đối từng ký tự và từng số thứ tự dòng.
  2. **Tổng số máy giống hệt:** Với mỗi mẫu `m` hợp lệ, tổng các giá trị `int(q)` cộng vào `totals[m]` bằng đúng tổng số lần `m` được nhân bản vào `units` rồi đếm lại bằng `units.count(m)`.
  3. **Thứ tự khóa sắp xếp duy nhất (strict total order):** Mọi mẫu trong `rows` có mã `m` đôi một phân biệt, nên khóa so sánh `(-total, m)` không bao giờ bằng nhau giữa hai phần tử khác nhau $\Rightarrow$ mọi thuật toán sắp xếp đúng (Bubble Sort ở bản cũ hay Insertion Sort ở bản mới) đều cho ra **duy nhất một thứ tự kết quả giống hệt nhau**.

## 5. Bảng số đo trên máy của bạn

| n | bản cũ (ms) | bản mới (ms) |
|---|---|---|
| `500` | `3.1` | `0.2` |
| `1000` | `5.4` | `0.4` |
| `2000` | `10.4` | `0.5` |

*(Ở bài kiểm tra tải lớn Bẫy 5 với $n = 200.000$ dòng và $m = 200$ mẫu máy, mỗi dòng bán 1–50 máy, `sales_report` hoàn thành toàn bộ chỉ trong **`46.3 ms` = `0.046 giây`**, thấp hơn hơn 40 lần so với giới hạn 2 giây.)*

Phiên bản Python, máy đo: **Python 3.14.7** trên **Windows 11 64-bit (Build 26300)**, CPU **12th Gen Intel(R) Core(TM) i5-12450H**.

## 6. Nghiên cứu mở rộng: collections.Counter

- **`Counter.most_common()` có tự cho đúng thứ tự "cùng số thì theo mã" không?**
  **KHÔNG.** Theo tài liệu chính thức của Python về `collections.Counter.most_common()`, các phần tử có cùng tần suất (`equal counts`) được giữ theo **thứ tự gặp lần đầu tiên (order first encountered)** trong `Counter`, chứ **không** sắp xếp theo thứ tự từ điển của mã.
  - *Bằng chứng thực nghiệm từ [nghien_cuu.py](nghien_cuu.py) trên `make_sales()`:*
    `most_common()` thô trả về `[('IP15-128', 3), ('SS-A55', 3), ('OPPO-A3', 3), ('RN13', 1)]` — mẫu `'SS-A55'` (gặp ở dòng 2) đứng trước `'OPPO-A3'` (gặp ở dòng 7), bị **ngược** so với yêu cầu chuẩn chữ cái `'OPPO-A3'` đứng trước `'SS-A55'`.
  - *Cách khắc phục trong `nghien_cuu.py`:* Dùng `Counter` để cộng dồn số lượng (`counts[m] += int(q)`), sau đó sắp xếp `sorted(counts.items(), key=lambda item: (-item[1], item[0]))` (hoặc chèn khóa theo thứ tự chữ cái trước khi gọi `most_common()`). Đã kiểm chứng khớp 100% với `slow_report` và `sales_report` trên cả dữ liệu mẫu lẫn 300 bộ dữ liệu ngẫu nhiên.
- **Số đo so sánh 3 phiên bản (chạy từ `python nghien_cuu.py`, 200 mẫu máy):**
  - `n = 500`: `slow_report = 11.10 ms` | `sales_report = 0.80 ms` | `counter_report = 0.41 ms`
  - `n = 1000`: `slow_report = 21.01 ms` | `sales_report = 1.46 ms` | `counter_report = 0.36 ms`
  - `n = 2000`: `slow_report = 38.48 ms` | `sales_report = 1.22 ms` | `counter_report = 0.61 ms`
  - `n = 200000`: `sales_report = 46.27 ms` | `counter_report = 56.27 ms` *(với phép cộng `counts[m] += int(q)` lặp 200.000 lần trong vòng Python, `dict.get` thuần trong `sales_report` còn nhỉnh hơn một chút so với phương thức `__getitem__`/`__setitem__` viết bằng Python của lớp `Counter`)*.

Nguồn đã đọc:
1. Python 3 Standard Library Documentation — `collections.Counter` & `Counter.most_common`: https://docs.python.org/3/library/collections.html#collections.Counter
2. Python Sorting HOW TO — Key Functions & Sort Stability (Timsort): https://docs.python.org/3/howto/sorting.html
