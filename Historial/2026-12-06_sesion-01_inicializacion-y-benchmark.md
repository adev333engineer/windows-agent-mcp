# Historial — Sesión 01 (2026-12-06)

**Tema:** Inicialización del proyecto WINDOWS IA CONTROL, auditoría técnica de `windows-mcp 0.9.1` y primeras pruebas experimentales.

---

## Cronología de acciones ejecutadas

1. **Inspección de entorno:**
   - Identificado espacio de trabajo en `<WORKSPACE_ROOT>`.
   - Identificada configuración MCP en `%USERPROFILE%\.gemini\config\mcp_config.json` y esquemas de las 21 herramientas en `%USERPROFILE%\.gemini\antigravity\mcp\windows-mcp\`.
   - Localizada versión instalada `windows-mcp 0.9.1` en caché `uv`.
2. **Creación de estructura:**
   - Creada la carpeta `Windows IA Control` junto con `Historial/`, `Estrategias/` y `Pruebas/`.
3. **Verificación inicial y Experimento 01 (Captura y UI Tree):**
   - Comprobados `ControlStatus` (`ready`, `policy=relaxed`, `idle_timeout=10.0s`) y `DisplayInventory` (`1920x1200`, `125% DPI`).
   - Medido `Screenshot()` (<1s, escala `1.111111x`, backend `pillow`).
   - Descubierto fallo reproducible `No module named 'cv2'` al pasar `region` o `display` a `Screenshot()`.
   - Comparado `Snapshot(use_vision=False)` completo (~1s, ~81 nodos) frente a `Snapshot(region=...)` (~6s, 211 nodos por expansión de nodos `word`).
4. **Experimento 02 (Automatización segura en Bloc de notas):**
   - Creado `Pruebas/prueba_gui.txt` con `FileSystem(mode="write")`.
   - Descubierta exigencia de ruta absoluta en `App(mode="launch_executable")`.
   - Verificado `WaitFor(condition="active_window")` en `0.23s` y detectado idioma español de la UI (`Bloc de notas`).
   - Medida latencia de `App(mode="resize", name=...)` en `11s`.
   - Probados `Type` (4s/25 chars, 7s/58 chars multilínea), `Click` derecho, `Screenshot`, `Shortcut` (`ctrl+a`, `ctrl+c`, `ctrl+end`, `ctrl+v`, `ctrl+s`, `ctrl+w`, `escape`), `Move(drag=True)`, `Scroll` vertical y `Clipboard` (`get`/`set`).
   - Experimentada y recuperada interrupción real `USER_CONTROL` mediante consulta a `ControlStatus`.
   - Verificado archivo final en disco (`153 B`) y liberado control con `ControlStatus(release=true)`.
5. **Experimento 03 (Sistema, Red y Timeouts):**
   - Verificados `Process(list)`, `Registry(list)`, `FileSystem(info/list)`, `Scrape` (`use_sampling=False` y defecto) y timeout controlado de `WaitFor`.
6. **Documentación completa:**
   - Redactados todos los documentos base, historial, estrategias y roadmap sin alterar archivos originales del sistema.

---

## Ampliación de Sesión 01 — Creación de `CustomWindowsMCP` y Escudo Anti-Prompt-Injection

7. **Fork independiente (`Windows IA Control\CustomWindowsMCP\`):**
   - Copiado `windows_mcp 0.9.1` a `CustomWindowsMCP\windows_mcp` sin tocar la caché `uv` ni `mcp_config.json`.
8. **Correcciones y nuevas capacidades implementadas:**
   - `desktop/screenshot.py`: captura `ImportError` (como `No module named 'cv2'`) para degradar `dxcam` y hacer fallback automático a `mss`/`pillow`.
   - `tools/input.py`: `WaitFor(element_enabled)` ahora exige coincidencia en `interactive_nodes` con `is_enabled != False`.
   - `infrastructure/prompt_injection_guard.py`: sanitización de HTML oculto/comentarios, eliminación de Unicode Tags/BiDi/Zero-Width, escáner de patrones web/GitHub/Windows y cuarentena `<external_data>`.
   - `tools/scrape.py`, `desktop/service.py` y `tools/_snapshot_helpers.py`: integrados con el escudo anti-prompt-injection.
   - `tools/security.py`: nueva herramienta MCP **`SecurityScan`** (`22` herramientas totales registradas).
9. **Verificación automatizada (`tests/test_custom_windows_mcp.py`):**
   - **9/9 tests aprobados en `0.120s`** y comprobado arranque CLI de `python -m windows_mcp --help`.
   - Documentada la arquitectura de defensa en [Estrategias/seguridad-anti-prompt-injection.md](../Estrategias/seguridad-anti-prompt-injection.md).
10. **Activación aprobada de `CustomWindowsMCP`:**
    - Verificado handshake JSON-RPC `initialize` por stdio del fork local.
    - Creado respaldo `Backups/mcp_config.backup.2026-12-06.json` y actualizado `%USERPROFILE%\.gemini\config\mcp_config.json` con `PYTHONPATH` hacia `CustomWindowsMCP` y `WINDOWS_MCP_MAX_IMAGE_SIZE=1920x1200`.
11. **Verificación en vivo tras reinicio del equipo (Experimento 04):**
    - Confirmado `Screenshot()` a `1920x1200` (escala `1:1`), `Screenshot(region=[0,0,400,300])` y `Screenshot(display=[0])` operando con backend `pillow` sin fallo `cv2`.
    - Confirmado `Scrape` devolviendo contenido en cuarentena `[UNTRUSTED_EXTERNAL_DATA]` y `SecurityScan` operativa en vivo (`risk=CRITICAL` ante prompt injection simulado).
