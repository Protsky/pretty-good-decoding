# Installazione idempotente per Windows: installa solo cio' che manca.
# Uso (dalla cartella del repository):  powershell -ExecutionPolicy Bypass -File research\setup_windows.ps1
# Scritto su macOS, provato su Windows 11 il 4/12/2026 (Python 3.12, Ryzen 7 9800X3D): funziona, con la correzione della cache sotto.

$ErrorActionPreference = "Stop"
$Repo = Split-Path -Parent $PSScriptRoot
Set-Location $Repo
function Refresh-Path { $env:Path = [Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [Environment]::GetEnvironmentVariable("Path","User") }
function Have($cmd) { return [bool](Get-Command $cmd -ErrorAction SilentlyContinue) }

Write-Host "== 1/5 Git"
if (-not (Have git)) { winget install --id Git.Git -e --silent --accept-source-agreements --accept-package-agreements; Refresh-Path }
git config --global core.longpaths true   # Mathlib ha percorsi lunghi

Write-Host "== 2/5 Python >= 3.12"
$py = $null
foreach ($c in @("py -3.14","py -3.13","py -3.12","python")) {
  try { $v = & cmd /c "$c -c `"import sys;print(sys.version_info[:2]>=(3,12))`"" 2>$null; if ($v -eq "True") { $py = $c; break } } catch {}
}
if (-not $py) {
  winget install --id Python.Python.3.13 -e --silent --accept-source-agreements --accept-package-agreements; Refresh-Path; $py = "py -3.13"
}
Write-Host "   uso: $py"

Write-Host "== 3/5 Ambiente .venv e librerie"
if (-not (Test-Path ".venv\Scripts\python.exe")) { & cmd /c "$py -m venv .venv" }
& .venv\Scripts\python.exe -m pip install --upgrade pip
& .venv\Scripts\python.exe -m pip install -r requirements.txt sympy mpmath hypothesis scikit-image z3-solver
& .venv\Scripts\python.exe -c "import numpy, scipy, numba, PIL, sympy, mpmath, hypothesis, skimage, z3; print('librerie ok')"

Write-Host "== 4/5 Lean 4 (elan)"
$elan = Join-Path $env:USERPROFILE ".elan\bin\elan.exe"
if (-not (Test-Path $elan)) {
  $tmp = Join-Path $env:TEMP "elan_setup"; New-Item -ItemType Directory -Force $tmp | Out-Null
  Invoke-WebRequest -UseBasicParsing "https://github.com/leanprover/elan/releases/latest/download/elan-x86_64-pc-windows-msvc.zip" -OutFile "$tmp\elan.zip"
  Expand-Archive -Force "$tmp\elan.zip" $tmp
  & "$tmp\elan-init.exe" -y --default-toolchain none
}
$env:Path = (Join-Path $env:USERPROFILE ".elan\bin") + ";" + $env:Path

Write-Host "== 5/5 Mathlib (cache precompilata, alcuni GB)"
Push-Location "research\FORMAL_VERIFICATION\lean\pgdproofs"
# Provato su Windows il 4/12/2026: al primo tentativo clang si e' bloccato compilando lo strumento di cache
# (codice 3236495362) e `lake build` ha iniziato a compilare tutta Mathlib (ore). Quindi: ripetere e non compilare senza cache.
$ok = $false
foreach ($t in 1..3) { lake exe cache get; if ($LASTEXITCODE -eq 0) { $ok = $true; break }; Write-Host "   cache: tentativo $t fallito, riprovo" }
if (-not $ok) { throw "Cache Mathlib non scaricata: non compilo Mathlib da sorgente. Riprovare 'lake exe cache get'." }
lake build
Pop-Location

Write-Host "Ambiente pronto. Python: .venv\Scripts\python.exe   Lean: lake (in research\FORMAL_VERIFICATION\lean\pgdproofs)"
