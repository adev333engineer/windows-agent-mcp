$ErrorActionPreference = "Stop"
$forkRoot = Split-Path -Parent $MyInvocation.MyCommand.Path

$env:PYTHONPATH = $forkRoot
if (-not $env:WINDOWS_MCP_SCREENSHOT_BACKEND) {
    $env:WINDOWS_MCP_SCREENSHOT_BACKEND = "auto"
}

# Portable Python interpreter resolution:
# 1. Explicit override via $env:WINDOWS_MCP_PYTHON
# 2. Local project virtual environment (.venv\Scripts\python.exe)
# 3. `uv run --project <forkRoot>`
# 4. System `python` on PATH
$pythonExe = $null
if ($env:WINDOWS_MCP_PYTHON -and (Test-Path $env:WINDOWS_MCP_PYTHON)) {
    $pythonExe = $env:WINDOWS_MCP_PYTHON
} elseif (Test-Path (Join-Path $forkRoot ".venv\Scripts\python.exe")) {
    $pythonExe = Join-Path $forkRoot ".venv\Scripts\python.exe"
}

if ($pythonExe) {
    & $pythonExe -m windows_mcp serve --transport stdio
} elseif (Get-Command uv -ErrorAction SilentlyContinue) {
    & uv run --project $forkRoot python -m windows_mcp serve --transport stdio
} elseif (Get-Command python -ErrorAction SilentlyContinue) {
    & python -m windows_mcp serve --transport stdio
} else {
    throw "No Python interpreter or 'uv' found. Run 'uv sync' inside CustomWindowsMCP or set WINDOWS_MCP_PYTHON."
}
