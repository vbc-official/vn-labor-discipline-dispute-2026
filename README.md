# Bộ công cụ Thẩm định Kỷ luật Lao động, Chấm dứt HĐLĐ & Trợ cấp 2026

Bộ công cụ chuyên sâu giúp doanh nghiệp, bộ phận Nhân sự (HR) và Pháp chế kiểm tra tính hợp pháp của quy trình xử lý kỷ luật sa thải, đơn phương chấm dứt hợp đồng lao động (HĐLĐ) theo **Bộ luật Lao động 2019 (Luật số 45/2019/QH14)** và **Nghị định 145/2020/NĐ-CP**, đồng thời tính toán nghĩa vụ trợ cấp và xuất văn bản chuẩn **Nghị định 30/2020/NĐ-CP**.

## Tính năng chính

1. **Thẩm định 7 chốt chặn pháp lý bắt buộc** (`scripts/labor_procedure_auditor.py`):
   - Kiểm tra thời hiệu xử lý kỷ luật lao động (Điều 123 BLLĐ 2019: 06 tháng hoặc 12 tháng đối với hành vi liên quan tài chính, tài sản, bí mật công nghệ/kinh doanh; cộng thời gian gia hạn nếu hết thời hiệu trong thời gian tạm hoãn).
   - Kiểm tra nhóm đối tượng được bảo vệ / thời gian chưa được xử lý kỷ luật hoặc cấm đơn phương chấm dứt (khoản 4 Điều 122, khoản 3 Điều 37, Điều 137: mang thai, nghỉ thai sản, nuôi con dưới 12 tháng tuổi, đang nghỉ ốm đau/điều dưỡng, đang bị tạm giữ/tạm giam).
   - Kiểm tra tính hợp lệ và đăng ký của Nội quy lao động (Điều 118, Điều 119 BLLĐ 2019).
   - Kiểm tra thời hạn thông báo cuộc họp xử lý kỷ luật tối thiểu 05 ngày làm việc (Điều 70 NĐ 145/2020/NĐ-CP).
   - Kiểm tra sự tham gia bắt buộc của tổ chức đại diện người lao động tại cơ sở (điểm b khoản 1 Điều 122 BLLĐ 2019).
   - Kiểm tra nghĩa vụ chứng minh lỗi của người sử dụng lao động và quyền bào chữa của người lao động (điểm a khoản 1 Điều 122 BLLĐ 2019).
   - Kiểm tra số ngày báo trước khi đơn phương chấm dứt HĐLĐ (khoản 2 Điều 36 BLLĐ 2019: 45 ngày, 30 ngày hoặc 03 ngày làm việc tùy loại HĐLĐ).

2. **Tính toán trợ cấp & rủi ro bồi thường** (`scripts/severance_settlement_calc.ts`):
   - Trợ cấp thôi việc theo Điều 46 BLLĐ 2019 và Điều 8 NĐ 145/2020/NĐ-CP (1/2 tháng tiền lương cho mỗi năm làm việc không tham gia BHTN).
   - Trợ cấp mất việc làm theo Điều 47 BLLĐ 2019 (01 tháng tiền lương cho mỗi năm làm việc không tham gia BHTN, tối thiểu 02 tháng tiền lương).
   - Tiền lương cho những ngày chưa nghỉ hằng năm theo khoản 3 Điều 113 BLLĐ 2019.
   - Ước tính mức phơi nhiễm bồi thường khi chấm dứt/sa thải trái pháp luật theo Điều 41 BLLĐ 2019 (lương những ngày không được làm việc + tối thiểu 02 tháng tiền lương + cộng thêm tối thiểu 02 tháng tiền lương nếu không nhận lại + lương ngày vi phạm báo trước).

3. **Xuất bộ văn bản chuẩn Nghị định 30/2020/NĐ-CP** (`scripts/discipline_docs_nd30.js`):
   - Tạo Biên bản họp xử lý kỷ luật lao động và Quyết định chấm dứt HĐLĐ / kỷ luật sa thải định dạng HTML khổ A4 chuẩn thể thức hành chính Việt Nam.

## Cấu trúc thư mục

- `plugin.json`: Khai báo thông tin plugin và đường dẫn skill.
- `SKILL.md` và `skills/vn-labor-discipline-dispute-2026/SKILL.md`: Hướng dẫn vận hành chuẩn cho AI Agent.
- `scripts/labor_procedure_auditor.py`: Công cụ kiểm toán 7 chốt chặn thủ tục (Python 3.12+ thư viện chuẩn).
- `scripts/severance_settlement_calc.ts`: Công cụ tính trợ cấp và rủi ro Điều 41 (Node.js 26+ TypeScript ESM).
- `scripts/discipline_docs_nd30.js`: Công cụ tạo văn bản HTML chuẩn NĐ 30/2020/NĐ-CP (Node.js).
- `scripts/run_labor_audit.sh` & `scripts/Invoke-LaborLaw2026.ps1`: Kịch bản chạy trọn bộ quy trình trên Bash và PowerShell.
- `references/`: Tài liệu tóm tắt căn cứ pháp lý và công thức tính toán.
- `templates/`: Hồ sơ mẫu JSON (`sample-discipline-case.json`) và mẫu Quyết định HTML (`quyet-dinh-cham-dut-hdld-nd30.html`).

## Hướng dẫn sử dụng nhanh

Yêu cầu môi trường: Python 3.12 trở lên và Node.js 26 trở lên (không cần cài thêm thư viện ngoài).

```bash
# 1. Thẩm định 7 chốt chặn thủ tục pháp lý
python scripts/labor_procedure_auditor.py --input templates/sample-discipline-case.json

# 2. Tính trợ cấp thôi việc, mất việc, phép năm và rủi ro Điều 41
node scripts/severance_settlement_calc.ts --input templates/sample-discipline-case.json

# 3. Xuất Biên bản họp và Quyết định chấm dứt HĐLĐ chuẩn NĐ 30/2020/NĐ-CP
node scripts/discipline_docs_nd30.js --input templates/sample-discipline-case.json --out-dir output
```

Hoặc chạy toàn bộ quy trình chỉ với một lệnh:

```bash
bash scripts/run_labor_audit.sh templates/sample-discipline-case.json
```

Trên Windows PowerShell:

```powershell
.\scripts\Invoke-LaborLaw2026.ps1 -InputPath .\templates\sample-discipline-case.json
```

## Lưu ý miễn trừ trách nhiệm

Công cụ hỗ trợ rà soát tuân thủ quy trình và tính toán định lượng dựa trên Bộ luật Lao động 2019 và Nghị định 145/2020/NĐ-CP. Kết quả không thay thế ý kiến tư vấn pháp lý chính thức của luật sư hoặc cơ quan quản lý nhà nước có thẩm quyền đối với các tình huống tranh chấp phức tạp.
