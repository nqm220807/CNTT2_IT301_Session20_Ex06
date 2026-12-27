"""Danh sách chờ nâng hạng ghế của Vietnam Airlines: xếp ưu tiên theo nhiều tiêu chí bằng một khóa tuple."""

TIERS = ("Bạch kim", "Vàng", "Titan", "Bạc", "Thường")  # thứ tự ưu tiên giảm dần
TIER_RANK = {name: k for k, name in enumerate(TIERS)}    # Bạch kim -> 0, ..., Thường -> 4


def make_waitlist():
    """Có sẵn. Dữ liệu mẫu: list (mã, tên, hạng thẻ, điểm tích lũy, giờ check-in) theo thứ tự đăng ký chờ."""
    return [("VN1001", "An", "Bạc", 52000, "06:40"), ("VN1002", "Bình", "Vàng", 88000, "06:55"),
            ("VN1003", "Chi", "Bạch kim", 150000, "07:20"), ("VN1004", "Dũng", "Vàng", 88000, "06:30"),
            ("VN1005", "Giang", "Titan", 61000, "06:10"), ("VN1006", "Hà", "Thường", 0, "06:05"),
            ("VN1007", "Khánh", "Vàng", 120000, "07:05")]


def check_tier(text):
    """Chuẩn hóa hạng thẻ (không phân biệt hoa thường, bỏ khoảng trắng thừa); trả tên đúng trong TIERS."""
    normalized = " ".join(str(text).split()).lower()
    for tier in TIERS:
        if tier.lower() == normalized:
            return tier
    raise ValueError("Hạng thẻ phải là một trong: Bạch kim, Vàng, Titan, Bạc, Thường")


def add_passenger(waitlist, code, name, tier_text, points_text, time_text):
    """Thêm hành khách vào cuối danh sách chờ; trả mã. Kiểm tra theo thứ tự: mã, trùng mã, tên, hạng, điểm, giờ."""
    clean_code = str(code).strip().upper()
    digits_part = clean_code[2:]
    if len(clean_code) != 6 or clean_code[:2] != "VN" or not (digits_part.isascii() and digits_part.isdigit()):
        raise ValueError("Mã hành khách phải có dạng VN và 4 chữ số")

    for passenger in waitlist:
        if passenger[0] == clean_code:
            raise ValueError(f"Hành khách đã trong danh sách chờ: {clean_code}")

    clean_name = str(name).strip()
    if not clean_name:
        raise ValueError("Tên hành khách không được để trống")

    canonical_tier = check_tier(tier_text)

    raw_points = str(points_text).strip()
    if not raw_points or not (raw_points.isascii() and raw_points.isdigit()):
        raise ValueError("Điểm tích lũy phải là số nguyên từ 0 đến 10000000")
    points = int(raw_points)
    if not 0 <= points <= 10000000:
        raise ValueError("Điểm tích lũy phải là số nguyên từ 0 đến 10000000")

    clean_time = str(time_text).strip()
    if len(clean_time) != 5 or clean_time[2] != ":":
        raise ValueError("Giờ check-in phải có dạng HH:MM")
    hour_str, minute_str = clean_time[:2], clean_time[3:]
    if not (hour_str.isascii() and hour_str.isdigit() and minute_str.isascii() and minute_str.isdigit()):
        raise ValueError("Giờ check-in phải có dạng HH:MM")
    hour, minute = int(hour_str), int(minute_str)
    if not (0 <= hour <= 23 and 0 <= minute <= 59):
        raise ValueError("Giờ check-in phải có dạng HH:MM")

    waitlist.append((clean_code, clean_name, canonical_tier, points, clean_time))
    return clean_code


def priority_list(waitlist):
    """List MỚI theo thứ tự ưu tiên: hạng thẻ cao trước, điểm cao trước, check-in sớm trước, mã nhỏ trước.

    Một lần sorted với khóa tuple; hạng thẻ so bằng TIER_RANK, không so chuỗi tên hạng; không sửa waitlist.
    """
    # Tra hạng qua dict TIER_RANK trong O(1); đổi dấu điểm (-p[3]) để xếp giảm dần
    return sorted(waitlist, key=lambda p: (TIER_RANK[p[2]], -p[3], p[4], p[0]))


def upgrade(waitlist, seats_text):
    """Cấp k ghế hạng Thương gia cho k người đầu danh sách ưu tiên: xóa họ khỏi waitlist, trả list người được cấp."""
    if not waitlist:
        raise ValueError("Danh sách chờ đang trống")

    raw_seats = str(seats_text).strip()
    if not raw_seats or not (raw_seats.isascii() and raw_seats.isdigit()):
        raise ValueError(f"Số ghế phải từ 1 đến {len(waitlist)}")
    count = int(raw_seats)
    if not 1 <= count <= len(waitlist):
        raise ValueError(f"Số ghế phải từ 1 đến {len(waitlist)}")

    selected = priority_list(waitlist)[:count]
    # Dùng set mã được nâng hạng để lọc người còn lại trong O(n) và giữ đúng thứ tự đăng ký
    selected_codes = {p[0] for p in selected}
    waitlist[:] = [p for p in waitlist if p[0] not in selected_codes]
    return selected
