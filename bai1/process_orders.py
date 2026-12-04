"""Bài 1 - Làm sạch orders.csv và tạo clean.csv, excluded.csv, summary.json.

Chạy:  python bai1/process_orders.py [orders.csv] [thư_mục_ra]
"""
import csv
import json
import os
import sys

USD_TO_VND = 24300
SUPPORTED = {"VND": 1, "USD": USD_TO_VND}


def parse_amount(raw):
    """Trả về (số_nguyên, None) nếu hợp lệ, hoặc (None, lý_do)."""
    s = (raw or "").strip()
    if s == "":
        return None, "MISSING_AMOUNT"          # không tự điền dữ liệu thiếu
    try:
        value = int(s)                          # chỉ nhận số nguyên
    except ValueError:
        return None, "MISSING_AMOUNT"          # không phải số hợp lệ
    if value < 0:
        return None, "NEGATIVE_AMOUNT"
    return value, None                          # 0 vẫn hợp lệ


def process(rows):
    seen, clean, excluded = set(), [], []
    for row_no, r in enumerate(rows, start=2):  # header là dòng 1
        oid = r["order_id"]
        reason = None
        amount = None
        # Thứ tự ưu tiên: trùng > trạng thái > thiếu tiền > số âm > tiền tệ
        if oid in seen:
            reason = "DUPLICATE"
        elif r["status"] != "COMPLETED":
            reason = "STATUS"
        else:
            amount, reason = parse_amount(r["amount"])
            if reason is None and r["currency"] not in SUPPORTED:
                reason = "CURRENCY"
        seen.add(oid)                           # giữ dòng đầu tiên của mỗi order_id
        if reason:
            excluded.append({"row": row_no, "order_id": oid, "reason": reason})
        else:
            clean.append({
                "order_id": oid,
                "customer_id": r["customer_id"],
                "revenue_vnd": amount * SUPPORTED[r["currency"]],
            })
    return clean, excluded


def write_csv(path, fields, data):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(data)


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else "orders.csv"
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.dirname(os.path.abspath(__file__))
    with open(src, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    clean, excluded = process(rows)

    by_customer = {}
    for c in clean:
        by_customer[c["customer_id"]] = by_customer.get(c["customer_id"], 0) + c["revenue_vnd"]
    summary = {
        "valid_orders": len(clean),
        "revenue_vnd": sum(c["revenue_vnd"] for c in clean),
        "revenue_by_customer": dict(sorted(by_customer.items())),
    }

    write_csv(os.path.join(out, "clean.csv"), ["order_id", "customer_id", "revenue_vnd"], clean)
    write_csv(os.path.join(out, "excluded.csv"), ["row", "order_id", "reason"], excluded)
    with open(os.path.join(out, "summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    raw_sum = sum(int(r["amount"]) for r in rows if r["amount"].strip())
    print(f"Tổng dòng dữ liệu: {len(rows)} | hợp lệ: {len(clean)} | bị loại: {len(excluded)}")
    print(f"Doanh thu hợp lệ: {summary['revenue_vnd']:,} VND | cộng thô cột amount: {raw_sum:,}")
    print(json.dumps(summary["revenue_by_customer"], indent=2))


if __name__ == "__main__":
    main()
