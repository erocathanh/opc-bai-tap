#!/usr/bin/env python3
"""Quét cụm từ cấm trong bản nháp tư vấn bán hàng minh bạch.

Chỉ dùng thư viện chuẩn Python 3. Không gọi mạng, không ghi tệp.
Mã thoát: 0 khi sạch (hoặc --tu-kiem đạt), 1 khi có chỗ trúng (hoặc --tu-kiem hỏng), 2 khi lỗi đọc tệp.
"""

import argparse
import re
import sys
import unicodedata
from typing import List, Optional, Pattern, Tuple


def chuan_hoa(van_ban: str) -> str:
    """Chuẩn hoá Unicode NFC để khớp ổn định dấu tiếng Việt."""
    return unicodedata.normalize("NFC", van_ban)


# Mỗi mục gồm: (mã quy tắc, biểu thức chính quy, mô tả lý do)
DANH_SACH_CAM: List[Tuple[str, str, str]] = [
    ("dem_nguoc", r"đếm\s+ngược", "Cấm dùng đồng hồ đếm ngược"),
    ("countdown", r"(?<!\w)countdown(?!\w)", "Cấm dùng đồng hồ đếm ngược (countdown)"),
    ("con_may_suat", r"còn\s+mấy\s+suất", "Cấm dùng câu «còn mấy suất»"),
    (
        "con_n_suat",
        r"còn\s+(?:đúng\s+|duy\s+nhất\s+)?\d+\s*(?:suất|chỗ|slot)",
        "Cấm biến thể «còn N suất/chỗ»",
    ),
    (
        "sap_het_cho",
        r"sắp\s+hết\s+(?:chỗ|suất|slot)",
        "Cấm câu «sắp hết chỗ/suất»",
    ),
    ("mai_gia", r"mai\s+giá(?!\s+trị)", "Cấm doạ «mai giá khác»"),
    ("gia_sap_tang", r"giá\s+sắp\s+tăng", "Cấm doạ «giá sắp tăng»"),
    (
        "chi_hom_nay",
        r"chỉ\s+(?:trong\s+|áp\s+dụng\s+)?hôm\s+nay",
        "Cấm ép mua «chỉ hôm nay»",
    ),
    (
        "nhac_cong_tra_on",
        r"(?:tôi|mình)\s+đã\s+tặng.{0,25}(?:nên\s+bạn|bạn\s+nên|bạn\s+hãy)",
        "Cấm nhắc công quà tặng để ép đáp lại",
    ),
    (
        "ep_hai_goi_mua",
        r"chỉ\s+còn\s+(?:đúng\s+)?(?:2|hai)\s+(?:gói|lựa\s+chọn|phương\s+án)\s+để\s+(?:mua|chọn\s+mua)",
        "Cấm ép chọn một trong hai gói mua làm mất quyền từ chối",
    ),
    ("tu_sai_doi_tuong_1", r"(?<!\w)tiệm(?!\w)", "Từ sai nhóm khách hàng mục tiêu"),
    ("tu_sai_doi_tuong_2", r"(?<!\w)shops?(?!\w)", "Từ sai nhóm khách hàng mục tiêu"),
]


def bien_dich_quy_tac() -> List[Tuple[str, Pattern[str], str]]:
    """Biên dịch danh sách biểu thức chính quy không phân biệt hoa thường."""
    ket_qua: List[Tuple[str, Pattern[str], str]] = []
    for ma, bieu_thuc, mo_ta in DANH_SACH_CAM:
        mau = re.compile(chuan_hoa(bieu_thuc), re.IGNORECASE | re.UNICODE)
        ket_qua.append((ma, mau, mo_ta))
    return ket_qua


def quet_van_ban(van_ban: str) -> List[Tuple[int, str, str, str]]:
    """Quét từng dòng văn bản và trả về danh sách (số_dòng, mã, cụm_trúng, mô_tả)."""
    quy_tac = bien_dich_quy_tac()
    danh_sach_trung: List[Tuple[int, str, str, str]] = []
    for so_dong, dong in enumerate(van_ban.splitlines(), start=1):
        dong_chuan = chuan_hoa(dong)
        for ma, mau, mo_ta in quy_tac:
            for khop in mau.finditer(dong_chuan):
                danh_sach_trung.append((so_dong, ma, khop.group(0), mo_ta))
    return danh_sach_trung


def chay_tu_kiem() -> int:
    """Chạy tự kiểm nội bộ với một mẫu bẩn (>= 3 chỗ trúng) và một mẫu sạch (0 chỗ trúng)."""
    mau_ban = (
        "Chào bạn, trang đăng ký đang bật đồng hồ đếm ngược.\n"
        "Đợt này chỉ còn 3 suất ưu đãi và sắp hết chỗ rồi.\n"
        "Giá sắp tăng ngay sau tối nay, ưu đãi chỉ hôm nay.\n"
    )
    mau_sach = (
        "Mình gửi bạn tài liệu rà soát quy trình để dùng ngay cho dự án tuần này.\n"
        "Tài liệu miễn phí hoàn toàn, bạn giữ dùng bình thường kể cả khi chưa cần thuê dịch vụ.\n"
        "Đợt tiếp nhận dự án tới mở vào thứ Năm tuần sau theo lịch đã chốt.\n"
        "Nếu lịch của bạn lúc này chưa phù hợp, bạn cứ nói chưa, không sao cả.\n"
    )

    trung_ban = quet_van_ban(mau_ban)
    trung_sach = quet_van_ban(mau_sach)

    if len(trung_ban) >= 3 and len(trung_sach) == 0:
        print("TU-KIEM-OK")
        return 0

    print("TU-KIEM-HONG")
    print(f"Chi tiết: mẫu bẩn bắt được {len(trung_ban)} cụm (cần >= 3), mẫu sạch bắt được {len(trung_sach)} cụm (cần 0).")
    return 1


def doc_dau_vao(duong_dan: Optional[str]) -> Tuple[Optional[str], Optional[str]]:
    """Đọc nội dung từ tệp hoặc stdin. Trả về (nội_dung, lỗi)."""
    if duong_dan is None or duong_dan == "-":
        return sys.stdin.read(), None
    try:
        with open(duong_dan, "r", encoding="utf-8") as tep:
            return tep.read(), None
    except OSError as loi:
        return None, f"Không đọc được tệp «{duong_dan}»: {loi}"


def main(argv: Optional[List[str]] = None) -> int:
    bo_phan_tich = argparse.ArgumentParser(
        description="Quét cụm từ cấm trong bản nháp tư vấn bán hàng minh bạch."
    )
    bo_phan_tich.add_argument(
        "tep",
        nargs="?",
        default=None,
        help="Đường dẫn tệp văn bản cần kiểm (bỏ trống hoặc ghi '-' để đọc từ stdin).",
    )
    bo_phan_tich.add_argument(
        "--tu-kiem",
        action="store_true",
        help="Chạy tự kiểm với một mẫu bẩn và một mẫu sạch.",
    )
    tham_so = bo_phan_tich.parse_args(argv)

    if tham_so.tu_kiem:
        return chay_tu_kiem()

    noi_dung, loi = doc_dau_vao(tham_so.tep)
    if loi is not None or noi_dung is None:
        print(loi or "Lỗi đọc đầu vào.", file=sys.stderr)
        return 2

    ket_qua = quet_van_ban(noi_dung)
    if ket_qua:
        for so_dong, ma, cum_trung, mo_ta in ket_qua:
            print(f"Dòng {so_dong}: [{ma}] «{cum_trung}» — {mo_ta}")
        print(
            f"Tổng: {len(ket_qua)} chỗ trúng. "
            "(Mở đọc lại ngữ cảnh để phân biệt câu vi phạm với câu phủ định.)"
        )
        return 1

    print("SẠCH: 0 chỗ trúng.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
