# CAPACIDADES DE WINDOWS-MCP (v0.9.1)

Este documento clasifica las **21 herramientas** de `windows-mcp` disponibles en el entorno, separando estrictamente lo que ha sido **verificado experimentalmente**, lo **inspeccionado en el código/esquema** y lo que sigue **pendiente de prueba**.

---

## Leyenda de estado

- **[VERIFICADA EN VIVO]**: Ejecutada en esta sesión y observada su salida/error real.
- **[VERIFICADA EN CÓDIGO]**: Comportamiento confirmado mediante lectura directa del código Python de `windows_mcp 0.9.1`, pero sin ejecución directa de esa rama específica.
- **[PARCIAL]**: Probada en uno o varios modos; faltan otros modos o casos límite.
- **[NO PROBADA]**: Documentada en esquema JSON/código, pendiente de experimento controlado.

---

## 1. Percepción y Estado del Escritorio

| Herramienta | Estado | Capacidades comprobadas y observaciones |
|---|---|---|
| `ControlStatus` | **[VERIFICADA EN VIVO]** | Devuelve estado (`ready` / `user`), `generation`, `wait_seconds`, `enabled`, `policy` (`relaxed`), `idle_timeout_seconds` (`10.0`), `ui_busy`, `uia_worker`. Probado también `release=true` para devolver control al usuario. |
| `DisplayInventory` | **[VERIFICADA EN VIVO]** | Devuelve geometría de monitores, `work_area`, resolución (`1920x1200`), orientación, `effective_dpi` (`120`) y `scale` (`1.25`). |
| `Screenshot` | **[VERIFICADA EN VIVO]** | **En `CustomWindowsMCP` activo:** pantalla completa (`1920x1200`, escala `1:1`), `region=[...]`, `display=[0]` y rejilla `width_reference_line`/`height_reference_line` probados en vivo con backend `pillow`. Pendiente probar `save_path`. |
| `Snapshot` | **[VERIFICADA EN VIVO]** | **`use_vision=False, use_ui_tree=True`:** ~1s con `label` y coordenadas exactas. **`use_vision=True, save_path=...`:** ~1s, guarda PNG anotado (`216,500 B`). **`use_dom=True` en Edge:** `<1s`, extrae inputs/botones DOM e inserta `[SECURITY_ALERT]` ante riesgo `>= MEDIUM`. **`region=[...]`:** filtra por región (~6s si hay `DocumentControl` por expansión de nodos `word`). |

---

## 2. Entrada de Mouse y Teclado

| Herramienta | Estado | Capacidades comprobadas y observaciones |
|---|---|---|
| `Click` | **[VERIFICADA EN VIVO]** | Probados clic izquierdo por `loc` y por `label=<id>` (Edge DOM) y clic derecho (`button="right"`), en `~1s`. Pendiente probar `clicks=2`, `clicks=0` y `button="middle"`. |
| `Move` | **[VERIFICADA EN VIVO]** | Probado `drag=True` con `from_loc`, `loc` y `duration=0.25`. Con limpieza previa de selección (`Click`), seleccionó exactamente `"DA_PALABRA TERC"` en `Text` de Tkinter. Pendiente probar `drag=False` aislado. |
| `Type` | **[VERIFICADA EN VIVO]** | Probado con `label` y `loc`, `clear=True` en `EditControl` DOM (limpió con `Home, Shift+End, Backspace` y verificó readback `'DOM_NUEVO_OK'`), y `clear=True` en `PaneControl` sin UIA (emitió advertencia protectora y no borró). |
| `Scroll` | **[VERIFICADA EN VIVO]** | Probado vertical (`direction="up"`) y horizontal (`type="horizontal", direction="right"`, `xview` verificado en `7.47%`). |
| `Shortcut` | **[VERIFICADA EN VIVO]** | Probados `ctrl+a`, `ctrl+c`, `ctrl+end`, `ctrl+v`, `ctrl+s`, `ctrl+w`, `alt+f4`, `escape`. Todos respondieron en `<= 1s` (salvo `ctrl+w` al cerrar pestaña pesada ~5s). |
| `MultiSelect` | **[VERIFICADA EN VIVO]** | Probado con `locs` (`press_ctrl=False` en Tkinter, 3s) y con `labels` + `press_ctrl=True` en `ListBox` UIA nativo (2s, selección múltiple exacta). |
| `MultiEdit` | **[VERIFICADA EN VIVO]** | Probado con `locs` en Tkinter (2 campos en 5s) y con `labels` en `EditControl` UIA nativo (2 campos con clear + readback en 15s). |

---

## 3. Sincronización y Esperas

| Herramienta | Estado | Capacidades comprobadas y observaciones |
|---|---|---|
| `WaitFor` | **[VERIFICADA EN VIVO]** | Probados en vivo `active_window` (`0.16–0.23s`), `text_exists` con `use_dom=True` (`0.18s`), `element_enabled` en `ButtonControl` UIA (`0.17s`) y timeout controlado (`1.00s`). |
| `Wait` | **[VERIFICADA EN VIVO]** | Probada pausa de `2s` (`duration=2`, ejecutado en ~3s) para esperar temporizador visual sin UIA. Usar solo cuando no exista condición UIA observable para `WaitFor`. |

---

## 4. Ventanas, Aplicaciones y Sistema

| Herramienta | Estado | Capacidades comprobadas y observaciones |
|---|---|---|
| `App` | **[VERIFICADA EN VIVO]** | Probados todos los modos: `launch_executable` (`<1s`, ruta absoluta), `launch` (abrió `Calculadora` desde `"Calculator"`; corregida la detección localizada en `CustomWindowsMCP`), `switch` (`<1s`) y `resize` (**~1s** sin `name`, **~3-4s** con `name` vía fast-path Win32). |
| `Clipboard` | **[VERIFICADA EN VIVO]** | Probados `mode="get"` y `mode="set"` en `<1s`. Ideal para transferencia rápida de texto largo vía `Ctrl+V`. |
| `FileSystem` | **[PARCIAL]** | Probados `write`, `read`, `info` y `list` en `<1s`. Faltan `copy`, `move`, `delete`, `search` en vivo. |
| `Process` | **[VERIFICADA EN VIVO]** | Probados `mode="list"` (`limit=5, sort_by="memory"`, ~3s) y `mode="kill"` sobre proceso de prueba (`Terminated: powershell.exe (PID 21652)`). |
| `Registry` | **[VERIFICADA EN VIVO]** | Probados `list`, `set`, `get` y `delete` sobre `HKCU:\Software\WindowsIAControlTest` (`<1s` por operación) con limpieza completa. |
| `Scrape` | **[VERIFICADA EN VIVO]** | Probado con `use_sampling=False` (HTTP y `use_dom=True` en Edge) y por defecto (`use_sampling=True`). En `CustomWindowsMCP` activo, sanitiza HTML/comentarios ocultos y envuelve la salida en `[UNTRUSTED_EXTERNAL_DATA ...]` + `<external_data>`. |
| `SecurityScan` | **[VERIFICADA EN VIVO]** | Herramienta #22 añadida en `CustomWindowsMCP`. Probada en vivo en `mode="text"` sobre payload GitHub/PowerShell (`risk=CRITICAL`, 3 hallazgos detectados) y en unit tests con `mode="file"`. |
| `PowerShell` | **[VERIFICADA EN CÓDIGO]** | Ejecuta comandos PowerShell con `timeout` (def. 30s) y `max_output` (def. 20000). **[NO PROBADA]** como herramienta MCP directa (se usó el shell del entorno para inspección). |
| `Notification` | **[VERIFICADA EN CÓDIGO]** | Envía notificaciones toast de Windows opcionalmente asociadas a un `AppUserModelID`. **[NO PROBADA]** para no interrumpir al usuario. |
