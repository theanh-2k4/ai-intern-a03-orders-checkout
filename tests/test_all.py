"""Kiểm thử tự động cho Bài 1, Bài 2 (v1) và Bài 3 (v2). Chạy: python -m unittest discover -s tests -v"""
import os
import random
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "bai1"))
sys.path.insert(0, os.path.join(ROOT, "bai2_3"))

import checkout_v1 as v1  # noqa: E402
import checkout_v2 as v2  # noqa: E402
import process_orders as po  # noqa: E402


def row(oid, cust="C1", status="COMPLETED", amount="100", cur="VND"):
    return {"order_id": oid, "customer_id": cust, "status": status, "amount": amount, "currency": cur}


class TestBai1(unittest.TestCase):
    def test_duplicate_keeps_first_and_row_numbers(self):
        clean, ex = po.process([row("A"), row("A")])
        self.assertEqual(len(clean), 1)
        self.assertEqual(ex, [{"row": 3, "order_id": "A", "reason": "DUPLICATE"}])

    def test_priority_duplicate_over_status(self):
        _, ex = po.process([row("A"), row("A", status="CANCELLED")])
        self.assertEqual(ex[0]["reason"], "DUPLICATE")

    def test_priority_status_over_amount(self):
        _, ex = po.process([row("A", status="PENDING", amount="")])
        self.assertEqual(ex[0]["reason"], "STATUS")

    def test_priority_missing_over_currency(self):
        _, ex = po.process([row("A", amount="", cur="EUR")])
        self.assertEqual(ex[0]["reason"], "MISSING_AMOUNT")

    def test_priority_negative_over_currency(self):
        _, ex = po.process([row("A", amount="-5", cur="EUR")])
        self.assertEqual(ex[0]["reason"], "NEGATIVE_AMOUNT")

    def test_zero_is_valid(self):
        clean, ex = po.process([row("A", amount="0")])
        self.assertEqual((len(clean), len(ex)), (1, 0))

    def test_usd_conversion(self):
        clean, _ = po.process([row("A", amount="23", cur="USD")])
        self.assertEqual(clean[0]["revenue_vnd"], 558_900)

    def test_unsupported_currency(self):
        _, ex = po.process([row("A", cur="EUR")])
        self.assertEqual(ex[0]["reason"], "CURRENCY")

    def test_real_file_totals(self):
        import csv
        with open(os.path.join(ROOT, "data", "orders.csv"), newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        clean, ex = po.process(rows)
        self.assertEqual(len(rows), 50)
        self.assertEqual(len(clean) + len(ex), 50)          # mỗi dòng hoặc giữ hoặc loại
        self.assertEqual(len(clean), 20)
        self.assertEqual(sum(c["revenue_vnd"] for c in clean), 10_018_900)


class TestV1(unittest.TestCase):
    def total(self, sub, ship=30000):
        return v1.solve({"id": "x", "subtotal": sub, "shipping": ship})

    def test_samples(self):
        self.assertEqual(self.total(0)["total"], 30000)
        self.assertEqual(self.total(1)["total"], 30001)
        self.assertEqual(self.total(459999)["total"], 489999)

    def test_threshold_is_strict(self):
        self.assertEqual(self.total(460000)["automatic_discount"], 0)
        self.assertEqual(self.total(460001)["automatic_discount"], 50600)  # 50600.11 -> xuống

    def test_cap(self):
        self.assertEqual(self.total(727272)["automatic_discount"], 79999)  # 79999.92 -> xuống
        self.assertEqual(self.total(727273)["automatic_discount"], 80000)  # 80000.03 -> trần
        self.assertEqual(self.total(900000)["automatic_discount"], 80000)

    def test_free_shipping_boundary(self):
        self.assertEqual(self.total(989999)["shipping"], 30000)
        r = self.total(990000)
        self.assertEqual((r["shipping"], r["total"]), (0, 990000 - 80000))

    def test_discount_not_on_shipping(self):
        r = self.total(500000, 100000)
        self.assertEqual(r["total"], 500000 - 55000 + 100000)

    def test_voucher_always_zero(self):
        self.assertEqual(self.total(600000)["voucher_discount"], 0)

    def test_invalid_inputs(self):
        bad = [True, False, "100", None, 1.5, 5.0, -1, 1_000_000_001, [], {}]
        for b in bad:
            self.assertEqual(v1.solve({"id": "a", "subtotal": b, "shipping": 0}), {"id": "a", "error": "INVALID_INPUT"}, b)
            self.assertEqual(v1.solve({"id": "a", "subtotal": 0, "shipping": b}), {"id": "a", "error": "INVALID_INPUT"}, b)

    def test_missing_fields(self):
        self.assertEqual(v1.solve({"id": "a", "shipping": 0}), {"id": "a", "error": "INVALID_INPUT"})
        self.assertEqual(v1.solve({"id": "a", "subtotal": 0}), {"id": "a", "error": "INVALID_INPUT"})

    def test_max_value_ok(self):
        r = self.total(1_000_000_000, 1_000_000_000)
        self.assertEqual((r["automatic_discount"], r["shipping"], r["total"]), (80000, 0, 999_920_000))

    def test_extra_fields_ignored(self):
        r = v1.solve({"id": "a", "subtotal": 0, "shipping": 0, "foo": 1, "eligible": "abc"})
        self.assertNotIn("error", r)

    def test_bad_item_does_not_stop_array(self):
        out = v1.solve_all([{"id": "a", "subtotal": 0, "shipping": 0},
                            {"id": "b", "subtotal": "x", "shipping": 0},
                            {"id": "c", "subtotal": 1, "shipping": 0}])
        self.assertEqual([o["id"] for o in out], ["a", "b", "c"])
        self.assertIn("error", out[1])
        self.assertNotIn("error", out[2])

    def test_non_object_item(self):
        self.assertEqual(v1.solve(5), {"id": None, "error": "INVALID_INPUT"})

    def test_error_has_only_id_and_error(self):
        self.assertEqual(set(v1.solve({"id": "a", "subtotal": None, "shipping": 0})), {"id", "error"})


class TestV2(unittest.TestCase):
    def calc(self, sub, elig, ship=30000):
        return v2.solve({"id": "x", "subtotal": sub, "shipping": ship, "eligible": elig})

    def test_samples(self):
        self.assertEqual(self.calc(459999, 459999)["total"], 489999)

    def test_discount_uses_eligible(self):
        r = self.calc(1_000_000, 100_000)       # eligible nhỏ -> không giảm
        self.assertEqual(r["automatic_discount"], 0)
        r = self.calc(600_000, 500_000)         # giảm theo 500k, không phải 600k
        self.assertEqual(r["automatic_discount"], 55000)

    def test_cap_uses_eligible(self):
        self.assertEqual(self.calc(2_000_000, 1_000_000)["automatic_discount"], 80000)

    def test_free_ship_and_total_use_full_subtotal(self):
        r = self.calc(990_000, 0)
        self.assertEqual((r["shipping"], r["automatic_discount"], r["total"]), (0, 0, 990_000))
        r = self.calc(900_000, 500_000)         # subtotal < 990k -> vẫn trả ship
        self.assertEqual(r["shipping"], 30000)

    def test_eligible_invalid(self):
        for b in [True, "1", None, 1.0, -1, 11]:   # 11 > subtotal=10
            self.assertEqual(v2.solve({"id": "a", "subtotal": 10, "shipping": 0, "eligible": b}),
                             {"id": "a", "error": "INVALID_INPUT"}, b)

    def test_eligible_missing(self):
        self.assertEqual(v2.solve({"id": "a", "subtotal": 10, "shipping": 0}), {"id": "a", "error": "INVALID_INPUT"})

    def test_eligible_equals_subtotal_boundaries(self):
        for s in (0, 460000, 460001, 727273, 989999, 990000, 1_000_000_000):
            self.assertEqual(self.calc(s, s)["total"], v1.solve({"id": "x", "subtotal": s, "shipping": 30000})["total"])

    def test_backward_compat_random(self):
        """Khi eligible == subtotal, v2 phải cho đúng kết quả như v1 (kiểm tra 20.000 ca ngẫu nhiên)."""
        rnd = random.Random(42)
        for _ in range(20000):
            s = rnd.choice([rnd.randint(0, 1_500_000), rnd.randint(0, 1_000_000_000)])
            sh = rnd.randint(0, 200_000)
            a = v1.solve({"id": "i", "subtotal": s, "shipping": sh})
            b = v2.solve({"id": "i", "subtotal": s, "shipping": sh, "eligible": s})
            self.assertEqual(a, b)


if __name__ == "__main__":
    unittest.main()
