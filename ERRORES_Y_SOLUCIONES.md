# ERRORES ENCONTRADOS Y SOLUCIONES COMPROBADAS

---

## Error 01 — `Screenshot(region=...)` y `Screenshot(display=[0])` fallan con `No module named 'cv2'`

- **Mensaje exacto:** `Error capturing screenshot: No module named 'cv2'. Please try again.`
- **Reproducción:** Ocurre siempre que se pasa `region=[...]` o `display=[0]` a `Screenshot` (y presumiblemente a `Snapshot(use_vision=True)` con esos mismos parámetros).
- **Causa raíz (verificada en código):**
  - En `windows_mcp/desktop/screenshot.py:277-295`, `_DxcamBackend.is_available(capture_rect)` solo retorna `False` cuando `capture_rect is None`.
  - Al pasar `region` o `display`, `capture_rect` no es `None`, por lo que intenta `dxcam.create(..., processor_backend="numpy")`, que importa `cv2` (ausente en el entorno `uvx`).
  - El bloque `try/except` en `screenshot.py:579` solo captura `(OSError, RuntimeError, ValueError, IndexError, COMError)` y deja escapar `ModuleNotFoundError` (`ImportError`), impidiendo el fallback a `pillow`.
- **Solución comprobada (sin cambios de entorno):** Omitir `region` y `display` al llamar a `Screenshot()`, forzando `capture_rect=None` y el uso limpio de `_PillowBackend`.
- **Solución estructural propuesta:** Configurar `WINDOWS_MCP_SCREENSHOT_BACKEND=pillow` (o `mss`) en `mcp_config.json` tras aprobación del usuario.

---

## Error 02 — `App(mode="launch_executable", executable="notepad.exe")` falla con ruta inexistente

- **Mensaje exacto:** `Executable does not exist: %LOCALAPPDATA%\Programs\antigravity\notepad.exe`
- **Causa raíz (verificada en `tools/app.py:26-30`):** `_resolve_executable()` usa `Path(executable).expanduser().resolve()`, resolviendo nombres sin directorio contra el CWD del servidor MCP en lugar de buscar en `PATH`.
- **Solución comprobada:** Pasar siempre la ruta absoluta (`C:\Windows\System32\notepad.exe`), o usar `App(mode="launch", name="...")` para apps registradas en el Menú Inicio.

---

## Error 03 — Interrupción `USER_CONTROL` durante ejecución GUI

- **Mensaje exacto:** `{"code": "USER_CONTROL", "status": {"state": "user", "generation": 34, "wait_seconds": 1.988..., "enabled": true, "policy": "relaxed", "idle_timeout_seconds": 10.0}}`
- **Causa raíz:** El usuario movió el ratón o pulsó una tecla; el servidor cede el control al usuario y bloquea herramientas de entrada GUI hasta que transcurren `idle_timeout_seconds` (`10.0s`) de inactividad.
- **Solución comprobada:**
  1. Detener de inmediato cualquier llamada GUI (no reintentar en bucle ciego).
  2. Consultar `ControlStatus()` para verificar `wait_seconds` y cuándo `state` regresa a `"ready"`.
  3. Al terminar el trabajo GUI, llamar siempre a `ControlStatus(release=true)`.

---

## Error 04 — Desfase de localización en Windows en Español (`Notepad` vs `Bloc de notas`)

- **Síntoma:** Los títulos de ventana y `control_type` del árbol UIA están en español (`Bloc de notas`, `botón`, `elemento de menú`, `Editor de texto`).
- **Riesgo:** `WaitFor(condition="active_window", window_name="Notepad")` o filtros rígidos por nombre en inglés pueden fallar por timeout.
- **Solución comprobada:** Filtrar por el nombre del archivo/documento abierto (`window_name="prueba_gui"`), el título observado en `Snapshot`, o probar variantes bilingües.

---

## Error 05 — `Type(..., caret_position="end")` tras salto de línea final + `Move(drag=True)` sobre selección previa

- **Síntoma 1:** Al abrir un archivo terminado en `\n`, `Type(caret_position="end")` envió `Ctrl+End` y escribió en la línea siguiente en lugar de al final de la línea 1.
- **Síntoma 2:** En Bloc de notas con texto previamente seleccionado (`Ctrl+A`), `Move(drag=True, from_loc=[160,246], loc=[365,246])` no generó una nueva selección aislada al pulsar `Ctrl+C`.
- **Solución comprobada (Sesión 02):** Hacer un `Click` previo para limpiar selecciones activas antes de `Move(drag=True)` (en Experimento 05 seleccionó con exactitud `"DA_PALABRA TERC"`), o usar atajos deterministas (`Home`, `Shift+End`).

---

## Error 06 — `Type(clear=True)` en apps sin UIA (Tkinter / `PaneControl`) no borra el campo

- **Mensaje exacto:** `Warning: did not clear: the focused element is PaneControl, not a text field. The text was typed there; check where it landed.`
- **Causa raíz:** Por seguridad, `Windows-MCP` solo ejecuta `Home, Shift+End, Backspace` cuando el elemento enfocado en UIA es un control de texto reconocido (`EditControl`/`DocumentControl`). En frameworks sin UIA interno como Tkinter, el foco figura como `PaneControl`.
- **Solución comprobada:** En apps sin UIA interno, hacer `Click` en el campo y ejecutar explícitamente `Shortcut("ctrl+a")` + `Shortcut("backspace")` antes de escribir, y usar `Screenshot(region=..., width_reference_line=..., height_reference_line=...)` para obtener coordenadas exactas al píxel.

---

## Error 07 — Abrir pestaña de prueba en Edge/Bloc de notas comparte ventana existente

- **Síntoma:** Lanzar `msedge.exe --new-window <url>` o `notepad.exe <archivo>` puede adjuntar la pestaña a una ventana existente del usuario (`"... and 1 more page"`).
- **Riesgo:** Cerrar con `Alt+F4` cerraría también las pestañas previas del usuario.
- **Solución comprobada:** Verificar el título en `WaitFor` / `Snapshot` y cerrar siempre únicamente la pestaña activa con **`Shortcut("ctrl+w")`**.

---

## Error 08 — Nueva herramienta MCP (`SecurityScan`) bloqueada por `control_policy.py`

- **Síntoma:** Al probar `SecurityScan` vía `stdio` aislado devolvió `CONTROL_UNAVAILABLE`.
- **Causa raíz:** En `tools/control_policy.py`, toda herramienta no listada en `OTHER`/`POSSIBLE`/`MODES` hereda por seguridad la categoría `"direct"` (bloqueada si el usuario usa el escritorio o sin hooks gráficos).
- **Solución comprobada:** Registrar toda herramienta de solo lectura/análisis en `OTHER` dentro de `tools/control_policy.py` y comprobar en `tests/` que `names - CLASSIFIED_TOOLS == set()`. Tras el ajuste, `SecurityScan` ejecutó en `5.03 ms`.

---

## Error 09 — `App(mode="launch")` tarda 10s en apps UWP/Store con nombre localizado

- **Síntoma:** `App(mode="launch", name="Calculator")` lanzó `Calculadora` en Menú Inicio, pero esperó 10s y respondió `Launching Calculator sent, but window not detected yet`.
- **Causa raíz:** Las apps UWP iniciadas vía `shell:AppsFolder` devuelven `pid = 0`, y `desktop/service.py` buscaba únicamente `RegexName=f"(?i).*{re.escape(name)}.*"` (el texto de entrada `"Calculator"`) en lugar de incluir `app_name` (`"Calculadora"`).
- **Solución implementada en `CustomWindowsMCP`:** `launch_app` guarda `_last_launched_app_name` y `app(..., mode="launch")` busca `(?i).*(?:name|matched_app_name).*` (validado con unit test).
