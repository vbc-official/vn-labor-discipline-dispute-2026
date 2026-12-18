#!/usr/bin/env python3
"""Công cụ thẩm định 7 chốt chặn pháp lý trước khi xử lý kỷ luật sa thải hoặc chấm dứt HĐLĐ.

Tuân thủ Bộ luật Lao động 2019 (Luật số 45/2019/QH14) và Nghị định 145/2020/NĐ-CP.
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict, dataclass
from datetime import date, timedelta
from pathlib import Path
from typing import Any


@dataclass
class CheckResult:
    """Kết quả kiểm tra một chốt chặn pháp lý."""

    ma_chot_chan: str
    ten_chot_chan: str
    can_cu_phap_ly: str
    ket_qua: str  # "DAT" | "KHONG_DAT" | "CANH_BAO"
    chi_tiet: str


def parse_iso_date(value: str | None) -> date | None:
    """Chuyển chuỗi YYYY-MM-DD sang đối tượng date."""
    if not value:
        return None
    return date.fromisoformat(value)


def add_months(start: date, months: int) -> date:
    """Cộng số tháng dương lịch vào ngày ban đầu."""
    year = start.year + (start.month - 1 + months) // 12
    month = (start.month - 1 + months) % 12 + 1
    # Giới hạn ngày cuối tháng nếu tháng đích ngắn hơn
    days_in_month = [
        31,
        29 if (year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)) else 28,
        31,
        30,
        31,
        30,
        31,
        31,
        30,
        31,
        30,
        31,
    ][month - 1]
    return date(year, month, min(start.day, days_in_month))


def count_working_days(start: date, end: date) -> int:
    """Đếm số ngày làm việc (Thứ 2 đến Thứ 6) giữa hai mốc ngày (không tính ngày đầu)."""
    if end <= start:
        return 0
    days = 0
    cur = start + timedelta(days=1)
    while cur <= end:
        if cur.weekday() < 5:
            days += 1
        cur += timedelta(days=1)
    return days


def check_statute_of_limitations(case: dict[str, Any]) -> CheckResult:
    """Chốt chặn 1: Thời hiệu xử lý kỷ luật lao động (Điều 123 BLLĐ 2019)."""
    proc = case.get("discipline_procedure", {})
    action_type = case.get("action_type", "sa_thai")
    if action_type != "sa_thai":
        return CheckResult(
            ma_chot_chan="CC01_THOI_HIEU",
            ten_chot_chan="Thời hiệu xử lý kỷ luật lao động",
            can_cu_phap_ly="Điều 123 Bộ luật Lao động 2019",
            ket_qua="DAT",
            chi_tiet="Không áp dụng thời hiệu kỷ luật do hình thức là đơn phương chấm dứt HĐLĐ.",
        )

    violation_date = parse_iso_date(proc.get("violation_date"))
    meeting_date = parse_iso_date(proc.get("meeting_date")) or parse_iso_date(
        case.get("employee", {}).get("termination_date")
    )
    if not violation_date or not meeting_date:
        return CheckResult(
            ma_chot_chan="CC01_THOI_HIEU",
            ten_chot_chan="Thời hiệu xử lý kỷ luật lao động",
            can_cu_phap_ly="Điều 123 Bộ luật Lao động 2019",
            ket_qua="KHONG_DAT",
            chi_tiet="Thiếu ngày xảy ra hành vi vi phạm hoặc ngày họp xử lý kỷ luật.",
        )

    is_special = bool(proc.get("is_financial_asset_or_secret_violation", False))
    months_limit = 12 if is_special else 6
    base_deadline = add_months(violation_date, months_limit)
    excluded_days = int(proc.get("suspension_days_excluded", 0) or 0)
    effective_deadline = base_deadline + timedelta(days=min(excluded_days, 60))

    if meeting_date <= effective_deadline:
        return CheckResult(
            ma_chot_chan="CC01_THOI_HIEU",
            ten_chot_chan="Thời hiệu xử lý kỷ luật lao động",
            can_cu_phap_ly="Điều 123 Bộ luật Lao động 2019",
            ket_qua="DAT",
            chi_tiet=(
                f"Còn thời hiệu ({months_limit} tháng): ngày họp {meeting_date.isoformat()} "
                f"<= hạn cuối {effective_deadline.isoformat()}."
            ),
        )
    return CheckResult(
        ma_chot_chan="CC01_THOI_HIEU",
        ten_chot_chan="Thời hiệu xử lý kỷ luật lao động",
        can_cu_phap_ly="Điều 123 Bộ luật Lao động 2019",
        ket_qua="KHONG_DAT",
        chi_tiet=(
            f"Hết thời hiệu ({months_limit} tháng): ngày họp {meeting_date.isoformat()} "
            f"> hạn cuối {effective_deadline.isoformat()}."
        ),
    )


def check_protected_employee(case: dict[str, Any]) -> CheckResult:
    """Chốt chặn 2: Đối tượng được bảo vệ / thời gian chưa được xử lý (K4 Đ122, K3 Đ37, Đ137)."""
    emp = case.get("employee", {})
    reasons: list[str] = []
    if emp.get("is_pregnant"):
        reasons.append("đang mang thai")
    if emp.get("is_maternity_leave"):
        reasons.append("đang nghỉ thai sản")
    if emp.get("is_nursing_child_under_12m"):
        reasons.append("đang nuôi con dưới 12 tháng tuổi")
    if emp.get("is_on_sick_leave"):
        reasons.append("đang nghỉ ốm đau/điều dưỡng")
    if emp.get("is_detained_or_under_investigation"):
        reasons.append("đang bị tạm giữ/tạm giam hoặc chờ kết luận điều tra")

    if reasons:
        return CheckResult(
            ma_chot_chan="CC02_DOI_TUONG_BAO_VE",
            ten_chot_chan="Đối tượng được bảo vệ / tạm hoãn xử lý",
            can_cu_phap_ly="Khoản 4 Điều 122, Khoản 3 Điều 37, Điều 137 BLLĐ 2019",
            ket_qua="KHONG_DAT",
            chi_tiet="Không được xử lý kỷ luật hoặc đơn phương chấm dứt vì NLĐ " + ", ".join(reasons) + ".",
        )
    return CheckResult(
        ma_chot_chan="CC02_DOI_TUONG_BAO_VE",
        ten_chot_chan="Đối tượng được bảo vệ / tạm hoãn xử lý",
        can_cu_phap_ly="Khoản 4 Điều 122, Khoản 3 Điều 37, Điều 137 BLLĐ 2019",
        ket_qua="DAT",
        chi_tiet="Người lao động không thuộc nhóm đang bị cấm xử lý kỷ luật hoặc cấm đơn phương chấm dứt.",
    )


def check_internal_labor_rules(case: dict[str, Any]) -> CheckResult:
    """Chốt chặn 3: Nội quy lao động hợp lệ và đã đăng ký (Điều 118, 119, 125 BLLĐ 2019)."""
    employer = case.get("employer", {})
    total_emp = int(employer.get("total_employees", 0) or 0)
    has_registered = bool(employer.get("has_registered_internal_rules", False))
    specified = bool(employer.get("violation_specified_in_rules", False))
    action_type = case.get("action_type", "sa_thai")

    if action_type != "sa_thai":
        return CheckResult(
            ma_chot_chan="CC03_NOI_QUY_LAO_DONG",
            ten_chot_chan="Nội quy lao động đã đăng ký",
            can_cu_phap_ly="Điều 118, Điều 119 Bộ luật Lao động 2019",
            ket_qua="DAT",
            chi_tiet="Hình thức đơn phương chấm dứt HĐLĐ không bắt buộc căn cứ Nội quy lao động.",
        )

    if total_emp >= 10 and not has_registered:
        return CheckResult(
            ma_chot_chan="CC03_NOI_QUY_LAO_DONG",
            ten_chot_chan="Nội quy lao động đã đăng ký",
            can_cu_phap_ly="Điều 118, Điều 119 Bộ luật Lao động 2019",
            ket_qua="KHONG_DAT",
            chi_tiet=f"Doanh nghiệp có {total_emp} NLĐ (>= 10) nhưng chưa đăng ký Nội quy lao động.",
        )

    if not specified:
        return CheckResult(
            ma_chot_chan="CC03_NOI_QUY_LAO_DONG",
            ten_chot_chan="Nội quy lao động đã đăng ký",
            can_cu_phap_ly="Điều 118, Điều 125 Bộ luật Lao động 2019",
            ket_qua="KHONG_DAT",
            chi_tiet="Hành vi vi phạm chưa được quy định cụ thể trong Nội quy lao động.",
        )

    reg_no = employer.get("internal_rules_reg_number", "Không rõ")
    return CheckResult(
        ma_chot_chan="CC03_NOI_QUY_LAO_DONG",
        ten_chot_chan="Nội quy lao động đã đăng ký",
        can_cu_phap_ly="Điều 118, Điều 119, Điều 125 BLLĐ 2019",
        ket_qua="DAT",
        chi_tiet=f"Nội quy lao động đã đăng ký (số {reg_no}) và có quy định hành vi sa thải.",
    )


def check_meeting_notice(case: dict[str, Any]) -> CheckResult:
    """Chốt chặn 4: Thông báo họp xử lý kỷ luật >= 5 ngày làm việc (Điều 70 NĐ 145/2020/NĐ-CP)."""
    if case.get("action_type", "sa_thai") != "sa_thai":
        return CheckResult(
            ma_chot_chan="CC04_THONG_BAO_HOP_5_NGAY",
            ten_chot_chan="Thông báo họp kỷ luật trước >= 05 ngày làm việc",
            can_cu_phap_ly="Điều 70 Nghị định 145/2020/NĐ-CP",
            ket_qua="DAT",
            chi_tiet="Không bắt buộc họp xử lý kỷ luật đối với đơn phương chấm dứt HĐLĐ.",
        )

    proc = case.get("discipline_procedure", {})
    sent = parse_iso_date(proc.get("meeting_notice_sent_date"))
    meeting = parse_iso_date(proc.get("meeting_date"))
    if not sent or not meeting:
        return CheckResult(
            ma_chot_chan="CC04_THONG_BAO_HOP_5_NGAY",
            ten_chot_chan="Thông báo họp kỷ luật trước >= 05 ngày làm việc",
            can_cu_phap_ly="Điều 70 Nghị định 145/2020/NĐ-CP",
            ket_qua="KHONG_DAT",
            chi_tiet="Thiếu ngày gửi thông báo họp hoặc ngày họp xử lý kỷ luật.",
        )

    working_days = count_working_days(sent, meeting)
    if working_days >= 5:
        return CheckResult(
            ma_chot_chan="CC04_THONG_BAO_HOP_5_NGAY",
            ten_chot_chan="Thông báo họp kỷ luật trước >= 05 ngày làm việc",
            can_cu_phap_ly="Điều 70 Nghị định 145/2020/NĐ-CP",
            ket_qua="DAT",
            chi_tiet=f"Đã thông báo trước {working_days} ngày làm việc (>= 05 ngày làm việc).",
        )
    return CheckResult(
        ma_chot_chan="CC04_THONG_BAO_HOP_5_NGAY",
        ten_chot_chan="Thông báo họp kỷ luật trước >= 05 ngày làm việc",
        can_cu_phap_ly="Điều 70 Nghị định 145/2020/NĐ-CP",
        ket_qua="KHONG_DAT",
        chi_tiet=f"Chỉ thông báo trước {working_days} ngày làm việc (< 05 ngày làm việc theo luật định).",
    )


def check_union_participation(case: dict[str, Any]) -> CheckResult:
    """Chốt chặn 5: Sự tham gia của tổ chức đại diện NLĐ tại cơ sở (Điểm b K1 Điều 122 BLLĐ 2019)."""
    if case.get("action_type", "sa_thai") != "sa_thai":
        return CheckResult(
            ma_chot_chan="CC05_CONG_DOAN_THAM_GIA",
            ten_chot_chan="Tham gia của tổ chức đại diện NLĐ tại cơ sở",
            can_cu_phap_ly="Điểm b khoản 1 Điều 122 BLLĐ 2019",
            ket_qua="DAT",
            chi_tiet="Không bắt buộc thành phần Công đoàn họp kỷ luật với đơn phương chấm dứt HĐLĐ.",
        )

    emp = case.get("employee", {})
    proc = case.get("discipline_procedure", {})
    is_member = bool(emp.get("is_union_member", True))
    invited = bool(proc.get("union_invited", False))
    attended = bool(proc.get("union_attended", False))

    if not is_member:
        return CheckResult(
            ma_chot_chan="CC05_CONG_DOAN_THAM_GIA",
            ten_chot_chan="Tham gia của tổ chức đại diện NLĐ tại cơ sở",
            can_cu_phap_ly="Điểm b khoản 1 Điều 122 BLLĐ 2019",
            ket_qua="CANH_BAO",
            chi_tiet="NLĐ không phải đoàn viên; vẫn cần kiểm tra quy chế đối thoại và đại diện tập thể tại cơ sở.",
        )

    if invited and attended:
        return CheckResult(
            ma_chot_chan="CC05_CONG_DOAN_THAM_GIA",
            ten_chot_chan="Tham gia của tổ chức đại diện NLĐ tại cơ sở",
            can_cu_phap_ly="Điểm b khoản 1 Điều 122 BLLĐ 2019; Điều 70 NĐ 145/2020/NĐ-CP",
            ket_qua="DAT",
            chi_tiet="Tổ chức đại diện NLĐ tại cơ sở đã được mời hợp lệ và tham dự cuộc họp.",
        )
    if invited and not attended:
        return CheckResult(
            ma_chot_chan="CC05_CONG_DOAN_THAM_GIA",
            ten_chot_chan="Tham gia của tổ chức đại diện NLĐ tại cơ sở",
            can_cu_phap_ly="Khoản 2 Điều 70 Nghị định 145/2020/NĐ-CP",
            ket_qua="CANH_BAO",
            chi_tiet="Đã mời Công đoàn nhưng vắng mặt; cần lưu bằng chứng giao nhận thông báo >= 05 ngày làm việc.",
        )
    return CheckResult(
        ma_chot_chan="CC05_CONG_DOAN_THAM_GIA",
        ten_chot_chan="Tham gia của tổ chức đại diện NLĐ tại cơ sở",
        can_cu_phap_ly="Điểm b khoản 1 Điều 122 BLLĐ 2019",
        ket_qua="KHONG_DAT",
        chi_tiet="Chưa mời tổ chức đại diện NLĐ tại cơ sở tham gia cuộc họp xử lý kỷ luật.",
    )


def check_burden_of_proof(case: dict[str, Any]) -> CheckResult:
    """Chốt chặn 6: Nghĩa vụ chứng minh lỗi và quyền tự bào chữa (Điểm a, c K1 Điều 122 BLLĐ 2019)."""
    proc = case.get("discipline_procedure", {})
    evidence = proc.get("evidence_items", [])
    present_or_notified = bool(proc.get("employee_present_or_notified", False))
    defense_guaranteed = bool(proc.get("defense_right_guaranteed", False))

    missing: list[str] = []
    if not evidence:
        missing.append("chưa có danh mục chứng cứ chứng minh lỗi")
    if not present_or_notified:
        missing.append("NLĐ chưa được triệu tập/thông báo hợp lệ")
    if not defense_guaranteed:
        missing.append("chưa bảo đảm quyền tự bào chữa hoặc nhờ luật sư/đại diện")

    if missing:
        return CheckResult(
            ma_chot_chan="CC06_CHUNG_MINH_LOI",
            ten_chot_chan="Nghĩa vụ chứng minh lỗi và quyền bào chữa",
            can_cu_phap_ly="Điểm a, c khoản 1 Điều 122 BLLĐ 2019",
            ket_qua="KHONG_DAT",
            chi_tiet="Thiếu điều kiện chứng minh lỗi: " + "; ".join(missing) + ".",
        )
    return CheckResult(
        ma_chot_chan="CC06_CHUNG_MINH_LOI",
        ten_chot_chan="Nghĩa vụ chứng minh lỗi và quyền bào chữa",
        can_cu_phap_ly="Điểm a, c khoản 1 Điều 122 BLLĐ 2019",
        ket_qua="DAT",
        chi_tiet=f"Đã có {len(evidence)} chứng cứ xác thực và bảo đảm quyền bào chữa của NLĐ.",
    )


def check_advance_notice(case: dict[str, Any]) -> CheckResult:
    """Chốt chặn 7: Thời hạn báo trước khi đơn phương chấm dứt HĐLĐ (Khoản 2 Điều 36 BLLĐ 2019)."""
    action_type = case.get("action_type", "sa_thai")
    proc = case.get("discipline_procedure", {})
    if action_type == "sa_thai" and not proc.get("required_for_unilateral_termination", False):
        return CheckResult(
            ma_chot_chan="CC07_THOI_HAN_BAO_TRUOC",
            ten_chot_chan="Thời hạn báo trước khi chấm dứt HĐLĐ",
            can_cu_phap_ly="Khoản 2 Điều 36 và Điều 125 BLLĐ 2019",
            ket_qua="DAT",
            chi_tiet="Sa thải kỷ luật theo Điều 125 không phải thực hiện thời hạn báo trước Điều 36.",
        )

    emp = case.get("employee", {})
    contract_type = emp.get("contract_type", "khong_xac_dinh_thoi_han")
    notice_sent = parse_iso_date(proc.get("advance_notice_sent_date"))
    term_date = parse_iso_date(emp.get("termination_date"))

    if not notice_sent or not term_date:
        return CheckResult(
            ma_chot_chan="CC07_THOI_HAN_BAO_TRUOC",
            ten_chot_chan="Thời hạn báo trước khi chấm dứt HĐLĐ",
            can_cu_phap_ly="Khoản 2 Điều 36 BLLĐ 2019",
            ket_qua="KHONG_DAT",
            chi_tiet="Thiếu ngày gửi thông báo chấm dứt hoặc ngày chấm dứt HĐLĐ.",
        )

    if contract_type == "khong_xac_dinh_thoi_han":
        required_days = 45
        actual_days = (term_date - notice_sent).days
        unit = "ngày dương lịch"
    elif contract_type == "xac_dinh_thoi_han_12_36m":
        required_days = 30
        actual_days = (term_date - notice_sent).days
        unit = "ngày dương lịch"
    else:
        required_days = 3
        actual_days = count_working_days(notice_sent, term_date)
        unit = "ngày làm việc"

    if actual_days >= required_days:
        return CheckResult(
            ma_chot_chan="CC07_THOI_HAN_BAO_TRUOC",
            ten_chot_chan="Thời hạn báo trước khi chấm dứt HĐLĐ",
            can_cu_phap_ly="Khoản 2 Điều 36 BLLĐ 2019",
            ket_qua="DAT",
            chi_tiet=f"Đã báo trước {actual_days} {unit} (yêu cầu >= {required_days} {unit}).",
        )
    return CheckResult(
        ma_chot_chan="CC07_THOI_HAN_BAO_TRUOC",
        ten_chot_chan="Thời hạn báo trước khi chấm dứt HĐLĐ",
        can_cu_phap_ly="Khoản 2 Điều 36 BLLĐ 2019",
        ket_qua="KHONG_DAT",
        chi_tiet=f"Vi phạm báo trước: chỉ báo trước {actual_days} {unit} (< {required_days} {unit}).",
    )


def audit_case(case: dict[str, Any]) -> dict[str, Any]:
    """Chạy toàn bộ 7 chốt chặn pháp lý và tổng hợp kết luận."""
    checks = [
        check_statute_of_limitations(case),
        check_protected_employee(case),
        check_internal_labor_rules(case),
        check_meeting_notice(case),
        check_union_participation(case),
        check_burden_of_proof(case),
        check_advance_notice(case),
    ]
    failed = [c for c in checks if c.ket_qua == "KHONG_DAT"]
    warnings = [c for c in checks if c.ket_qua == "CANH_BAO"]

    overall = "DAT_CHUAN" if not failed else "KHONG_DAT_RUI_RO_CAO"
    return {
        "case_id": case.get("case_id", "N/A"),
        "employee_name": case.get("employee", {}).get("full_name", "N/A"),
        "action_type": case.get("action_type", "sa_thai"),
        "overall_status": overall,
        "passed_count": sum(1 for c in checks if c.ket_qua == "DAT"),
        "warning_count": len(warnings),
        "failed_count": len(failed),
        "checks": [asdict(c) for c in checks],
    }


def main() -> int:
    """Điểm vào CLI."""
    parser = argparse.ArgumentParser(
        description="Thẩm định 7 chốt chặn thủ tục kỷ luật sa thải và chấm dứt HĐLĐ theo BLLĐ 2019."
    )
    parser.add_argument("--input", required=True, help="Đường dẫn tệp JSON hồ sơ vụ việc.")
    parser.add_argument("--json", action="store_true", help="Xuất kết quả định dạng JSON.")
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Trả về mã thoát khác 0 nếu có bất kỳ chốt chặn nào KHÔNG ĐẠT.",
    )
    args = parser.parse_args()

    input_path = Path(args.input)
    case_data = json.loads(input_path.read_text(encoding="utf-8"))
    report = audit_case(case_data)

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"=== BÁO CÁO THẨM ĐỊNH THỦ TỤC LAO ĐỘNG ({report['case_id']}) ===")
        print(f"Người lao động : {report['employee_name']}")
        print(f"Hình thức      : {report['action_type']}")
        print(
            f"Kết luận chung : {report['overall_status']} "
            f"(Đạt: {report['passed_count']}/7 | Cảnh báo: {report['warning_count']} | Không đạt: {report['failed_count']})"
        )
        print("-" * 72)
        for item in report["checks"]:
            print(f"[{item['ket_qua']}] {item['ma_chot_chan']} - {item['ten_chot_chan']}")
            print(f"  Căn cứ  : {item['can_cu_phap_ly']}")
            print(f"  Chi tiết: {item['chi_tiet']}")

    if args.strict and report["failed_count"] > 0:
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
