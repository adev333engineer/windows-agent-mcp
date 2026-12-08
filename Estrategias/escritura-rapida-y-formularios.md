# Estrategia: Escritura Rápida y Edición de Formularios

## Selección del método óptimo según longitud y tipo de control

| Caso | Método recomendado | Razón verificada |
|---|---|---|
| Campo corto (`<= 30` chars) o campo que requiere validación | `Type(label=..., text=..., clear=True)` | `Type` limpia con `Home, Shift+End, Backspace` y en controles compatibles devuelve lectura inversa (`readback`). |
| Texto largo (`> 30` chars), código o múltiples párrafos | `Clipboard(mode="set")` + `Click/Focus` + `Shortcut("ctrl+v")` | `< 2 s` en total frente a ~0.12–0.16 s/carácter con `Type`. |
| Múltiples campos visibles en un mismo formulario | `MultiEdit(labels=[[id, texto], ...])` | Reduce N viajes MCP a 1 sola llamada (pendiente benchmark cuantitativo en Sesión 02). |
| Escribir o modificar archivos en disco sin app abierta | `FileSystem(mode="write")` o herramienta directa | `< 1 s`, sin abrir ventanas ni perder el foco. |

---

## Precauciones comprobadas

1. **`caret_position="end"` en `DocumentControl`:** ejecuta `Ctrl+End`. Si el texto previo termina en `\n`, el cursor quedará en una nueva línea vacía al final, no al final de la línea anterior.
2. **Respaldo de portapapeles:** si el usuario puede tener contenido importante en el portapapeles, leerlo antes con `Clipboard(mode="get")` y restaurarlo al terminar.
3. **Selección determinista de texto:** antes de usar `Move(drag=True)` en un editor, evitar selecciones previas activas o preferir atajos de teclado (`Home`, `Shift+End`, `Ctrl+A`).
