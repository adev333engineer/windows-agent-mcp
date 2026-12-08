# Windows Agent MCP — Hardened Windows Desktop Automation MCP Server & Playbook

[![Python 3.12+](https://img.shields.io/badge/Python-3.12+-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![MCP](https://img.shields.io/badge/Protocol-MCP%20(22%20Tools)-6E40C9)](https://modelcontextprotocol.io/)
[![Windows 10/11](https://img.shields.io/badge/Platform-Windows%2010%2F11-0078D6?logo=windows&logoColor=white)](https://www.microsoft.com/windows)
[![Tests](https://img.shields.io/badge/Unit%20Tests-10%2F10%20Passing-brightgreen)](CustomWindowsMCP/tests/test_custom_windows_mcp.py)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> **Hardened, benchmarked fork & engineering research suite built on [`CursorTouch/Windows-MCP`](https://github.com/CursorTouch/Windows-MCP) (v0.9.1)** — adding a **Win32 window fast-path (`11s → ~1s`)**, **1:1 DPI-accurate screenshot fallback**, **Spanish Windows localization support**, **strict `WaitFor(element_enabled)`**, a **built-in Anti-Prompt-Injection Shield (`SecurityScan` + DOM/web quarantine)**, and a reusable **Antigravity Agent Skill (`windows-ia-control`)**.

[English Documentation](#-key-engineering-upgrades) · [Resumen en Español](#-resumen-en-español)

---

## Upstream Attribution

This project builds on and extends the MIT-licensed [`CursorTouch/Windows-MCP`](https://github.com/CursorTouch/Windows-MCP) (v0.9.1) by Jeomon George. All original MIT license terms and copyright notices are preserved in [LICENSE](LICENSE). Everything inside `CustomWindowsMCP/`, `Estrategias/`, `Pruebas/`, `Historial/`, and `skills/windows-ia-control/` represents controlled benchmarking, bug fixes, security hardening, and agent playbooks validated across **9 live experiments on Windows 11**.

---

## Key Engineering Upgrades

| Area | Upstream Issue Observed | Hardened Solution Implemented | Verified Result |
|---|---|---|---|
| **Prompt-Injection Defense** | Web `Scrape` and browser `Snapshot(use_dom=True)` returned raw untrusted text directly to the LLM context. | Added `infrastructure/prompt_injection_guard.py` + MCP tool #22 **`SecurityScan`**: strips hidden CSS/ARIA/HTML comments, removes Unicode smuggling (`U+E0000..U+E007F`, zero-width, BiDi Trojan Source), quarantines output in `<external_data>`, and flags GitHub/PowerShell payloads. | **`5.03 ms`** scan latency over MCP stdio; detected `CRITICAL` DOM/code injections live (Exp. 04, 06, 08). |
| **Win32 Window Fast-Path** | `App(mode="resize", name=...)` walked the full COM UIA desktop tree, taking **~11 s** per call. | Implemented `_window_from_hwnd_win32()`, `_list_windows_win32()`, and `win32gui.MoveWindow` fast-path in `desktop/service.py`. | **11 s → ~1 s** (focused) / **3–4 s** (named lookup) (Exp. 09). |
| **Screenshot & DPI Accuracy** | `Screenshot(region=...)` and `display=[0]` crashed with `ImportError: No module named 'cv2'` in `dxcam`; default cap scaled `1920x1200` down with `1.111111x` coordinate drift. | Added automatic `ImportError` fallback (`dxcam` → `mss`/`pillow`) in `desktop/screenshot.py` and native `1920x1200` 1:1 capture with pixel reference grids for non-UIA apps (Tkinter/Canvas). | Zero `cv2` crashes; **1:1 pixel accuracy** verified on WinForms & Tkinter (Exp. 04, 05). |
| **Strict `WaitFor(element_enabled)`** | Loose control matching could misclassify disabled/non-interactive controls. | Enforced interactive-node validation and `is_enabled` verification in `tools/input.py`. | Detected delayed WinForms button enable in **`0.17 s`** (Exp. 07). |
| **Localized OS (Spanish Windows)** | `App(mode="launch", name="Calculator")` timed out waiting for English title on Spanish Windows (`Calculadora`, `Bloc de notas`). | Fixed localized window-match resolution and documented language-neutral `WaitFor` strategies. | Clean window detection in **`0.16–0.23 s`** (Exp. 02, 05, 07, 09). |
| **Reusable Agent Playbook** | Agents repeatedly burned latency using slow `Type` or visual screenshots instead of direct OS/UIA primitives. | Packaged all verified rules into a drop-in Antigravity Agent Skill (`skills/windows-ia-control/SKILL.md` + 5 tactical guides). | Tool-cost hierarchy: `FileSystem/Registry` (<1s) > `Snapshot UIA` (~1s) > `Screenshot + Grid`. |

---

## Architecture: Hybrid Control & Untrusted-Data Quarantine

```mermaid
flowchart TD
    Agent["AI Agent (Antigravity / Claude / MCP Client)"] --> Policy["Control Policy & Shared User Guard\n(ControlStatus · USER_CONTROL Yield)"]
    Policy --> Direct["Tier 1 — Direct OS Tools (<1s)\nFileSystem · Registry · Process · PowerShell · Clipboard"]
    Policy --> UIA["Tier 2 — UI Automation (~1s)\nSnapshot(use_ui_tree) · MultiEdit · MultiSelect · WaitFor · Win32 Fast-Path"]
    Policy --> Vision["Tier 3 — 1:1 Visual Grid Fallback\nScreenshot(region + reference grid) for Tkinter / Canvas"]
    Policy --> Web["External Web / Browser DOM\nScrape · Snapshot(use_dom=True)"]

    Web --> Shield["Anti-Prompt-Injection Shield\n(Strip Hidden HTML/CSS · Strip Unicode Tags/BiDi · Pattern Risk Scorer)"]
    Shield --> Quarantine["Quarantined <external_data>\n+ [SECURITY_ALERT] + SecurityScan Tool"]
    Quarantine --> Agent
```

---

## Measured Benchmark Summary (9 Controlled Experiments)

- **Automated Unit Suite (`CustomWindowsMCP/tests/test_custom_windows_mcp.py`):** **10/10 PASSED** in `0.113s`.
- **MCP `stdio` End-to-End Benchmark (`Pruebas/benchmark_custom_mcp.py`):** cold handshake in `1739 ms`, **22 registered tools** classified cleanly under `control_policy.py`, live `SecurityScan` call in **`5.03 ms`**.
- **Real GUI Verification Harnesses Included:**
  - `Pruebas/test_winforms_uia.ps1` — Native Windows Forms UIA harness (`MultiEdit`, `MultiSelect` with `Ctrl`, delayed `WaitFor(element_enabled)`, annotated screenshot capture).
  - `Pruebas/test_native_ui.py` — Non-UIA Tkinter harness validating 1:1 region screenshots with `10×8` pixel reference grids, horizontal scroll, and safe `Type(clear=True)` protection.
  - `Pruebas/test_dom_security.html` — Live Edge browser DOM prompt-injection test page triggering `[SECURITY_ALERT]` and `risk=CRITICAL` quarantine.

---

## Repository Structure

```text
windows-agent-mcp/
├── CustomWindowsMCP/              # Hardened Windows-MCP server package (22 tools)
│   ├── windows_mcp/
│   │   ├── desktop/               # Win32 fast-path + safe screenshot fallback
│   │   ├── infrastructure/        # prompt_injection_guard.py & security core
│   │   ├── tools/                 # 22 MCP tools (incl. SecurityScan, WaitFor, MultiEdit)
│   │   └── ...
│   ├── tests/                     # 10/10 automated unit tests
│   ├── pyproject.toml             # Reproducible dependencies
│   └── run_custom_mcp.ps1         # Portable stdio MCP launcher
├── skills/windows-ia-control/     # Drop-in Antigravity Agent Skill + 5 reference guides
├── Estrategias/                   # Deep tactical playbooks (DPI, Forms, Windows, Security)
├── Pruebas/                       # Automated benchmark + WinForms, Tkinter & DOM harnesses
├── Historial/                     # Session-by-session engineering logs (Sessions 01–04)
├── CAPACIDADES.md                 # Full 22-tool verification matrix
├── EXPERIMENTOS.md                # Measured data from Experiments 01–09
├── MEJORAS.md                     # Evidence-backed optimization log
├── ERRORES_Y_SOLUCIONES.md        # Root-cause bug catalog & fixes
├── CONCLUSIONES.md                # Golden operational rules
└── ROADMAP.md                     # Next engineering milestones
```

---

## Quick Start

### 1. Install Dependencies (Windows 10/11, Python 3.12+)

```powershell
git clone https://github.com/adev333engineer/windows-agent-mcp.git
cd windows-agent-mcp\CustomWindowsMCP
uv sync --extra dev
```

*(Or with standard `pip`: `python -m venv .venv && .\.venv\Scripts\pip install -e ".[dev]"`)*

### 2. Run Automated Tests & MCP `stdio` Benchmark

```powershell
cd ..
uv run --project CustomWindowsMCP python Pruebas\benchmark_custom_mcp.py
```

### 3. Register in Your MCP Client (`mcp_config.json`)

```json
{
  "mcpServers": {
    "windows-mcp": {
      "command": "powershell.exe",
      "args": [
        "-NoProfile",
        "-ExecutionPolicy",
        "Bypass",
        "-File",
        "C:/path/to/windows-agent-mcp/CustomWindowsMCP/run_custom_mcp.ps1"
      ],
      "env": {
        "WINDOWS_MCP_MAX_IMAGE_SIZE": "1920x1200"
      }
    }
  }
}
```

### 4. Install the Companion Agent Skill

Copy `skills/windows-ia-control/` into `~/.gemini/config/skills/windows-ia-control/` (or your agent's `.agents/skills/` folder) so your AI agent automatically follows the low-latency tool hierarchy and prompt-injection safety guardrails.

---

## Resumen en Español

**Windows Agent MCP** es una versión endurecida, optimizada y medida experimentalmente sobre [`CursorTouch/Windows-MCP`](https://github.com/CursorTouch/Windows-MCP) (v0.9.1) junto con su base de conocimiento, benchmarks reproducibles y un **Agent Skill global (`windows-ia-control`)**:

- **Escudo Anti-Prompt-Injection integrado (`SecurityScan` + cuarentena `<external_data>`):** elimina HTML/CSS oculto y caracteres invisibles Unicode (*ASCII smuggling* / *Trojan Source BiDi*), y detecta payloads maliciosos en DOM web o repositorios GitHub en **`5.03 ms`**.
- **Aceleración Win32 Fast-Path:** reduce el redimensionamiento de ventanas (`App(resize)`) de **11 s a ~1 s** (ventana activa) o **3–4 s** por nombre sin recorrer todo el árbol COM UIA.
- **Capturas 1:1 con fallback automático:** resuelve el fallo `ImportError: cv2` en `dxcam`, elimina el reescalado de coordenadas (`1.111111x`) y valida rejillas visuales de referencia para apps sin árbol UIA (Tkinter/canvas).
- **Compatibilidad con Windows en español y 9 experimentos controlados:** incluye bancos de pruebas reproducibles en WinForms, Tkinter y Edge DOM, más **10/10 pruebas unitarias en verde**.

---

## License

MIT License — includes original upstream copyright for `CursorTouch/Windows-MCP` and derivative work copyright for `ADEV333`. See [LICENSE](LICENSE).
