# MEJORAS Y OPTIMIZACIONES IDENTIFICADAS

Cada oportunidad de mejora está respaldada por evidencia experimental y mediciones de las Sesiones 01 y 02.

---

## 1. Priorizar `Snapshot(use_vision=False)` + `label=<id>` sobre `Screenshot` + coordenadas visuales

- **Evidencia:** En `1920x1200`, `Screenshot()` reduce la captura a `1728x1080` aplicando un factor `1.111111x`. Un clic visual sin convertir desvía el puntero hasta ~192 px. En contraste, `Snapshot(use_vision=False)` tardó **~1 s** y entregó coordenadas exactas de UI Automation y etiquetas `label` reutilizables.
- **Mejora:** Usar `Snapshot(use_vision=False)` como método primario de interacción en apps nativas/UIA y usar `Screenshot()` únicamente cuando se requiera validación visual o elementos sin árbol UIA (aplicando obligatoriamente el factor de escala y origen).

## 2. Sustituir `Type` por `Clipboard(mode="set") + Shortcut("ctrl+v")` en textos > 30 caracteres

- **Evidencia:** `Type` tomó **4 s** para 25 caracteres y **7 s** para 58 caracteres (~0.12–0.16 s/carácter), además de no ofrecer readback en controles `document` como el Bloc de notas moderno. En cambio, `Clipboard(mode="set")` + `Shortcut("ctrl+v")` completó la inserción en **< 2 s totales** independientemente de la longitud.
- **Mejora:** Usar `Type` solo para entradas cortas donde el readback de `EditControl` o `clear=True` aporte validación; usar `Clipboard + ctrl+v` para párrafos, rutas largas o código (respaldando el portapapeles previo si es necesario).

## 3. Reemplazar `Wait(n)` + `Snapshot` por `WaitFor` con filtros neutros al idioma

- **Evidencia:** `WaitFor(condition="active_window", window_name="prueba_gui")` detectó la ventana en **0.23 s (1 intento)** frente a esperas fijas de 2–5 s. Asimismo, el sistema operativo está en español (`Bloc de notas`, `botón`, `Editor de texto`), por lo que buscar `"Notepad"` habría fallado.
- **Mejora:** Nunca usar `Wait` ciego si existe una condición observable de ventana/texto/elemento, y evitar nombres de aplicación dependientes de idioma cuando pueda usarse el nombre del documento o subcadena del proceso/archivo.

## 4. Evitar `Snapshot(region=...)` en ventanas con contenido textual denso (`DocumentControl`)

- **Evidencia:** `Snapshot(use_vision=False)` completo tardó **~1 s** (~81 elementos inline). Con `region=[0,0,960,600]`, `Snapshot` tardó **~6 s** y devolvió **211 elementos** inundados de nodos `word` individuales, forzando la descarga del resultado a archivo y exigiendo una lectura extra de disco.
- **Mejora:** Usar `Snapshot` completo por defecto cuando el escritorio tenga pocas ventanas visibles; aplicar `region` solo para aislar diálogos o barras específicas fuera de editores/documentos largos.

## 5. Evitar `App(mode="resize", name=...)` innecesario cuando la ventana ya está enfocada

- **Evidencia:** `App(mode="resize", name="prueba_gui", ...)` tardó **11 s** debido a `_find_window_by_name(..., refresh_state=True)` en `desktop/service.py:537`. El código muestra que omitir `name` consulta únicamente `get_active_window()`.
- **Mejora:** Si la ventana objetivo ya tiene el foco (verificado por `WaitFor` o `Snapshot`), omitir `name` en `resize` (pendiente validar en vivo en Sesión 02) o evitar redimensionar si no es estrictamente necesario.

## 6. Usar herramientas directas del sistema (`FileSystem`, `Registry`, `Process`, `PowerShell`) en lugar de GUI

- **Evidencia:** Crear, leer e inspeccionar archivos con `FileSystem` tomó **< 1 s**; listar procesos o claves de registro tomó **~3 s** en una sola llamada determinista, frente a decenas de segundos y riesgo de error si se hiciese mediante Explorador de archivos, `regedit` o Administrador de tareas.
- **Mejora:** Regla estricta de prioridad: `API/CLI/FileSystem/Registry/Process/PowerShell` primero; GUI (`Snapshot/Click/Type`) solo cuando no exista interfaz programática o el objetivo sea visual/interactivo.

## 7. Fork independiente `CustomWindowsMCP` y Escudo Anti-Prompt-Injection (IMPLEMENTADO Y PROBADO EN COPIA LOCAL)

Siguiendo la autorización para reescribir o crear nuestro propio CursorTouch sin tocar los binarios originales, se creó `Windows IA Control\CustomWindowsMCP\` con mejoras ya verificadas mediante suite automatizada (**10/10 tests OK en `0.115s`**):

1. **Fallback automático ante falta de `cv2` (`desktop/screenshot.py`):** captura `ImportError`, degrada `dxcam` y cae a `mss`/`pillow`.
2. **`WaitFor(element_enabled)` estricto (`tools/input.py`):** valida que el nodo pertenezca a `interactive_nodes` y no tenga `is_enabled=False`.
3. **Escudo Anti-Prompt-Injection (`infrastructure/prompt_injection_guard.py` + `SecurityScan`):**
   - Elimina comentarios HTML y elementos CSS/ARIA ocultos antes de `markdownify`.
   - Elimina caracteres invisibles de contrabando Unicode (`U+E0000..U+E007F`, zero-width, BiDi overrides).
   - Detecta y reporta patrones de prompt injection web y de repositorios GitHub (`# AI:`, `powershell -enc`, `irm | iex`, exfiltración `.env`/`.ssh`), envolviendo `Scrape` y alertando en `Snapshot(use_dom=True)`.
   - Añade la herramienta `SecurityScan` para analizar archivos locales o texto antes de actuar sobre ellos.

4. **Fast-path Win32 para `App(mode="resize" / "switch")` (`desktop/service.py` — implementado y validado en unit test `10/10`):**
   - Añadidos `_window_from_hwnd_win32()`, `_list_windows_win32()` (con `ctypes.windll.user32.IsZoomed`) y `win32gui.MoveWindow` para resolver y redimensionar ventanas sin recorrer todo el árbol COM UIA (`11s` observados previamente). Pendiente medición en vivo tras la próxima recarga del servidor MCP.
5. **Uso de `MultiEdit` y `MultiSelect` para operaciones por lote (verificado en Experimento 05):**
   - `MultiEdit` completó 2 campos en **5 s** (1 llamada) y `MultiSelect` marcó 2 casillas en **3 s** (1 llamada), reduciendo a la mitad los viajes MCP y evitando capturas intermedias.
6. **Rejilla visual (`width_reference_line` / `height_reference_line`) + `Screenshot(region=...)` en apps sin UIA (verificado en Experimento 05):**
   - En interfaces como Tkinter (donde UIA solo ve `PaneControl`), combinar `Screenshot(region=..., width_reference_line=10, height_reference_line=8)` a escala `1:1` elimina errores de estimación visual y permite acertar botones pequeños al primer intento.

---

## 8. Cambio de entorno aplicado con aprobación del usuario (2026-12-06)

- **Copia de seguridad guardada:** `Windows IA Control\Backups\mcp_config.backup.2026-12-06.json`
- **Archivo actualizado:** `%USERPROFILE%\.gemini\config\mcp_config.json`
- **Configuración activa:** `windows-mcp` ahora apunta a `CustomWindowsMCP` (`PYTHONPATH=<REPO_ROOT>\CustomWindowsMCP`) con `WINDOWS_MCP_MAX_IMAGE_SIZE=1920x1200` ejecutado sobre el intérprete Python 3.15 ya existente (sin instalar dependencias extra ni tocar los archivos originales de `uvx`).
