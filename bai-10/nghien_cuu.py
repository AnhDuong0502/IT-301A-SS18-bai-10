from collections import Counter
import random
import timeit
from ban_chay import make_sales, slow_report, sales_report


def counter_most_common_raw(sales):
    counts = Counter()
    for model, qty in sales:
        m = model.strip().upper()
        q = qty.strip()
        if m and q.isdigit() and int(q) > 0:
            counts[m] += int(q)
    return counts.most_common()


def counter_report(sales):
    counts = Counter()
    skipped = []
    for k, (model, qty) in enumerate(sales, 1):
        m = model.strip().upper()
        q = qty.strip()
        if not m:
            skipped.append("Bỏ qua dòng %d: mã máy trống" % k)
        elif not q.isdigit() or int(q) == 0:
            skipped.append("Bỏ qua dòng %d: số lượng '%s' không hợp lệ" % (k, qty))
        else:
            counts[m] += int(q)
    ordered = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    return ["%d. %s: %d máy" % (k, m, c) for k, (m, c) in enumerate(ordered, 1)] + skipped


if __name__ == "__main__":
    sample = make_sales()
    print("most_common() thô:", counter_most_common_raw(sample))
    print("counter_report khớp slow_report mẫu:", counter_report(sample) == slow_report(sample))
    rng = random.Random(100)
    for _ in range(300):
        data = [(rng.choice(["a1", "A1", " b2 ", "C3", "", "d4"]), rng.choice(["1", "2", "0", "-1", "x", " 3 ", "10"]))
                for _ in range(rng.randint(0, 15))]
        assert counter_report(data) == slow_report(data) == sales_report(data)
    print("Đối chiếu 300 bộ ngẫu nhiên: ĐẠT")
    for n in (500, 1000, 2000, 200000):
        rng_b = random.Random(10)
        big = [("M%03d" % rng_b.randint(0, 199), str(rng_b.randint(1, 5))) for _ in range(n)]
        ms_sales = timeit.timeit(lambda: sales_report(big), number=3) / 3.0 * 1000.0
        ms_counter = timeit.timeit(lambda: counter_report(big), number=3) / 3.0 * 1000.0
        if n <= 2000:
            ms_slow = timeit.timeit(lambda: slow_report(big), number=1) * 1000.0
            print(f"n={n}: slow={ms_slow:.2f} ms | sales_report={ms_sales:.2f} ms | counter_report={ms_counter:.2f} ms")
        else:
            print(f"n={n}: sales_report={ms_sales:.2f} ms | counter_report={ms_counter:.2f} ms")
