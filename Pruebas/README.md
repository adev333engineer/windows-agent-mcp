# Carpeta de Pruebas Controladas

Esta carpeta almacena archivos seguros y aislados utilizados para comprobar capacidades de Windows-MCP sin afectar archivos personales ni configuraciones del sistema.

## Artefactos actuales

- **`prueba_gui.txt`**: Archivo de prueba usado en el Experimento 02 (Bloc de notas).
- **`test_native_ui.py`** y **`native_ui_result.json`**: Banco Tkinter aislado y su salida JSON verificada en el Experimento 05 (`MultiEdit`, `MultiSelect`, `Scroll` horizontal, `Type(clear=True)` en `PaneControl`, `Move(drag=True)` y rejilla visual).
- **`test_dom_security.html`**: Página HTML local con controles DOM y payload simulado para verificar `Snapshot(use_dom=True)`, `[SECURITY_ALERT]`, `Type(clear=True)` con readback y `Scrape(use_dom=True)` en Microsoft Edge (Experimento 06).
- **`test_winforms_uia.ps1`**, **`winforms_uia_result.json`** y **`snapshot_winforms_annotated.png`**: Banco WinForms UIA nativo usado en el Experimento 07 (`Snapshot(use_vision=True, save_path=...)`, `MultiEdit(labels=...)`, `MultiSelect(labels=..., press_ctrl=True)`, `WaitFor(element_enabled)` y `App(switch)`).
- **`benchmark_custom_mcp.py`** y **`benchmark_report.json`**: Suite automática de regresiones unitarias + handshake y llamada `stdio` real a `CustomWindowsMCP` (Experimento 08).
