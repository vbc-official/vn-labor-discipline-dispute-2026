---
name: vn-labor-discipline-dispute-2026
description: Thẩm định quy trình xử lý kỷ luật lao động sa thải, đơn phương chấm dứt HĐLĐ theo Bộ luật Lao động 2019 và Nghị định 145/2020/NĐ-CP; tính trợ cấp thôi việc, trợ cấp mất việc làm, phép năm chưa nghỉ, rủi ro bồi thường Điều 41 và xuất biên bản họp, quyết định chấm dứt chuẩn Nghị định 30/2020/NĐ-CP.
---

# Trợ lý Thẩm định Kỷ luật Lao động, Chấm dứt HĐLĐ & Trợ cấp (BLLĐ 2019)

Skill này hỗ trợ bộ phận Nhân sự (HR), Pháp chế doanh nghiệp và Luật sư lao động rà soát tính hợp pháp của hồ sơ xử lý kỷ luật sa thải hoặc đơn phương chấm dứt hợp đồng lao động (HĐLĐ) tại Việt Nam, tính toán đầy đủ nghĩa vụ tài chính và xuất bộ văn bản chuẩn thể thức Nghị định 30/2020/NĐ-CP.

## Phạm vi pháp lý áp dụng

- **Bộ luật Lao động 2019** (Luật số 45/2019/QH14): Điều 36 (đơn phương chấm dứt), Điều 37 (trường hợp không được đơn phương chấm dứt), Điều 41 (nghĩa vụ khi đơn phương trái pháp luật), Điều 42-43 (thay đổi cơ cấu, công nghệ, lý do kinh tế), Điều 46 (trợ cấp thôi việc), Điều 47 (trợ cấp mất việc làm), Điều 113 (tiền lương ngày chưa nghỉ hằng năm), Điều 118-119 (Nội quy lao động), Điều 122-125 (nguyên tắc, thời hiệu, hình thức xử lý kỷ luật sa thải), Điều 137 (bảo vệ thai sản).
- **Nghị định 145/2020/NĐ-CP**: Điều 7 (thời hạn báo trước một số ngành nghề đặc thù), Điều 8 (thời gian làm việc để tính trợ cấp thôi việc, mất việc làm), Điều 70 (trình tự, thủ tục xử lý kỷ luật lao động, thông báo họp trước ít nhất 05 ngày làm việc).
- **Nghị định 30/2020/NĐ-CP**: Thể thức và kỹ thuật trình bày văn bản hành chính khổ A4 (quốc hiệu, tiêu ngữ, số ký hiệu, chữ ký và nơi nhận).

## Quy trình thực hiện chuẩn

1. **Chuẩn bị dữ liệu hồ sơ vụ việc (JSON)**: Thu thập đầy đủ thông tin người lao động, loại HĐLĐ, ngày vi phạm, ngày phát hiện, tình trạng bảo vệ (mang thai, nuôi con dưới 12 tháng, nghỉ ốm), thông tin Nội quy lao động đã đăng ký, ngày gửi thông báo họp, sự tham gia của tổ chức đại diện NLĐ, chứng cứ vi phạm, ngày báo trước và thông số tiền lương, thâm niên, thời gian đóng BHTN.
2. **Thẩm định 7 chốt chặn thủ tục bắt buộc**: Chạy `scripts/labor_procedure_auditor.py` để kiểm tra từng điều kiện luật định. Nếu có bất kỳ chốt chặn nào không đạt (`KHONG_DAT`), phải dừng ban hành quyết định để tránh rủi ro bị Tòa án tuyên chấm dứt/sa thải trái pháp luật theo Điều 41.
3. **Tính toán nghĩa vụ thanh toán và rủi ro tài chính**: Chạy `scripts/severance_settlement_calc.ts` để tính chính xác trợ cấp thôi việc (Điều 46), trợ cấp mất việc làm (Điều 47), tiền lương ngày phép năm chưa nghỉ (Điều 113) và mức phơi nhiễm bồi thường nếu chấm dứt trái pháp luật (Điều 41).
4. **Xuất hồ sơ văn bản chuẩn NĐ 30/2020/NĐ-CP**: Chạy `scripts/discipline_docs_nd30.js` để tạo Biên bản họp xử lý kỷ luật lao động và Quyết định chấm dứt HĐLĐ / kỷ luật sa thải định dạng HTML khổ A4 sẵn sàng in ấn hoặc chuyển PDF.

## Lệnh thực thi nhanh

- Kiểm tra thủ tục (Python 3.12+):
  `python scripts/labor_procedure_auditor.py --input templates/sample-discipline-case.json`
- Tính trợ cấp và rủi ro bồi thường (Node 26+):
  `node scripts/severance_settlement_calc.ts --input templates/sample-discipline-case.json`
- Xuất văn bản HTML chuẩn NĐ 30/2020/NĐ-CP (Node 26+):
  `node scripts/discipline_docs_nd30.js --input templates/sample-discipline-case.json --out-dir output`
- Chạy trọn bộ trên Linux/macOS/Git Bash hoặc Windows PowerShell:
  `bash scripts/run_labor_audit.sh templates/sample-discipline-case.json`
  `powershell -ExecutionPolicy Bypass -File scripts/Invoke-LaborLaw2026.ps1 -InputPath templates/sample-discipline-case.json`

## Tài liệu tham chiếu nội bộ

- [Quy trình xử lý kỷ luật sa thải theo BLLĐ 2019 và NĐ 145/2020](references/quy-trinh-ky-luat-sa-thai-blld2019.md)
- [Công thức tính trợ cấp thôi việc, mất việc làm và bồi thường Điều 41](references/cong-thuc-tro-cap-thoi-viec-mat-viec.md)
