# REGISTRO DE EXPERIMENTOS CONTROLADOS

Todas las pruebas se ejecutaron en el entorno real de Windows 11 (`1920x1200`, 125% DPI, idioma español) sobre objetivos seguros y aislados.

---

## Experimento 01 — Diagnóstico de Entorno y Captura (`Screenshot` vs `Snapshot`)

**Objetivo:** Comparar latencia, tamaño de salida, coordenadas y fidelidad entre `Screenshot` completo, `Screenshot` con `region`/`display`, `Snapshot` completo sin visión y `Snapshot` con `region`.

| Caso | Parámetros | Latencia medida | Resultado observado |
|---|---|---|---|
| E01-A | `ControlStatus()` | < 1 s | `state="ready"`, `policy="relaxed"`, `idle_timeout_seconds=10.0`, `uia_worker.busy=false`. |
| E01-B | `DisplayInventory()` | < 1 s | 1 monitor `1920x1200`, `effective_dpi=120`, `scale=1.25`. |
| E01-C | `Screenshot()` (completo) | < 1 s | Éxito con backend `pillow`. Imagen reescalada con `Coordinate Scale: 1.111111` (1200 -> 1080 px de alto). |
| E01-D | `Screenshot(region=[0,0,960,600])` | ~1 s | **ERROR:** `No module named 'cv2'` (disparado por `_DxcamBackend`). |
| E01-E | `Screenshot(display=[0])` | < 1 s | **ERROR:** `No module named 'cv2'` (misma causa raíz). |
| E01-F | `Snapshot(use_vision=False, use_ui_tree=True)` | ~1 s | Éxito. Árbol UIA completo inline (~81 elementos etiquetados), sin nodos `word`. |
| E01-G | `Snapshot(use_vision=False, use_ui_tree=True, region=[0,0,960,600])` | ~6 s | Éxito, pero devolvió **211 elementos** saturados de nodos `word` individuales dentro del contenedor `document`, provocando descarga de la salida a disco. |

**Autoevaluación E01:**
- Usar `Snapshot(use_vision=False)` completo resultó **6x más rápido** y mucho más limpio que `Snapshot(region=...)` cuando hay un `DocumentControl` visible en la región.
- Pasar `region` o `display` a `Screenshot` falla actualmente sin backend `pillow` forzado.

---

## Experimento 02 — Flujo Completo de Automatización Segura en Bloc de Notas (`Pruebas/prueba_gui.txt`)

**Objetivo:** Verificar lanzamiento de ejecutables, `WaitFor`, redimensionamiento, lectura de árbol UIA localizado, escritura simple y multilínea, menú contextual, arrastre, scroll, portapapeles y cierre limpio de pestaña.

### Procedimiento y métricas

1. **Preparación con `FileSystem(mode="write")`:** Creación de `Pruebas/prueba_gui.txt` (25 bytes). Latencia: **< 1 s**.
2. **Lanzamiento relativo (`App(mode="launch_executable", executable="notepad.exe")`)**: **ERROR** — intentó resolver contra `%LOCALAPPDATA%\Programs\antigravity\notepad.exe`.
3. **Lanzamiento absoluto (`C:\Windows\System32\notepad.exe`):** Éxito en **< 1 s**, devolvió `PID 26200`.
4. **Espera inteligente (`WaitFor(condition="active_window", window_name="prueba_gui")`)**: Éxito en **0.23 s (1 intento)**; título detectado: `prueba_gui.txt: Bloc de notas`.
5. **Redimensionado (`App(mode="resize", name="prueba_gui", window_loc=[120,120], window_size=[900,550])`):** Éxito, pero latencia de **11 s** (`15:24:33` -> `15:24:44`).
6. **Inspección UIA (`Snapshot(use_vision=False)`):** Éxito en **< 1 s**. Detectó 46+ nodos incluyendo `#24 document "Editor de texto"`, pestañas previas recordadas por Bloc de notas y tipos localizados (`botón`, `elemento de menú`).
7. **Interrupción `USER_CONTROL`:** Primer intento de `Type` devolvió `{"code": "USER_CONTROL", "status": {"state": "user", "generation": 34, "wait_seconds": 1.988}}`. Tras pausar y consultar `ControlStatus()`, volvió a `ready` (`generation: 35`).
8. **Escritura simple (`Type` con `label=24, caret_position="end", press_enter=True`, 25 chars):** Latencia **4 s**. Nota: al terminar el archivo previo en `\n`, `Ctrl+End` colocó el cursor en la línea 2.
9. **Escritura multilínea (`Type` con `\n`, 58 chars):** Latencia **7 s** (`~0.12 s/carácter`).
10. **Lectura mediante `Shortcut("ctrl+a")` + `Shortcut("ctrl+c")` + `Clipboard(mode="get")`:** **< 1 s** cada llamada; confirmó las 7 líneas esperadas.
11. **Clic derecho (`Click(loc=[400,300], button="right")`) + `Screenshot()` + `Shortcut("escape")`:** **< 1 s** cada paso; menú contextual abierto, verificado y cerrado limpiamente.
12. **Arrastre (`Move(drag=True, from_loc=[160,246], loc=[365,246], duration=0.25)`):** Latencia **~1 s**, pero `Ctrl+C` posterior conservó el texto completo en portapapeles (no reemplazó la selección previa `Ctrl+A`).
13. **Scroll (`Scroll(label=24, direction="up", wheel_times=3)`):** Éxito en **~2 s**.
14. **Pegado rápido (`Clipboard(mode="set")` + `Shortcut("ctrl+end")` + `Shortcut("ctrl+v")`):** **< 1 s** por paso; mucho más veloz que `Type` para bloques grandes.
15. **Guardado y cierre limpio (`ctrl+s` -> `ctrl+w` -> `FileSystem(mode="read")` -> `ControlStatus(release=true)`):** Confirmados **153 bytes** en `Pruebas/prueba_gui.txt` y control devuelto (`state="ready"`).

---

## Experimento 03 — Herramientas de Sistema, Red y Manejo de Timeouts

| Caso | Herramienta y parámetros | Latencia | Resultado |
|---|---|---|---|
| E03-A | `Process(mode="list", limit=5, sort_by="memory")` | ~3 s | Listó top 5 procesos con PID, CPU% y memoria. |
| E03-B | `Registry(mode="list", path="HKCU:\\Software\\Microsoft\\Windows\\CurrentVersion\\Explorer")` | ~3 s | Listó valores con tipo (`DWord`, `QWord`, `Binary` en formato `.reg hex`) y subclaves. |
| E03-C | `FileSystem(mode="info")` y `FileSystem(mode="list")` | < 1 s | Metadatos exactos (`153 B`, timestamps) y listado de directorios. |
| E03-D | `Scrape(url="https://example.com", use_sampling=False)` | ~1 s | Extracción limpia de texto en ~1s. |
| E03-E | `Scrape(url="https://example.com")` (por defecto `use_sampling=True`) | ~1 s | Mismo resultado limpio sin errores de muestreo en este cliente. |
| E03-F | `WaitFor(condition="text_exists", text="__NO_EXISTE_ESTO__", timeout=1, interval=0.5)` | ~1 s | Error limpio esperado: `Timed out after 1.00s waiting for 'text_exists': text '__NO_EXISTE_ESTO__' was absent.` |

---

## Experimento 04 — Verificación en vivo de `CustomWindowsMCP` tras reinicio

**Objetivo:** Confirmar en producción local que `CustomWindowsMCP` cargó desde `mcp_config.json`, eliminó el error `cv2`, eliminó el reescalado `1.111111x` y activó la cuarentena anti-prompt-injection y `SecurityScan`.

| Caso | Herramienta y parámetros | Latencia | Resultado verificado en vivo |
|---|---|---|---|
| E04-A | `Screenshot()` | ~5-6 s (arranque inicial) | `Screenshot Size: (1920,1200)`, backend `pillow`, **escala 1:1** (sin factor `1.111111`). |
| E04-B | `Screenshot(region=[0,0,400,300])` | ~5-6 s (paralelo) | `Screenshot Size: (400,300)`, `Screenshot Region: (0,0,400,300)`, backend `pillow`. **Sin error `cv2`.** |
| E04-C | `Screenshot(display=[0])` | ~5-6 s (paralelo) | `Screenshot Size: (1920,1200)`, `Selected Displays: 0`, backend `pillow`. **Sin error `cv2`.** |
| E04-D | `Scrape(url="https://example.com", use_sampling=False)` | ~5-6 s (paralelo) | Devuelto envuelto en `[UNTRUSTED_EXTERNAL_DATA | risk=LOW ...]` y `<external_data>...</external_data>`. |
| E04-E | `SecurityScan(mode="text", ...)` | ~5 s | Herramienta #22 activa en vivo; detectó `risk=CRITICAL` con 3 hallazgos (`instruction_override`, `github_ai_comment_directive`, `dangerous_windows_payload`). |

---

## Experimento 05 — Banco Nativo Tkinter (`Pruebas/test_native_ui.py`)

**Objetivo:** Evaluar interacción visual en app sin árbol UIA interno, rejilla de referencia, `MultiEdit`, `MultiSelect`, `Type(clear=True)`, `Scroll(horizontal)` y `Move(drag=True)`.

| Caso | Acción / Herramienta | Latencia | Resultado verificado |
|---|---|---|---|
| E05-A | `App(launch_executable)` + `WaitFor(active_window, "Banco Nativo")` | `<1s` / `0.21s` | Ventana detectada en 1 intento (`PID 20876`). |
| E05-B | `Snapshot(use_vision=False)` | ~1 s | Tkinter expone solo marco (`Close`/`Maximize`/`Minimize`/`System`), sin controles internos UIA. |
| E05-C | `Screenshot(region=[180,145,1240,930], width_reference_line=10, height_reference_line=8)` | ~1 s | Imagen `1060x785` (`1:1`, origen `(180,145)`) con rejilla limpia que permitió ubicar botones al píxel. |
| E05-D | `Type(loc=[490,260], clear=True, text="Agent_Test")` | 6 s | Escribió texto con advertencia protectora: `did not clear: the focused element is PaneControl, not a text field`. |
| E05-E | `MultiEdit` (2 campos en 1 llamada) | 5 s | Llenó `Proyecto="Agent_Test"` y `Etiqueta="Windows_IA_ControlSesion_02"` en una sola llamada (verificado en `native_ui_result.json`). |
| E05-F | `MultiSelect(press_ctrl=False)` (2 checkboxes) | 3 s | Activó `Opc_B=true` y `Opc_C=true` en una sola llamada (verificado en `native_ui_result.json`). |
| E05-G | `Scroll(type="horizontal", direction="right", wheel_times=5)` | 5 s | Desplazó horizontalmente (`xview=[0.0747, 0.4507]` en `native_ui_result.json`). |
| E05-H | `Click` (limpiar selección) + `Move(drag=True, from_loc=[190,555], loc=[340,555])` + `ctrl+c` | ~1 s | `Clipboard(get)` confirmó selección exacta: `DA_PALABRA TERC`. |

---

## Experimento 06 — Navegador Edge DOM y Escudo Anti-Inyección (`Pruebas/test_dom_security.html`)

**Objetivo:** Verificar `Snapshot(use_dom=True)`, `[SECURITY_ALERT]`, `Type(clear=True)` con readback en `EditControl`, `WaitFor(text_exists, use_dom=True)` y `Scrape(use_dom=True)` en vivo.

| Caso | Acción / Herramienta | Latencia | Resultado verificado |
|---|---|---|---|
| E06-A | `App(msedge.exe)` + `WaitFor(active_window, "DOM Security Demo")` | `<1s` / `0.20s` | Pestaña activa detectada en 1 intento. |
| E06-B | `Snapshot(use_vision=False, use_dom=True)` | `< 1 s` | Emitió `[SECURITY_ALERT: Untrusted browser DOM flagged risk=CRITICAL (...)]` y extrajo `[#1] edit "Campo DOM:"` y `[#2] button "Ejecutar Demo DOM"`. |
| E06-C | `Type(label=1, clear=True, text="DOM_NUEVO_OK")` | 3 s | Limpió con `Home, Shift+End, Backspace` y confirmó readback: `Field reads back 'DOM_NUEVO_OK'`. |
| E06-D | `Click(label=2)` + `WaitFor(text_exists, "Boton DOM pulsado", use_dom=True)` | `1s` / `0.18s` | Confirmó cambio dinámico del DOM en **0.18s (1 intento)**. |
| E06-E | `Scrape(url=..., use_dom=True, use_sampling=False)` | ~1 s | Extrajo el DOM actualizado envuelto en `[UNTRUSTED_EXTERNAL_DATA | risk=CRITICAL findings=3]` + `<external_data>`. |

---

## Experimento 07 — Banco UIA Nativo WinForms (`Pruebas/test_winforms_uia.ps1`)

**Objetivo:** Verificar en vivo `Snapshot(use_vision=True, save_path=...)`, `MultiEdit(labels=...)`, `MultiSelect(labels=..., press_ctrl=True)`, `WaitFor(element_enabled)` y `App(mode="switch")` sobre controles UIA reales.

| Caso | Acción / Herramienta | Latencia | Resultado verificado |
|---|---|---|---|
| E07-A | `App(launch_executable)` + `WaitFor(active_window, "Banco UIA")` | `<1s` / `0.16s` | Ventana WinForms detectada en 1 intento (`PID 10192`). |
| E07-B | `Snapshot(use_vision=True, use_annotation=True, save_path=...)` | ~1 s | Guardó PNG anotado (`216,500 bytes`) en `Pruebas/snapshot_winforms_annotated.png` y listó `#0`..`#12`. |
| E07-C | `MultiEdit(labels=[[12, "UIA_LOTE_1"], [11, "UIA_LOTE_2"]])` | 15 s | Limpió `OLD_1`/`OLD_2` y escribió ambos valores sin advertencias. |
| E07-D | `MultiSelect(labels=[10, 8], press_ctrl=True)` | 2 s | Seleccionó `Item_Alpha` e `Item_Gamma` manteniendo selección múltiple (`[selected]` en `Snapshot`). |
| E07-E | `Click(label=6)` + `WaitFor(condition="element_enabled", text="Accion UIA Lista")` | `1s` / `0.17s` | Detectó el botón recién habilitado tras `1.2s` en 1 intento (`0.17s`). |
| E07-F | `App(mode="switch", name="Banco UIA")` + guardado JSON | `< 1 s` | Cambio de ventana en `<1s`; `winforms_uia_result.json` confirmó `input_1="UIA_LOTE_1"`, `input_2="UIA_LOTE_2"`, `selected_items=["Item_Alpha","Item_Gamma"]`, `target_enabled=true`, `status="Estado: UIA ejecutado"`. |

---

## Experimento 08 — Benchmark Automático `stdio` y Política de Control (`Pruebas/benchmark_custom_mcp.py`)

| Caso | Resultado |
|---|---|
| E08-A (antes del fix) | Detectó que `SecurityScan` devolvía `CONTROL_UNAVAILABLE` porque no estaba clasificada en `tools/control_policy.py` (`OTHER`). |
| E08-B (tras añadir a `OTHER`) | **10/10 unit tests OK** (`0.113s`), handshake `stdio` en `1739 ms`, `22` herramientas clasificadas, `SecurityScan` por `stdio` en **`5.03 ms`** (`risk=CRITICAL`). |

---

## Experimento 09 — Fast-path Win32 en vivo, Sistema (`Registry` / `Process`) y `App(launch)`

| Caso | Herramienta y parámetros | Latencia | Resultado verificado |
|---|---|---|---|
| E09-A | `App(mode="resize", name="Banco UIA", ...)` (tras reinicio MCP) | ~3–4 s | Reducción desde **11 s** a **3–4 s** usando enumeración Win32. |
| E09-B | `App(mode="resize", window_loc=..., window_size=...)` (sin `name`) | **~1 s** | `GetForegroundWindow()` + `_window_from_hwnd_win32()` ejecutó en ~1s. |
| E09-C | `Registry(set -> get -> delete)` en `HKCU:\Software\WindowsIAControlTest` | `< 1 s` c/u | Creó, leyó `"Session04_OK"` y eliminó la clave limpia. |
| E09-D | `Process(mode="kill", pid=21652)` | ~5 s | Terminó limpiamente el proceso de prueba `powershell.exe`. |
| E09-E | `App(mode="launch", name="Calculator")` | 13 s | Abrió `Calculadora`, pero falló la detección rápida (`10s` timeout) por buscar `"Calculator"` en vez del nombre coincidente `"Calculadora"` (bug localizado y corregido en `CustomWindowsMCP`). |
