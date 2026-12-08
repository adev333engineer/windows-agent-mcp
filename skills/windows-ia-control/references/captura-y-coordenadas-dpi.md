# Estrategia: Captura de Pantalla, UI Tree y Conversión DPI

## Cuándo usar cada método

1. **Solo necesitas interactuar con botones, menús, pestañas o campos estándar:**
   - Usa **`Snapshot(use_vision=False, use_ui_tree=True)`** sin `region` ni `display`.
   - Ventajas comprobadas: ~1 s de latencia, cero tokens de imagen, devuelve `label=<id>` y coordenadas virtuales exactas.
2. **Solo necesitas ver la pantalla (estado visual, menús emergentes, canvas):**
   - Usa **`Screenshot()`** o **`Screenshot(region=[l, t, r, b])`** / **`Screenshot(display=[0])`** (ya habilitados en `CustomWindowsMCP` sin error `cv2`, ahorrando tokens cuando conoces el área).
   - Ventaja comprobada: conserva intactas las etiquetas `label` del último `Snapshot` válido.
3. **Necesitas ambos (árbol + imagen):**
   - Llama a `Snapshot(use_vision=False)` y, si realmente hace falta ver, llama a `Screenshot(region=...)` o `Screenshot()`.

---

## Regla de coordenadas visuales (Actualizada con `CustomWindowsMCP`)

Con `WINDOWS_MCP_MAX_IMAGE_SIZE=1920x1200` activo en `mcp_config.json`:
- `Screenshot()` devuelve **`1920x1200` (relación `1:1`)** sin reescalado.
- En `Screenshot(region=[l, t, r, b])`, recuerda sumar el origen `(l, t)` reportado como `Screenshot Region` / `Screenshot Origin` si pasas coordenadas relativas de la subimagen a `Click` o `Move`.
- Siempre que exista `label=<id>` en un `Snapshot` reciente, sigue prefiriendo **`label=<id>`** sobre `loc=[x, y]`.
