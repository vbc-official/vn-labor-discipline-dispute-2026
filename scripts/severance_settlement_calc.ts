import { readFileSync } from "node:fs";
import { resolve, dirname } from "node:path";
import { fileURLToPath } from "node:url";

interface CompensationInput {
  avg_salary_6m_vnd: number;
  current_contract_salary_vnd: number;
  total_worked_months: number;
  bhtn_covered_months: number;
  prior_compensated_months: number;
  unused_annual_leave_days: number;
  standard_working_days_per_month: number;
  dispute_unworked_days_estimate: number;
  employer_refuses_reinstatement: boolean;
  violated_notice_days: number;
}

interface CaseInput {
  case_id?: string;
  action_type?: string;
  employee?: {
    full_name?: string;
  };
  compensation: CompensationInput;
}

interface SettlementResult {
  case_id: string;
  employee_name: string;
  action_type: string;
  raw_eligible_months: number;
  rounded_eligible_years: number;
  severance_allowance_art46_if_applicable_vnd: number;
  severance_payable_under_current_action_vnd: number;
  job_loss_allowance_art47_vnd: number;
  unused_annual_leave_art113_vnd: number;
  unlawful_termination_exposure_art41: {
    unworked_days_salary_vnd: number;
    mandatory_2m_penalty_vnd: number;
    no_reinstatement_min_2m_vnd: number;
    violated_notice_salary_vnd: number;
    total_exposure_vnd: number;
  };
}

function roundEligibleYears(months: number): number {
  if (months <= 0) {
    return 0;
  }
  const fullYears = Math.floor(months / 12);
  const remainder = months % 12;
  if (remainder >= 6) {
    return fullYears + 1;
  }
  if (remainder >= 1) {
    return fullYears + 0.5;
  }
  return fullYears;
}

function formatVnd(amount: number): string {
  return `${Math.round(amount).toLocaleString("vi-VN")} VND`;
}

function calculateSettlement(data: CaseInput): SettlementResult {
  const c = data.compensation;
  const actionType = data.action_type ?? "sa_thai";
  const rawEligibleMonths = Math.max(
    0,
    c.total_worked_months - c.bhtn_covered_months - c.prior_compensated_months,
  );
  const roundedYears = roundEligibleYears(rawEligibleMonths);
  const avgSalary = c.avg_salary_6m_vnd;
  const curSalary = c.current_contract_salary_vnd;
  const stdDays = c.standard_working_days_per_month > 0 ? c.standard_working_days_per_month : 26;
  const dailyRate = curSalary / stdDays;

  const severanceArt46 =
    c.total_worked_months >= 12 ? Math.round(0.5 * roundedYears * avgSalary) : 0;
  const severancePayable = actionType === "sa_thai" ? 0 : severanceArt46;

  const jobLossArt47 =
    c.total_worked_months >= 12
      ? Math.round(Math.max(1.0 * roundedYears * avgSalary, 2 * avgSalary))
      : 0;

  const unusedLeaveArt113 = Math.round(dailyRate * Math.max(0, c.unused_annual_leave_days));

  const unworkedSalary = Math.round(dailyRate * Math.max(0, c.dispute_unworked_days_estimate));
  const mandatory2m = Math.round(2 * curSalary);
  const noReinstatement2m = c.employer_refuses_reinstatement ? Math.round(2 * curSalary) : 0;
  const violatedNotice = Math.round(dailyRate * Math.max(0, c.violated_notice_days));
  const totalExposure = unworkedSalary + mandatory2m + noReinstatement2m + violatedNotice;

  return {
    case_id: data.case_id ?? "N/A",
    employee_name: data.employee?.full_name ?? "N/A",
    action_type: actionType,
    raw_eligible_months: rawEligibleMonths,
    rounded_eligible_years: roundedYears,
    severance_allowance_art46_if_applicable_vnd: severanceArt46,
    severance_payable_under_current_action_vnd: severancePayable,
    job_loss_allowance_art47_vnd: jobLossArt47,
    unused_annual_leave_art113_vnd: unusedLeaveArt113,
    unlawful_termination_exposure_art41: {
      unworked_days_salary_vnd: unworkedSalary,
      mandatory_2m_penalty_vnd: mandatory2m,
      no_reinstatement_min_2m_vnd: noReinstatement2m,
      violated_notice_salary_vnd: violatedNotice,
      total_exposure_vnd: totalExposure,
    },
  };
}

function parseArgs(argv: string[]): { inputPath: string; asJson: boolean } {
  let inputPath = "";
  let asJson = false;
  for (let i = 0; i < argv.length; i += 1) {
    if (argv[i] === "--input" && argv[i + 1]) {
      inputPath = argv[i + 1];
      i += 1;
    } else if (argv[i] === "--json") {
      asJson = true;
    }
  }
  if (!inputPath) {
    const currentDir = dirname(fileURLToPath(import.meta.url));
    inputPath = resolve(currentDir, "..", "templates", "sample-discipline-case.json");
  }
  return { inputPath, asJson };
}

const { inputPath, asJson } = parseArgs(process.argv.slice(2));
const raw = readFileSync(resolve(inputPath), "utf-8");
const parsed = JSON.parse(raw) as CaseInput;
const result = calculateSettlement(parsed);

if (asJson) {
  console.log(JSON.stringify(result, null, 2));
} else {
  console.log(`=== TÍNH TOÁN TRỢ CẤP & RỦI RO BỒI THƯỜNG (${result.case_id}) ===`);
  console.log(`Người lao động                : ${result.employee_name}`);
  console.log(`Hình thức xử lý               : ${result.action_type}`);
  console.log(
    `Thời gian tính trợ cấp (Đ8)   : ${result.raw_eligible_months} tháng -> làm tròn ${result.rounded_eligible_years} năm`,
  );
  console.log(
    `Trợ cấp thôi việc (Đ46)       : ${formatVnd(result.severance_payable_under_current_action_vnd)} (nếu thuộc diện Đ46: ${formatVnd(result.severance_allowance_art46_if_applicable_vnd)})`,
  );
  console.log(
    `Trợ cấp mất việc làm (Đ47)    : ${formatVnd(result.job_loss_allowance_art47_vnd)} (nếu thuộc diện Đ42/43)`,
  );
  console.log(`Tiền phép năm chưa nghỉ (Đ113): ${formatVnd(result.unused_annual_leave_art113_vnd)}`);
  console.log("------------------------------------------------------------------------");
  console.log("RỦI RO BỒI THƯỜNG NẾU CHẤM DỨT / SA THẢI TRÁI PHÁP LUẬT (ĐIỀU 41):");
  console.log(
    `  - Lương ngày không làm việc : ${formatVnd(result.unlawful_termination_exposure_art41.unworked_days_salary_vnd)}`,
  );
  console.log(
    `  - Bồi thường tối thiểu 2T   : ${formatVnd(result.unlawful_termination_exposure_art41.mandatory_2m_penalty_vnd)}`,
  );
  console.log(
    `  - Không nhận lại (tối thiểu): ${formatVnd(result.unlawful_termination_exposure_art41.no_reinstatement_min_2m_vnd)}`,
  );
  console.log(
    `  - Vi phạm báo trước (K5 Đ41): ${formatVnd(result.unlawful_termination_exposure_art41.violated_notice_salary_vnd)}`,
  );
  console.log(
    `  => TỔNG PHƠI NHIỄM TÀI CHÍNH: ${formatVnd(result.unlawful_termination_exposure_art41.total_exposure_vnd)}`,
  );
}
