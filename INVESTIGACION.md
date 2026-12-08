# INVESTIGACIÓN TÉCNICA DE WINDOWS-MCP

## 1. Arquitectura y Descubrimientos del Código Fuente (`windows-mcp 0.9.1`)

Inspección realizada en modo solo lectura sobre:
`%LOCALAPPDATA%\uv\cache\archive-v0\UlfySwjwvPGOVuO_\Lib\site-packages\windows_mcp`

### 1.1 Módulos principales identificados

- `tools/`: Implementación de las 21 herramientas FastMCP (`snapshot.py`, `_snapshot_helpers.py`, `input.py`, `multi.py`, `app.py`, `clipboard.py`, `control_status.py`, `display.py`, `filesystem.py`, `notification.py`, `process.py`, `registry.py`, `scrape.py`, `shell.py`).
- `desktop/`: Motor de estado del escritorio (`service.py`), captura de pantalla multi-backend (`screenshot.py`), gestión de control IA/usuario y overlays (`control.py`, `control_hooks.py`, `control_overlay.py`, `control_recovery.py`, `control_win32.py`).
- `tree/`: Extracción del árbol de UI Automation (`service.py`), presupuesto de elementos (`budget.py`), configuración de tipos de control (`config.py`), soporte IAccessible2 (`ia2.py`) y fusión de palabras (`word_runs.py`).
- `uia/`: Wrapper de UI Automation COM (`core.py`, `controls.py`, `patterns.py`, `comtypes_cache.py`).
- `vdm/`: Soporte de Escritorios Virtuales de Windows (`core.py`).
- `watchdog/`: Manejadores de eventos UIA en segundo plano.

---

## 2. Hallazgos Técnicos Clave

### 2.1 Cadena de Backends de Captura (`desktop/screenshot.py`)

El sistema registra 3 backends ordenados por prioridad:
1. `_DxcamBackend` (`priority = 10`) — DXGI vía librería `dxcam`.
2. `_MssBackend` (`priority = 20`) — librería `mss` (solo si está instalada).
3. `_PillowBackend` (`priority = 100`) — `PIL.ImageGrab` (siempre disponible).

**Descubrimiento crítico (verificado en código y en vivo):**
- Cuando `capture_rect is None` (captura de escritorio completo sin `display` ni `region`), `_DxcamBackend.is_available(None)` devuelve `False` (`screenshot.py:280-281`), por lo que pasa directamente a `pillow` y funciona sin errores.
- Cuando se pasa `display=[0]` o `region=[...]`, `capture_rect` deja de ser `None`. `_DxcamBackend.is_available()` devuelve `True` e intenta `camera = module.create(..., processor_backend="numpy")` (`screenshot.py:289`), lo que desencadena la importación de `cv2` dentro de `dxcam`.
- Al no estar `cv2` instalado en este entorno `uvx`, se lanza `ModuleNotFoundError`. El bloque `try/except` de `capture()` (`screenshot.py:579`) solo captura `(OSError, RuntimeError, ValueError, IndexError, COMError)` y **no** `ImportError`, provocando que la herramienta aborte en lugar de hacer fallback a `pillow`.

### 2.2 Escalado de Imágenes y Transformación de Coordenadas (`tools/_snapshot_helpers.py`)

- Por defecto, `DEFAULT_MAX_IMAGE_WIDTH, DEFAULT_MAX_IMAGE_HEIGHT = 1920, 1080` (`_snapshot_helpers.py:22`).
- Como el monitor actual tiene resolución `1920x1200` (relación 16:10), la altura `1200` supera el tope `1080`. Windows-MCP reescala la imagen a `1728x1080` (factor `0.9`), e imprime el factor inverso: `1.111111`.
- Fórmula real de conversión desde píxeles de imagen devuelta a coordenadas de pantalla virtual:
  $$x_{\text{pantalla}} = x_{\text{origen}} + x_{\text{imagen}} \times \text{scale}, \quad y_{\text{pantalla}} = y_{\text{origen}} + y_{\text{imagen}} \times \text{scale}$$

### 2.3 Persistencia de Etiquetas (`label`) entre `Snapshot` y `Screenshot`

- En `capture_desktop_state()` (`_snapshot_helpers.py:186`), se pasa `update_labels=use_ui_tree`.
- Esto significa que ejecutar `Screenshot()` o `Snapshot(use_ui_tree=False)` **conserva intacto** el diccionario de etiquetas (`[#id]`) del último `Snapshot(use_ui_tree=True)`.

### 2.4 Variables de Entorno Descubiertas en el Código

Todas estas variables se leen en tiempo de ejecución / arranque sin modificar código fuente:
- `WINDOWS_MCP_SCREENSHOT_BACKEND`: `"auto"` (defecto), `"dxcam"`, `"mss"`, `"pillow"`.
- `WINDOWS_MCP_SCREENSHOT_SCALE`: flotante en `[0.1, 1.0]` (defecto `"1.0"`).
- `WINDOWS_MCP_MAX_IMAGE_SIZE`: `"WIDTHxHEIGHT"` o `"none"` / `"off"` / `"0"` (defecto `1920x1080`).
- `WINDOWS_MCP_PROFILE_SNAPSHOT`: `"true"`/`"1"` habilita perfilado interno de tiempos (`desktop_state_ms`, `metadata_render_ms`, `screenshot_encode_ms`).
- `WINDOWS_MCP_DXCAM_IDLE_SECONDS`: TTL de cámaras DXGI (defecto `30.0`).
- `WINDOWS_MCP_CONTROL`, `WINDOWS_MCP_CONTROL_POLICY`, `WINDOWS_MCP_CONTROL_IDLE_TIMEOUT` (o `~/.windows-mcp/config.toml`).

### 2.5 Comportamiento de `App` y `WaitFor`

- `App(mode="launch_executable")` resuelve rutas relativas respecto al CWD del servidor MCP (`%LOCALAPPDATA%\Programs\antigravity`), no usando `PATH`. Requiere rutas absolutas (`C:\Windows\System32\notepad.exe`).
- `App(mode="resize", name=...)` ejecuta `_find_window_by_name(name, refresh_state=True)` (`desktop/service.py:537`), lo que enumera ventanas vía UIA y en nuestra prueba tomó **11 segundos**. Si se omite `name` (`name=None`), usa directamente `self.get_active_window()`.
- En `tools/input.py:155-159`, `WaitFor` trata `element_enabled` con la misma lógica que `element_exists` (no verifica explícitamente una propiedad extra de habilitación aparte de su presencia en `interactive_nodes`/`scrollable_nodes`).

---

## 3. Posibilidades Futuras por Explorar

1. Configurar `WINDOWS_MCP_SCREENSHOT_BACKEND=pillow` (previa autorización del usuario en `mcp_config.json`) para desbloquear `region=[...]` y `display=[0]` en `Screenshot`.
2. Evaluar `WINDOWS_MCP_MAX_IMAGE_SIZE=none` vs `1920x1200` para eliminar la escala `1.111111x` en capturas completas.
3. Probar `Snapshot(use_dom=True)` en un navegador real para comparar extracción DOM vs UIA estándar.
4. Probar `MultiEdit` y `MultiSelect` en formularios/listas de prueba para medir ahorro de llamadas MCP.
