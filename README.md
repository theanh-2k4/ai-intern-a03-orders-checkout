# A03 – Làm sạch đơn hàng & tính tiền thanh toán

> Bài thực hành cho vị trí Applied AI Engineer Intern. Viết bằng **Python 3**, không cần cài thêm thư viện. Toàn bộ dữ liệu là dữ liệu giả lập.

## 1. Bài này là gì? (đọc 30 giây)

Có 3 việc nhỏ, giống như làm việc cho một cửa hàng online:

| Bài | Việc cần làm | Nói đơn giản |
|---|---|---|
| **1** | Kiểm tra file đơn hàng và sửa báo cáo doanh thu | Báo cáo cũ cộng sai, mình tính lại cho đúng |
| **2** | Viết chương trình tính tiền khách phải trả (v1) | Có giảm giá và miễn phí giao hàng theo luật |
| **3** | Luật đổi: chỉ một phần hàng được giảm giá (v2) | Sửa chương trình mà không làm hỏng chỗ cũ |

## 2. Có gì trong thư mục này?

```
README.md                  ← file bạn đang đọc
data/                      ← dữ liệu đề bài đưa (orders.csv, report.txt)
bai1/                      ← Bài 1
  process_orders.py          chương trình làm sạch đơn hàng
  clean.csv                  danh sách đơn hợp lệ
  excluded.csv               danh sách đơn bị loại + lý do
  summary.json               tổng doanh thu, doanh thu từng khách
bai2_3/                    ← Bài 2 và 3
  checkout_v1.py             chương trình tính tiền bản 1
  checkout_v2.py             chương trình tính tiền bản 2
  sample_v1.json, sample_v2.json   dữ liệu mẫu của đề
  result_v1.json, result_v2.json   kết quả chạy thật trên dữ liệu mẫu
tests/                     ← kiểm thử tự động
  test_all.py                30 phép thử
  test_results.txt           kết quả chạy thật (tất cả đạt)
```

## 3. Cách chạy (copy–dán là được)

Cần máy có Python 3. Mở terminal tại thư mục này rồi chạy:

```bash
# Bài 1: tạo lại clean.csv, excluded.csv, summary.json
python bai1/process_orders.py data/orders.csv bai1

# Bài 2: tính tiền bản 1
python bai2_3/checkout_v1.py bai2_3/sample_v1.json

# Bài 3: tính tiền bản 2
python bai2_3/checkout_v2.py bai2_3/sample_v2.json

# Chạy toàn bộ kiểm thử (kết quả mong đợi: "Ran 30 tests ... OK")
python -m unittest discover -s tests -v
```

---

## 4. Bài 1 – Sửa báo cáo doanh thu (đọc 2 phút)

**Vấn đề:** Báo cáo cũ nói có 50 dòng và doanh thu 23.300.146 VND. Con số này sai.

**Cách làm (2 câu):** Chương trình đọc từng dòng và bỏ những dòng không nên tính: đơn bị lặp, đơn chưa hoàn thành, đơn thiếu hoặc sai số tiền, đơn dùng tiền tệ lạ. Mỗi dòng bỏ đi đều được ghi lại kèm lý do, phần còn lại đổi hết sang VND (1 USD = 24.300 VND) rồi cộng lại.

**Kết quả:**

| | Số lượng |
|---|---|
| Dòng trong file | 50 |
| Đơn hợp lệ | **20** |
| Dòng bị loại | 30 |
| **Doanh thu đúng** | **10.018.900 VND** |

Lý do bị loại: 22 đơn chưa hoàn thành (hủy, hoàn tiền, đang chờ), 5 đơn bị lặp, 1 đơn thiếu số tiền, 1 đơn số tiền âm, 1 đơn tiền EUR (không hỗ trợ).

**Báo cáo cũ sai ở đâu?**
1. Nó cộng luôn cả đơn đã hủy, đã hoàn tiền, đơn bị lặp và số tiền âm.
2. Nó coi "23 USD" như "23 VND", và "200 EUR" như "200 VND".
3. Nó kết luận "khách mua nhiều nhất thì lãi nhiều nhất". Điều này chưa chắc đúng, vì **lãi = tiền thu về − chi phí**, mà file không có chi phí.

**Khách mua nhiều nhất:** **C02** với 2.480.000 VND (4 đơn).

**Có nên dồn hết ngân sách ưu đãi cho C02 không?** **Chưa thể kết luận.** Chưa biết khách đó có thực sự mang lại lãi không. Muốn quyết định cần thêm: giá vốn từng đơn, phí giao hàng, tiền đã giảm giá, tiền hoàn trả, và việc khách có quay lại mua nữa không.

**Làm sao biết kết quả đúng?**
- 20 đơn hợp lệ + 30 đơn bị loại = 50 dòng, không dòng nào bị mất hay đếm hai lần.
- Cộng doanh thu từng khách ra đúng tổng.
- Mình viết lại phép tính bằng một cách khác (thư viện pandas) và ra đúng cùng kết quả.

---

## 5. Bài 2 – Chương trình tính tiền, bản 1 (đọc 2 phút)

**Luật tính tiền:**
- Tiền hàng trên 460.000 VND: giảm 11%, tối đa 80.000 VND (giảm trên tiền hàng, không giảm trên phí giao).
- Tiền hàng từ 990.000 VND trở lên: miễn phí giao hàng.
- Số liệu nhập vào phải là số nguyên từ 0 đến 1 tỷ. Nếu sai thì báo lỗi `INVALID_INPUT`.

**Cách làm (2 câu):** Chương trình lấy từng đơn trong danh sách, kiểm tra số liệu có hợp lệ không, rồi áp dụng luật giảm giá và miễn phí giao hàng. Nếu một đơn sai thì chỉ đơn đó báo lỗi, các đơn còn lại vẫn được tính bình thường.

**Ví dụ:**

| Tiền hàng | Phí giao | Giảm giá | Phí giao sau miễn | Khách trả |
|---|---|---|---|---|
| 459.999 | 30.000 | 0 (chưa quá 460.000) | 30.000 | 489.999 |
| 600.000 | 30.000 | 66.000 | 30.000 | 564.000 |
| 1.000.000 | 30.000 | 80.000 (chạm mức tối đa) | 0 (được miễn) | 920.000 |

**Những chỗ dễ sai, đã được kiểm tra riêng:**
- Đúng 460.000 thì **không** giảm; 460.001 thì giảm (50.600).
- Đúng 990.000 thì **được** miễn phí giao; 989.999 thì không.
- Giá trị `true/false`, số thập phân (`5.0`), chữ (`"5"`) hay rỗng (`null`) đều bị coi là sai.

---

## 6. Bài 3 – Luật mới: chỉ một phần hàng được giảm giá (đọc 2 phút)

**Thay đổi:** Mỗi đơn có thêm số `eligible` = giá trị hàng **được áp dụng ưu đãi** (có thể nhỏ hơn tổng tiền hàng). Ví dụ giỏ hàng 600.000 nhưng chỉ 500.000 được giảm.

**Cách làm (2 câu):** Mình giữ nguyên bản 1, chỉ sửa hai chỗ: kiểm tra thêm số `eligible` (từ 0 đến tổng tiền hàng) và tính giảm giá theo `eligible` thay vì tổng tiền hàng. Miễn phí giao hàng và số tiền phải trả vẫn dựa trên tổng tiền hàng đầy đủ.

**Ví dụ:** Tiền hàng 600.000, `eligible` = 500.000, phí giao 10.000 → giảm 55.000 (tính trên 500.000), khách trả **555.000**.

**Làm sao biết bản mới không làm hỏng bản cũ?** Khi `eligible` bằng đúng tổng tiền hàng thì bản 2 phải cho kết quả y hệt bản 1. Mình đã so sánh hai bản trên **20.000 đơn ngẫu nhiên** cùng các điểm đặc biệt, kết quả giống hệt nhau. Xem chính xác phần đã đổi bằng lệnh:

```bash
diff bai2_3/checkout_v1.py bai2_3/checkout_v2.py
```

---

## 7. Kết quả kiểm thử

Có 30 phép thử tự động, chia thành 3 nhóm: Bài 1 (thứ tự ưu tiên lý do loại, đổi USD, số liệu thật), Bài 2 (các điểm ranh giới, dữ liệu sai) và Bài 3 (dùng `eligible`, so sánh với bản 1). Kết quả thực tế: **30/30 đạt** (xem `tests/test_results.txt`).

## 8. Giả định và giới hạn (nói thẳng)

- Dòng đầu file là tiêu đề (dòng 1), nên đơn đầu tiên nằm ở dòng 2.
- Đơn bị lặp: giữ dòng xuất hiện đầu tiên, các dòng sau bị loại là `DUPLICATE`.
- Số tiền không phải số nguyên (ví dụ `12.5`): đề không nói rõ, nên mình xếp vào `MISSING_AMOUNT`. Dữ liệu hiện tại không có trường hợp này.
- Mã tiền tệ phải viết đúng chữ hoa (`VND`, `USD`), không tự sửa `usd` hay thêm khoảng trắng.
- Ở Bài 2 và 3, phần tử không có `id` sẽ trả `id = null` kèm lỗi.
- Mình chỉ dùng Python, không dùng Databricks vì dữ liệu nhỏ.
- Mình chưa kiểm tra với dữ liệu thật hay dữ liệu lớn, chỉ dùng dữ liệu giả lập của đề.

## 9. Cách mình dùng AI

Mình dùng AI (Claude) để hỗ trợ dựng khung chương trình và viết các phép thử. Sau đó mình tự đối chiếu từng luật trong đề, chạy kiểm thử và kiểm tra lại Bài 1 bằng một cách tính độc lập. Mình có thể giải thích từng phần bài làm trong buổi trao đổi tiếp theo.
