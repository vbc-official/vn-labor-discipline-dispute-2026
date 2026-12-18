#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
INPUT_FILE="${1:-${REPO_ROOT}/templates/sample-discipline-case.json}"
OUT_DIR="${2:-${REPO_ROOT}/output}"

PYTHON_BIN="${PYTHON_BIN:-python3}"
if ! command -v "${PYTHON_BIN}" >/dev/null 2>&1; then
  PYTHON_BIN="python"
fi

echo "=== [1/3] THẨM ĐỊNH 7 CHỐT CHẶN THỦ TỤC PHÁP LÝ ==="
"${PYTHON_BIN}" "${SCRIPT_DIR}/labor_procedure_auditor.py" --input "${INPUT_FILE}"

echo ""
echo "=== [2/3] TÍNH TRỢ CẤP & RỦI RO BỒI THƯỜNG ĐIỀU 41 ==="
node "${SCRIPT_DIR}/severance_settlement_calc.ts" --input "${INPUT_FILE}"

echo ""
echo "=== [3/3] XUẤT BIÊN BẢN & QUYẾT ĐỊNH CHUẨN NĐ 30/2020/NĐ-CP ==="
node "${SCRIPT_DIR}/discipline_docs_nd30.js" --input "${INPUT_FILE}" --out-dir "${OUT_DIR}"
