"""Bài 3 - v2: như v1 nhưng thêm trường `eligible` (phần giá trị được ưu đãi).

Chạy:  python bai2_3/checkout_v2.py input.json     (hoặc: cat input.json | python ... )
"""
import json
import sys

MAX_VALUE = 1_000_000_000
DISCOUNT_THRESHOLD = 460_000      # subtotal phải LỚN HƠN mới được giảm
DISCOUNT_PERCENT = 11
DISCOUNT_CAP = 80_000
FREE_SHIP_THRESHOLD = 990_000     # subtotal LỚN HƠN HOẶC BẰNG thì miễn phí giao hàng


def is_valid_int(v, low=0, high=MAX_VALUE):
    """Chỉ nhận số nguyên thật (bool là con của int trong Python nên phải loại riêng)."""
    return type(v) is int and low <= v <= high


def solve(item):
    if not isinstance(item, dict) or "id" not in item:
        return {"id": item.get("id") if isinstance(item, dict) else None, "error": "INVALID_INPUT"}
    oid = item["id"]
    sub, ship, elig = item.get("subtotal"), item.get("shipping"), item.get("eligible")
    if not (is_valid_int(sub) and is_valid_int(ship)):
        return {"id": oid, "error": "INVALID_INPUT"}
    if not is_valid_int(elig, 0, sub):          # [v2] eligible bắt buộc, 0 <= eligible <= subtotal
        return {"id": oid, "error": "INVALID_INPUT"}

    # [v2] Điều kiện và khoản giảm dùng `elig`; miễn ship và tổng vẫn dùng `sub` đầy đủ
    discount = min(elig * DISCOUNT_PERCENT // 100, DISCOUNT_CAP) if elig > DISCOUNT_THRESHOLD else 0
    shipping = 0 if sub >= FREE_SHIP_THRESHOLD else ship
    return {
        "id": oid,
        "automatic_discount": discount,
        "voucher_discount": 0,
        "shipping": shipping,
        "total": sub - discount - 0 + shipping,
    }


def solve_all(rows):
    return [solve(x) for x in rows]   # mỗi đơn xử lý độc lập, đơn sai không làm dừng cả mảng


def main():
    try:
        rows = json.load(open(sys.argv[1], encoding="utf-8")) if len(sys.argv) > 1 else json.load(sys.stdin)
    except (OSError, json.JSONDecodeError) as e:
        print(f"Không đọc được đầu vào: {e}", file=sys.stderr)
        sys.exit(1)
    if not isinstance(rows, list):
        print("Đầu vào phải là một mảng JSON", file=sys.stderr)
        sys.exit(1)
    print(json.dumps(solve_all(rows), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
