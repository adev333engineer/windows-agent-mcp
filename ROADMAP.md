# ROADMAP DE MEJORA CONTINUA

## Estado actual: Sesiones 01, 02, 03 y 04 completadas (2026-12-06)

---

## Corto plazo (Sesión 02 — Validación de capacidades restantes)

- [x] **P01 — Activar `CustomWindowsMCP` en `mcp_config.json`:** Aprobado y aplicado con backup en `Backups/mcp_config.backup.2026-12-06.json` (incluye `WINDOWS_MCP_MAX_IMAGE_SIZE=1920x1200`).
- [x] **P01a — Verificación en vivo tras recarga MCP:** Comprobado en vivo tras reinicio: `Screenshot()` en `1920x1200` (escala `1:1`), `Screenshot(region=[0,0,400,300])` y `Screenshot(display=[0])` sin error `cv2`, `Scrape` con cuarentena `[UNTRUSTED_EXTERNAL_DATA]` y `SecurityScan` detectando riesgo `CRITICAL`.
- [x] **P01b — Optimizar `App(mode="resize", name=...)` en `CustomWindowsMCP`:** Implementado fast-path Win32 (`_window_from_hwnd_win32` + `_list_windows_win32` + `win32gui.MoveWindow`) eliminando llamadas UIA en `resize_app` y `_find_window_by_name` (`10/10` unit tests OK). Pendiente medir latencia en vivo tras próxima recarga del servidor MCP.
- [x] **P02 — Analizar `App(mode="resize")` sin `name` vs con `name`:** Inspección del código reveló que `get_active_window()` también llamaba a `get_windows()` UIA; corregido en el fast-path Win32 (`GetForegroundWindow()` + `_window_from_hwnd_win32`).
- [x] **P03 — Prueba controlada de `MultiEdit` y `MultiSelect`:** Verificados en vivo en `Pruebas/test_native_ui.py` (2 campos en 5s y 2 checkboxes en 3s, confirmados en `native_ui_result.json`).
- [x] **P04 — Prueba de `Type(clear=True)` y readback en `EditControl`:** Comprobado en vivo en Edge DOM (`Cleared EditControl ... Field reads back 'DOM_NUEVO_OK'`) y comportamiento protector en `PaneControl` sin UIA.
- [x] **P05 — Prueba de `Move(drag=True)` tras deselección limpia y `Scroll(type="horizontal")`:** Ambos verificados en vivo (`DA_PALABRA TERC` en portapapeles y `xview=0.0747` en JSON).

## Mediano plazo (Sesión 03+ — Capacidades avanzadas y scripts auxiliares)

- [x] **P06 — Prueba de `Snapshot(use_dom=True)` y `Scrape(use_dom=True)`:** Validado en Edge sobre `Pruebas/test_dom_security.html` (`<1s`, `[SECURITY_ALERT]` + cuarentena `[UNTRUSTED_EXTERNAL_DATA]`).
- [x] **P07 — Prueba de rejilla (`width_reference_line` / `height_reference_line`):** Validada en `Screenshot(region=...)` sobre Tkinter (`10x8`), logrando precisión exacta al píxel en apps sin UIA.
- [x] **P08 — Medir en vivo el fast-path Win32 de `App(mode="resize")`:** Bajó de `11s` a **`~3-4s`** con `name` y **`~1s`** sin `name`. *(Pendiente perfilado opcional con `WINDOWS_MCP_PROFILE_SNAPSHOT=true`).*
- [x] **P09 — Probar `Snapshot(use_vision=True)` con `save_path`, `MultiEdit(labels=...)` y `MultiSelect(labels=..., press_ctrl=True)` sobre controles UIA:** Verificados todos en vivo en `Pruebas/test_winforms_uia.ps1` (`winforms_uia_result.json` + `snapshot_winforms_annotated.png`).
- [x] **P10 — Biblioteca de utilidades de proyecto:** Creado `Pruebas/benchmark_custom_mcp.py` con suite unitaria (`10/10 OK`) + benchmark real `stdio` MCP (`benchmark_report.json`, `SecurityScan` en `4.76 ms`).
- [x] **P11 — Probar `App(mode="launch")`, `Process(kill)` y `Registry(set/get/delete)`:** Verificados en vivo; detectado y corregido bug de localización UWP en `App(mode="launch")`. *(Solo `Notification` se omitió para no mostrar toasts innecesarios en tu escritorio).*
- [x] **P12 — Instalar el Skill global `windows-ia-control`:** Instalado en `%USERPROFILE%\.gemini\config\skills\windows-ia-control\SKILL.md` (junto con `references/*.md`) con aprobación del usuario. Toda nueva conversación en cualquier workspace hereda tanto `CustomWindowsMCP` como el playbook completo.
