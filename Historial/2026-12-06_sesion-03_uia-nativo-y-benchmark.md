# Historial — Sesión 03 (2026-12-06)

**Tema:** Pruebas en vivo sobre UIA nativo (`System.Windows.Forms`), `Snapshot(use_vision=True, save_path=...)`, `MultiEdit(labels=...)`, `MultiSelect(labels=..., press_ctrl=True)`, `WaitFor(element_enabled)`, `App(switch)` y suite automática de regresiones `stdio`.

---

## Cronología de acciones ejecutadas

1. **Banco UIA nativo (`Pruebas/test_winforms_uia.ps1` — Experimento 07):**
   - Creada app WinForms con `TextBox` (`EditControl`), `ListBox` `MultiExtended` (`ListItemControl`) y `Button` con habilitación diferida (`1.2s`).
   - Verificado `WaitFor(active_window, "Banco UIA")` en `0.16s`.
   - Verificado `Snapshot(use_vision=True, use_annotation=True, save_path=...)` guardando PNG de `216,500 B` y listando etiquetas `#0`..`#12`.
   - Comprobado `MultiEdit(labels=[[12, "UIA_LOTE_1"], [11, "UIA_LOTE_2"]])` sin advertencias (`15s` con clear + readback UIA).
   - Comprobado `MultiSelect(labels=[10, 8], press_ctrl=True)` seleccionando `Item_Alpha` e `Item_Gamma` simultáneamente en `2s`.
   - Comprobado `WaitFor(condition="element_enabled", text="Accion UIA Lista")` en `0.17s` tras pulsar `"Activar Boton UIA"`.
   - Comprobado `App(mode="switch", name="Banco UIA")` en `<1s` y verificado resultado completo en `Pruebas/winforms_uia_result.json`.
2. **Benchmark automático y hallazgo de `control_policy.py` (Experimento 08):**
   - Creado `Pruebas/benchmark_custom_mcp.py` con ejecución de tests unitarios + prueba real `stdio` (`initialize`, `tools/list`, `tools/call` de `SecurityScan`).
   - La primera corrida detectó que `SecurityScan` devolvía `CONTROL_UNAVAILABLE` en `stdio` aislado porque faltaba clasificarla en `OTHER` dentro de `tools/control_policy.py`.
   - Añadido `"SecurityScan"` a `OTHER` en `control_policy.py` y cobertura en `test_custom_windows_mcp.py` (`names - CLASSIFIED_TOOLS == set()`).
   - Nueva ejecución exitosa: **10/10 unit tests**, **22 herramientas**, arranque `1739 ms`, `SecurityScan` por `stdio` en **`5.03 ms`** con detección `risk=CRITICAL`.
