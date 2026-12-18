import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

function escapeHtml(value) {
  return String(value ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function formatDateVn(iso) {
  if (!iso || !/^\d{4}-\d{2}-\d{2}$/.test(iso)) {
    return { d: "..", m: "..", y: "...." };
  }
  const [y, m, d] = iso.split("-");
  return { d, m, y };
}

function renderMinutesHtml(data) {
  const emp = data.employee ?? {};
  const er = data.employer ?? {};
  const proc = data.discipline_procedure ?? {};
  const meta = data.document_metadata ?? {};
  const md = formatDateVn(proc.meeting_date);
  const evidenceHtml = (proc.evidence_items ?? [])
    .map((item) => `<li>${escapeHtml(item)}</li>`)
    .join("\n      ");

  return `<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="UTF-8">
  <title>Biên bản họp xử lý kỷ luật lao động - ${escapeHtml(meta.minutes_number ?? "BB-HĐKL")}</title>
  <style>
    @page { size: A4; margin: 20mm 15mm 20mm 30mm; }
    body { font-family: "Times New Roman", Times, serif; font-size: 13pt; line-height: 1.45; color: #000; max-width: 210mm; margin: 0 auto; padding: 20mm 15mm 20mm 30mm; box-sizing: border-box; }
    .header-table { width: 100%; border-collapse: collapse; margin-bottom: 16px; }
    .header-table td { vertical-align: top; text-align: center; }
    .rule-line { border-top: 1px solid #000; width: 45%; margin: 4px auto 6px; }
    .title { text-align: center; font-weight: bold; font-size: 14pt; text-transform: uppercase; margin: 16px 0 4px; }
    .subtitle { text-align: center; font-weight: bold; font-size: 13pt; margin-bottom: 14px; }
    p { margin: 6px 0; text-align: justify; }
    .sig-table { width: 100%; border-collapse: collapse; margin-top: 28px; text-align: center; }
    .sig-table td { width: 33.3%; vertical-align: top; }
    .sig-space { height: 70px; }
  </style>
</head>
<body>
  <table class="header-table">
    <tr>
      <td style="width:42%;">
        <strong>${escapeHtml((er.name ?? "").toUpperCase())}</strong>
        <div class="rule-line"></div>
        <div>Số: ${escapeHtml(meta.minutes_number ?? "15/BB-HĐKL")}</div>
      </td>
      <td style="width:58%;">
        <strong>CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM</strong><br>
        <strong>Độc lập - Tự do - Hạnh phúc</strong>
        <div class="rule-line"></div>
        <em>${escapeHtml(meta.place ?? "Hà Nội")}, ngày ${md.d} tháng ${md.m} năm ${md.y}</em>
      </td>
    </tr>
  </table>

  <div class="title">BIÊN BẢN HỌP XỬ LÝ KỶ LUẬT LAO ĐỘNG</div>
  <div class="subtitle">Hồ sơ số: ${escapeHtml(data.case_id ?? "HS-KL")}</div>

  <p>Hôm nay, vào lúc 09 giờ 00 ngày ${md.d} tháng ${md.m} năm ${md.y}, tại trụ sở ${escapeHtml(er.name ?? "")} (${escapeHtml(er.address ?? "")}), Hội đồng xử lý kỷ luật lao động tiến hành cuộc họp xem xét xử lý kỷ luật đối với ông/bà <strong>${escapeHtml(emp.full_name ?? "")}</strong>.</p>
  <p><strong>I. Thành phần tham dự:</strong></p>
  <p>1. Đại diện Người sử dụng lao động: Ông/bà ${escapeHtml(er.representative_name ?? "")} - Chức vụ: ${escapeHtml(er.representative_title ?? "")}.</p>
  <p>2. Đại diện Tổ chức đại diện người lao động tại cơ sở: Đại diện Ban Chấp hành Công đoàn cơ sở.</p>
  <p>3. Người lao động bị xem xét kỷ luật: Ông/bà ${escapeHtml(emp.full_name ?? "")} - Mã NV: ${escapeHtml(emp.employee_code ?? "")} - Chức danh: ${escapeHtml(emp.position ?? "")}.</p>

  <p><strong>II. Nội dung vi phạm và chứng cứ:</strong></p>
  <p>- Hành vi vi phạm: ${escapeHtml(proc.violation_description ?? "")} (xảy ra ngày ${escapeHtml(proc.violation_date ?? "")}).</p>
  <p>- Chứng cứ kèm theo:</p>
  <ul>
      ${evidenceHtml}
  </ul>

  <p><strong>III. Ý kiến tự bào chữa và kết luận cuộc họp:</strong></p>
  <p>Người lao động đã được nghe công bố đầy đủ chứng cứ, thực hiện quyền tự bào chữa theo điểm c khoản 1 Điều 122 Bộ luật Lao động 2019. Sau khi thảo luận, các thành viên thống nhất đề nghị áp dụng hình thức xử lý kỷ luật: <strong>${escapeHtml(data.action_type === "sa_thai" ? "Sa thải theo Điều 125 Bộ luật Lao động 2019" : "Đơn phương chấm dứt HĐLĐ theo Điều 36 Bộ luật Lao động 2019")}</strong>.</p>

  <p>Cuộc họp kết thúc vào lúc 10 giờ 30 cùng ngày. Biên bản được lập thành 03 bản có giá trị pháp lý như nhau.</p>

  <table class="sig-table">
    <tr>
      <td><strong>NGƯỜI LAO ĐỘNG</strong><div class="sig-space"></div>${escapeHtml(emp.full_name ?? "")}</td>
      <td><strong>ĐẠI DIỆN CÔNG ĐOÀN</strong><div class="sig-space"></div>(Ký, ghi rõ họ tên)</td>
      <td><strong>NGƯỜI CHỦ TRÌ</strong><div class="sig-space"></div>${escapeHtml(er.representative_name ?? "")}</td>
    </tr>
  </table>
</body>
</html>
`;
}

function renderDecisionHtml(data) {
  const emp = data.employee ?? {};
  const er = data.employer ?? {};
  const proc = data.discipline_procedure ?? {};
  const meta = data.document_metadata ?? {};
  const dd = formatDateVn(meta.decision_date ?? emp.termination_date);
  const md = formatDateVn(proc.meeting_date);
  const subjectText =
    data.action_type === "sa_thai"
      ? "Về việc xử lý kỷ luật lao động bằng hình thức sa thải"
      : "Về việc chấm dứt hợp đồng lao động";

  return `<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="UTF-8">
  <title>Quyết định chấm dứt HĐLĐ - ${escapeHtml(meta.decision_number ?? "QĐ-KL")}</title>
  <style>
    @page { size: A4; margin: 20mm 15mm 20mm 30mm; }
    body { font-family: "Times New Roman", Times, serif; font-size: 13pt; line-height: 1.45; color: #000; max-width: 210mm; margin: 0 auto; padding: 20mm 15mm 20mm 30mm; box-sizing: border-box; }
    .header-table { width: 100%; border-collapse: collapse; margin-bottom: 16px; }
    .header-table td { vertical-align: top; text-align: center; }
    .rule-line { border-top: 1px solid #000; width: 45%; margin: 4px auto 6px; }
    .doc-title { text-align: center; font-weight: bold; font-size: 14pt; margin: 18px 0 4px; text-transform: uppercase; }
    .doc-subject { text-align: center; font-weight: bold; font-size: 13pt; margin-bottom: 14px; }
    .issuer { text-align: center; font-weight: bold; font-size: 13pt; text-transform: uppercase; margin-bottom: 10px; }
    .can-cu { font-style: italic; margin: 4px 0; text-align: justify; }
    .quyet-dinh-label { text-align: center; font-weight: bold; font-size: 13pt; margin: 14px 0 10px; text-transform: uppercase; }
    .dieu { margin: 8px 0; text-align: justify; }
    .footer-table { width: 100%; border-collapse: collapse; margin-top: 26px; }
    .footer-table td { vertical-align: top; }
    .sig-space { height: 70px; }
  </style>
</head>
<body>
  <table class="header-table">
    <tr>
      <td style="width:42%;">
        <strong>${escapeHtml((er.name ?? "").toUpperCase())}</strong>
        <div class="rule-line"></div>
        <div>Số: ${escapeHtml(meta.decision_number ?? "18/QĐ-KL")}</div>
      </td>
      <td style="width:58%;">
        <strong>CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM</strong><br>
        <strong>Độc lập - Tự do - Hạnh phúc</strong>
        <div class="rule-line"></div>
        <em>${escapeHtml(meta.place ?? "Hà Nội")}, ngày ${dd.d} tháng ${dd.m} năm ${dd.y}</em>
      </td>
    </tr>
  </table>

  <div class="doc-title">QUYẾT ĐỊNH</div>
  <div class="doc-subject">${escapeHtml(subjectText)}</div>
  <div class="issuer">${escapeHtml((er.representative_title ?? "GIÁM ĐỐC").toUpperCase())} ${escapeHtml((er.name ?? "").toUpperCase())}</div>

  <p class="can-cu">Căn cứ Bộ luật Lao động số 45/2019/QH14 ngày 20 tháng 11 năm 2019;</p>
  <p class="can-cu">Căn cứ Nghị định số 145/2020/NĐ-CP ngày 14 tháng 12 năm 2020 của Chính phủ;</p>
  <p class="can-cu">Căn cứ Nội quy lao động số đăng ký ${escapeHtml(er.internal_rules_reg_number ?? "N/A")} ngày ${escapeHtml(er.internal_rules_reg_date ?? "N/A")};</p>
  <p class="can-cu">Căn cứ Biên bản họp xử lý kỷ luật lao động số ${escapeHtml(meta.minutes_number ?? "15/BB-HĐKL")} ngày ${md.d} tháng ${md.m} năm ${md.y};</p>

  <div class="quyet-dinh-label">QUYẾT ĐỊNH:</div>

  <div class="dieu"><strong>Điều 1.</strong> Chấm dứt Hợp đồng lao động số ${escapeHtml(emp.contract_number ?? "")} đối với ông/bà <strong>${escapeHtml(emp.full_name ?? "")}</strong> (Mã NV: ${escapeHtml(emp.employee_code ?? "")}; Chức danh: ${escapeHtml(emp.position ?? "")}; Bộ phận: ${escapeHtml(emp.department ?? "")}) kể từ ngày ${escapeHtml(emp.termination_date ?? "")}.</div>
  <div class="dieu"><strong>Điều 2.</strong> Lý do: ${escapeHtml(proc.violation_description ?? "")}.</div>
  <div class="dieu"><strong>Điều 3.</strong> Bộ phận Nhân sự và Kế toán có trách nhiệm thanh toán đầy đủ các quyền lợi hợp pháp và hoàn tất thủ tục chốt sổ BHXH trong thời hạn 14 ngày làm việc theo Điều 48 Bộ luật Lao động 2019.</div>
  <div class="dieu"><strong>Điều 4.</strong> Ông/bà ${escapeHtml(emp.full_name ?? "")} và các bộ phận liên quan chịu trách nhiệm thi hành Quyết định này.</div>

  <table class="footer-table">
    <tr>
      <td style="width:52%; font-size:11pt;">
        <strong><em>Nơi nhận:</em></strong><br>
        - Như Điều 4;<br>
        - Ban Chấp hành Công đoàn cơ sở;<br>
        - Lưu: VT, NS.
      </td>
      <td style="width:48%; text-align:center;">
        <strong>${escapeHtml((er.representative_title ?? "GIÁM ĐỐC").toUpperCase())}</strong><br>
        <em>(Ký, ghi rõ họ tên và đóng dấu)</em>
        <div class="sig-space"></div>
        <strong>${escapeHtml(er.representative_name ?? "")}</strong>
      </td>
    </tr>
  </table>
</body>
</html>
`;
}

function parseArgs(argv) {
  const currentDir = dirname(fileURLToPath(import.meta.url));
  let inputPath = resolve(currentDir, "..", "templates", "sample-discipline-case.json");
  let outDir = resolve(currentDir, "..", "output");
  for (let i = 0; i < argv.length; i += 1) {
    if (argv[i] === "--input" && argv[i + 1]) {
      inputPath = resolve(argv[i + 1]);
      i += 1;
    } else if (argv[i] === "--out-dir" && argv[i + 1]) {
      outDir = resolve(argv[i + 1]);
      i += 1;
    }
  }
  return { inputPath, outDir };
}

const { inputPath, outDir } = parseArgs(process.argv.slice(2));
const data = JSON.parse(readFileSync(inputPath, "utf-8"));
mkdirSync(outDir, { recursive: true });

const minutesPath = join(outDir, "bien-ban-hop-ky-luat-nd30.html");
const decisionPath = join(outDir, "quyet-dinh-cham-dut-hdld-nd30.html");

writeFileSync(minutesPath, renderMinutesHtml(data), "utf-8");
writeFileSync(decisionPath, renderDecisionHtml(data), "utf-8");

console.log(`Đã xuất Biên bản họp  : ${minutesPath}`);
console.log(`Đã xuất Quyết định QĐ  : ${decisionPath}`);
