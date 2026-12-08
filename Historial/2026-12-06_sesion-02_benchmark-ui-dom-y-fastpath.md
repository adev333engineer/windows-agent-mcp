# Historial — Sesión 02 (2026-12-06)

**Tema:** Optimización Win32 fast-path para `App(resize/switch)`, pruebas en vivo de `MultiEdit`, `MultiSelect`, `Type(clear=True)`, `Scroll(horizontal)`, `Move(drag=True)`, rejilla visual y escudo anti-prompt-injection en DOM real de Microsoft Edge.

---

## Cronología de acciones ejecutadas

1. **Análisis e implementación de fast-path Win32 en `CustomWindowsMCP`:**
   - Identificado en `desktop/service.py` que tanto `_find_window_by_name` como `get_active_window()` invocaban `get_windows()` (IPC COM UIA sobre todas las ventanas del escritorio), explicando los `11 s` medidos en Sesión 01.
   - Implementados `_window_from_hwnd_win32()`, `_list_windows_win32()` y `win32gui.MoveWindow` en `resize_app()`.
   - Verificado mediante unit test dedicado (`10/10 OK en 0.115s`), el cual detectó y permitió corregir previamente dos detalles (`is_browser` obligatorio en `Window` y uso de `ctypes.windll.user32.IsZoomed` en lugar de `win32gui.IsZoomed`).
2. **Experimento 05 — Banco Nativo Tkinter (`Pruebas/test_native_ui.py`):**
   - Comprobado que Tkinter no expone widgets internos al árbol UIA (solo `PaneControl` + barra de título).
   - Usado `Screenshot(region=[180,145,1240,930])` y rejilla (`width_reference_line=10, height_reference_line=8`) con precisión exacta.
   - Verificados en vivo: protección de `Type(clear=True)` sobre `PaneControl`, `MultiEdit` (2 campos en 5s en 1 llamada), `MultiSelect(press_ctrl=False)` (2 checkboxes en 1 llamada), `Scroll(type="horizontal")` (`xview` desplazado al `7.47%`), `Move(drag=True)` (`DA_PALABRA TERC` copiado con exactitud) y validación determinista en `Pruebas/native_ui_result.json`.
3. **Experimento 06 — DOM real en Microsoft Edge (`Pruebas/test_dom_security.html`):**
   - Lanzado Edge en nueva pestaña; detectado en `0.20s` con `WaitFor(active_window)`.
   - `Snapshot(use_dom=True)` detectó el payload simulado y emitió **`[SECURITY_ALERT: risk=CRITICAL ...]`** arriba del árbol DOM, mientras el `<div style="display:none">` ni siquiera fue expuesto.
   - `Type(label=1, clear=True)` limpió el `EditControl` con `Home, Shift+End, Backspace` y verificó readback `'DOM_NUEVO_OK'`.
   - `Click(label=2)` + `WaitFor(text_exists, use_dom=True)` completado en `0.18s`.
   - `Scrape(use_dom=True, use_sampling=False)` extrajo el DOM actualizado en vivo envuelto en `[UNTRUSTED_EXTERNAL_DATA | risk=CRITICAL findings=3]` + `<external_data>`.
   - Cerrada únicamente la pestaña de prueba (`ctrl+w`) y liberado control (`ControlStatus(release=true)`).
