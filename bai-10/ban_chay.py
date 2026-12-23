import random
import timeit


def make_sales():
    return [("IP15-128", "2"), ("SS-A55", "1"), ("ip15-128", "1"), ("RN13", "x"), ("SS-A55", "2"),
            ("", "1"), ("OPPO-A3", "3"), ("RN13", "0"), ("RN13", "1")]


def slow_report(sales):
    units, skipped = [], []
    for k, (model, qty) in enumerate(sales, 1):
        m, q = model.strip().upper(), qty.strip()
        if not m:
            skipped.append("Bỏ qua dòng %d: mã máy trống" % k)
        elif not q.isdigit() or int(q) == 0:
            skipped.append("Bỏ qua dòng %d: số lượng '%s' không hợp lệ" % (k, qty))
        else:
            units.extend([m] * int(q))
    rows = []
    for m in units:
        if all(r[0] != m for r in rows):
            rows.append([m, units.count(m)])
    for i in range(len(rows) - 1):
        for j in range(len(rows) - 1 - i):
            a, b = rows[j], rows[j + 1]
            if (-a[1], a[0]) > (-b[1], b[0]):
                rows[j], rows[j + 1] = b, a
    return ["%d. %s: %d máy" % (k, m, c) for k, (m, c) in enumerate(rows, 1)] + skipped


def sales_report(sales):
    totals = {}
    skipped = []
    for k, (model, qty) in enumerate(sales, 1):
        m = model.strip().upper()
        q = qty.strip()
        if not m:
            skipped.append("Bỏ qua dòng %d: mã máy trống" % k)
        elif not q.isdigit() or int(q) == 0:
            skipped.append("Bỏ qua dòng %d: số lượng '%s' không hợp lệ" % (k, qty))
        else:
            totals[m] = totals.get(m, 0) + int(q)
    rows = [[m, total] for m, total in totals.items()]
    for i in range(1, len(rows)):
        cur = rows[i]
        cur_key = (-cur[1], cur[0])
        j = i - 1
        while j >= 0 and (-rows[j][1], rows[j][0]) > cur_key:
            rows[j + 1] = rows[j]
            j -= 1
        rows[j + 1] = cur
    return ["%d. %s: %d máy" % (k, m, c) for k, (m, c) in enumerate(rows, 1)] + skipped


def add_sale(sales, model, qty):
    sales.append((model, qty))
    return len(sales)


def benchmark(sizes=(500, 1000, 2000)):
    results = []
    for n in sizes:
        rng = random.Random(10)
        data = [("M%02d" % rng.randint(0, 49), str(rng.randint(1, 5))) for _ in range(n)]
        ms_old = timeit.timeit(lambda: slow_report(data), number=1) * 1000.0
        ms_new = timeit.timeit(lambda: sales_report(data), number=1) * 1000.0
        results.append((n, ms_old, ms_new))
    return results
