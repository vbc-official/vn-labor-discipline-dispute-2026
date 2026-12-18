<#
.SYNOPSIS
    Chạy trọn bộ quy trình thẩm định kỷ luật lao động, tính trợ cấp và xuất văn bản chuẩn NĐ 30/2020/NĐ-CP.
.DESCRIPTION
    Thực thi tuần tự 3 công cụ:
    1. labor_procedure_auditor.py: Kiểm tra 7 chốt chặn pháp lý theo BLLĐ 2019 và NĐ 145/2020/NĐ-CP.
    2. severance_settlement_calc.ts: Tính trợ cấp thôi việc, mất việc, phép năm và rủi ro bồi thường Điều 41.
    3. discipline_docs_nd30.js: Xuất Biên bản họp và Quyết định chấm dứt HĐLĐ khổ A4 chuẩn NĐ 30/2020/NĐ-CP.
.PARAMETER InputPath
    Đường dẫn tệp JSON hồ sơ vụ việc. Mặc định sử dụng templates/sample-discipline-case.json.
.PARAMETER OutDir
    Thư mục xuất văn bản HTML. Mặc định là thư mục output/.
.PARAMETER PythonPath
    Đường dẫn tệp thực thi Python 3.12+. Mặc định là python.
#>
[CmdletBinding()]
param(
    [string]$InputPath = "",
    [string]$OutDir = "",
    [string]$PythonPath = "python"
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $PSScriptRoot

if (-not $InputPath) {
    $InputPath = Join-Path $RepoRoot "templates\sample-discipline-case.json"
}
if (-not $OutDir) {
    $OutDir = Join-Path $RepoRoot "output"
}

Write-Host "=== [1/3] THẨM ĐỊNH 7 CHỐT CHẶN THỦ TỤC PHÁP LÝ ===" -ForegroundColor Cyan
& $PythonPath (Join-Path $PSScriptRoot "labor_procedure_auditor.py") --input $InputPath
if ($LASTEXITCODE -ne 0) {
    throw "labor_procedure_auditor.py thất bại với mã thoát $LASTEXITCODE"
}

Write-Host ""
Write-Host "=== [2/3] TÍNH TRỢ CẤP & RỦI RO BỒI THƯỜNG ĐIỀU 41 ===" -ForegroundColor Cyan
& node (Join-Path $PSScriptRoot "severance_settlement_calc.ts") --input $InputPath
if ($LASTEXITCODE -ne 0) {
    throw "severance_settlement_calc.ts thất bại với mã thoát $LASTEXITCODE"
}

Write-Host ""
Write-Host "=== [3/3] XUẤT BIÊN BẢN & QUYẾT ĐỊNH CHUẨN NĐ 30/2020/NĐ-CP ===" -ForegroundColor Cyan
& node (Join-Path $PSScriptRoot "discipline_docs_nd30.js") --input $InputPath --out-dir $OutDir
if ($LASTEXITCODE -ne 0) {
    throw "discipline_docs_nd30.js thất bại với mã thoát $LASTEXITCODE"
}
