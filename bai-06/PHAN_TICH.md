# Phân tích và thiết kế: danh sách chờ nâng hạng Vietnam Airlines

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| **1. Xem danh sách ưu tiên** | Không cần nhập thêm | In danh sách đã xếp trên bản mới (không sửa `waitlist`) bằng `show_rows`: `<stt>. <mã> <tên> \| <hạng> \| <điểm> điểm \| <giờ>` | **Bẫy 1**: hạng thẻ xếp theo `TIER_RANK` (`Bạch kim → Vàng → Titan → Bạc → Thường`).<br>**Bẫy 2 (bằng nhiều tầng)**: cùng hạng, cùng điểm → check-in sớm trước (`06:30` trước `06:55`); cùng giờ → mã nhỏ trước.<br>**Bẫy 4 (rỗng)**: `Danh sách chờ đang trống`.<br>**Bẫy 5**: 30.000 khách xếp xong trong `< 2s`. |
| **2. Thêm hành khách chờ** | `code` (`str`: `VN` + 4 chữ số), `name` (`str`), `tier_text` (`str`: 1 trong 5 hạng, bỏ khoảng trắng thừa & không phân biệt hoa thường), `points_text` (`str`: `0..10000000`), `time_text` (`str`: `HH:MM`) | Thêm tuple chuẩn hóa vào cuối `waitlist`, in `Đã thêm <MÃ>` | Kiểm tra đúng thứ tự 6 bước:<br>1. `Lỗi: Mã hành khách phải có dạng VN và 4 chữ số`<br>2. `Lỗi: Hành khách đã trong danh sách chờ: <MÃ>`<br>3. `Lỗi: Tên hành khách không được để trống`<br>4. `Lỗi: Hạng thẻ phải là một trong: Bạch kim, Vàng, Titan, Bạc, Thường`<br>5. `Lỗi: Điểm tích lũy phải là số nguyên từ 0 đến 10000000`<br>6. `Lỗi: Giờ check-in phải có dạng HH:MM` |
| **3. Cấp ghế Thương gia** | `seats_text` (`str`: số nguyên `1..len(waitlist)`) | Xóa `k` người đầu danh sách ưu tiên khỏi `waitlist` (người còn lại giữ nguyên thứ tự đăng ký), in `Được nâng hạng:`, liệt kê `k` người, rồi `Còn <n> hành khách chờ` | **Bẫy 4**: danh sách trống → `Lỗi: Danh sách chờ đang trống`; `k <= 0`, `k > n`, chữ hoặc rỗng → `Lỗi: Số ghế phải từ 1 đến <n>`. |
| **4. Thoát** | `choice = "4"` (`str`) | `Tạm biệt!` và kết thúc chương trình | — |
| **Menu chính sai** | `choice` ngoài `"1"`..`"4"` (`str`) | — | `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.` (quay lại menu chính, không dừng chương trình). |

## 2. Luồng chương trình

```text
Khởi tạo:
    waitlist ← make_waitlist()    // 7 hành khách mẫu theo thứ tự đăng ký chờ

Lặp vô hạn (while True):
    1. Gọi show_menu() để in menu chính 1..4.
    2. Đọc choice ← input("Chọn chức năng (1-4): ").strip()
       (Nếu gặp EOF thì thoát vòng lặp).
    3. Trong khối try:
        - Nếu choice == "1":
            Nếu waitlist rỗng: in "Danh sách chờ đang trống"
            Ngược lại: gọi show_rows(priority_list(waitlist))

        - Nếu choice == "2":
            Đọc code, name, tier_text, points_text, time_text
            new_code ← add_passenger(waitlist, code, name, tier_text, points_text, time_text)
            In "Đã thêm <new_code>"

        - Nếu choice == "3":
            seats_text ← input("Số ghế trống: ")
            upgraded ← upgrade(waitlist, seats_text)
            In "Được nâng hạng:"
            Gọi show_rows(upgraded)
            In "Còn <len(waitlist)> hành khách chờ"

        - Nếu choice == "4":
            In "Tạm biệt!"
            Thoát vòng lặp (break)

        - Ngược lại:
            In "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4."

    4. Khối except ValueError as error:
        In "Lỗi: <error>" và tiếp tục vòng lặp.
```

## 3. Khóa tuple, chạy tay

Mỗi hành khách là tuple `p = (mã [0], tên [1], hạng thẻ [2], điểm [3], giờ check-in [4])`.

Khóa tuple dùng trong một lần `sorted(waitlist, key=...)` duy nhất:

```python
key = lambda p: (TIER_RANK[p[2]], -p[3], p[4], p[0])
```

- **Phần 1 — `TIER_RANK[p[2]]` (tăng dần):** `Bạch kim → 0`, `Vàng → 1`, `Titan → 2`, `Bạc → 3`, `Thường → 4`. Số nhỏ hơn được ưu tiên trước.
- **Phần 2 — `-p[3]` (đổi dấu để điểm giảm dần):** cùng hạng thẻ, điểm cao hơn cho số âm nhỏ hơn (ví dụ `-120000 < -88000`) nên đứng trước.
- **Phần 3 — `p[4]` (tăng dần):** cùng hạng và cùng điểm, chuỗi `"HH:MM"` định dạng cố định 2 chữ số nên so chuỗi trực tiếp cho giờ sớm hơn đứng trước (`"06:30" < "06:55"`).
- **Phần 4 — `p[0]` (tăng dần):** bằng cả ba tiêu chí trên thì mã hành khách nhỏ hơn đứng trước (`"VN1004" < "VN1008"`).

Python so sánh hai tuple từ trái sang phải từng phần tử; chỉ xét thành phần tiếp theo khi thành phần trước bằng nhau.

**Chạy tay trên 7 hành khách mẫu:**

| Hành khách | Thông tin `(mã, tên, hạng, điểm, giờ)` | Khóa `(TIER_RANK, -điểm, giờ, mã)` | Hạng sau khi xếp |
|---|---|---|---|
| `VN1001` | `("VN1001", "An", "Bạc", 52000, "06:40")` | `(3, -52000, "06:40", "VN1001")` | **6** |
| `VN1002` | `("VN1002", "Bình", "Vàng", 88000, "06:55")` | `(1, -88000, "06:55", "VN1002")` | **4** |
| `VN1003` | `("VN1003", "Chi", "Bạch kim", 150000, "07:20")` | `(0, -150000, "07:20", "VN1003")` | **1** |
| `VN1004` | `("VN1004", "Dũng", "Vàng", 88000, "06:30")` | `(1, -88000, "06:30", "VN1004")` | **3** |
| `VN1005` | `("VN1005", "Giang", "Titan", 61000, "06:10")` | `(2, -61000, "06:10", "VN1005")` | **5** |
| `VN1006` | `("VN1006", "Hà", "Thường", 0, "06:05")` | `(4, 0, "06:05", "VN1006")` | **7** |
| `VN1007` | `("VN1007", "Khánh", "Vàng", 120000, "07:05")` | `(1, -120000, "07:05", "VN1007")` | **2** |

**Thứ tự ưu tiên đúng:** `VN1003 (Bạch kim) → VN1007 (Vàng 120k) → VN1004 (Vàng 88k, 06:30) → VN1002 (Vàng 88k, 06:55) → VN1005 (Titan) → VN1001 (Bạc) → VN1006 (Thường)`.

## 4. Hai cách làm sai và kết quả sai

1. **Cách sai 1 — So sánh tên hạng thẻ như chuỗi (không dùng `TIER_RANK`):**
   - Theo thứ tự mã Unicode tăng dần: `"Bạc" < "Bạch kim" < "Thường" < "Titan" < "Vàng"` (vì `"Bạc"` ngắn hơn `"Bạch kim"`, `'h' < 'i'` nên `"Thường" < "Titan"`, và `'V'` đứng cuối bảng chữ cái).
   - Kết quả sai cụ thể trên 7 khách mẫu:
     **`VN1001 (Bạc) → VN1003 (Bạch kim) → VN1006 (Thường) → VN1005 (Titan) → VN1007 / VN1004 / VN1002 (Vàng)`** — khách hạng Bạc vượt lên trên Bạch kim, khách Thường vượt lên trên cả Titan và Vàng!
2. **Cách sai 2 — Dùng khóa `(hạng, điểm, giờ)` kèm `reverse=True`:**
   - Tham số `reverse=True` đảo chiều **mọi thành phần** trong tuple:
     - Nếu `hạng` là `TIER_RANK` (`0..4`), `reverse=True` đảo ngược hoàn toàn thứ tự hạng thành **`VN1006 (Thường) → VN1001 (Bạc) → VN1005 (Titan) → VN1007 → VN1002 → VN1004 (Vàng) → VN1003 (Bạch kim)`** (hạng thấp nhất lên đầu!).
     - Kể cả nếu gán số lớn cho hạng cao (`Bạch kim=4..Thường=0`) rồi dùng `reverse=True`, **giờ check-in vẫn bị đảo ngược**: với hai khách cùng Vàng và cùng 88.000 điểm, **`VN1002 (06:55)` sẽ bị xếp trước `VN1004 (06:30)`** (người check-in muộn hơn lại được nâng hạng trước người đến sớm!).

## 5. Big-O

Gọi $n = \text{len}(waitlist)$ là số hành khách trong danh sách chờ:

- **Vì sao tra `TIER_RANK[p[2]]` là $O(1)$?**
  - `TIER_RANK` là bảng băm (`dict`) của Python có đúng 5 khóa cố định (`"Bạch kim"`..`"Thường"`). Phép băm khóa và truy cập ô bảng băm tốn thời gian hằng số **$O(1)$** (không phụ thuộc vào $n$).
- **`priority_list(waitlist)`:**
  - **Thời gian:** **$O(n \log n)$** — tính khóa cho $n$ hành khách tốn $O(n)$ (mỗi khóa tra `TIER_RANK` trong $O(1)$), và `sorted()` (Timsort) tốn $O(n \log n)$. Với $n = 30{,}000$, chạy xong trong vài chục mili-giây (< 2 giây).
  - **Bộ nhớ phụ:** **$O(n)$** cho list mới trả về và mảng phụ của `sorted()`.
- **`upgrade(waitlist, seats_text)`:**
  - **Thời gian:** **$O(n \log n)$** — gọi `priority_list(waitlist)` tốn $O(n \log n)$, tạo tập `selected_codes` (dùng `set`) tốn $O(k)$, lọc giữ lại người chưa được cấp bằng `p[0] not in selected_codes` ($O(1)$ mỗi lần tra `set`) tốn $O(n)$ → tổng **$O(n \log n + n) = O(n \log n)$** (nếu không dùng `set` mà kiểm tra trong `list` sẽ tốn $O(n \cdot k)$).
  - **Bộ nhớ phụ:** **$O(n)$** cho danh sách ưu tiên, `selected_codes` và list lọc tạm.
