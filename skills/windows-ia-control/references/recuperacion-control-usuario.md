# Estrategia: Control Compartido y Recuperación ante `USER_CONTROL`

## Flujo estándar de control

1. **Antes de iniciar acciones GUI:** llamar a `ControlStatus()`.
   - Solo proceder con entrada GUI cuando `"state": "ready"`.
   - Si `"state": "user"`, respetar `"wait_seconds"` (en este entorno, `idle_timeout_seconds = 10.0`). No enviar clics ni teclas mientras el usuario esté activo.
2. **Durante la ejecución, si una herramienta falla con `USER_CONTROL`:**
   - Detener inmediatamente la secuencia de entrada GUI.
   - No reintentar `Click`/`Type`/`Shortcut` en bucle.
   - Esperar a que el usuario termine o consultar `ControlStatus()` tras respetar su actividad; reanudar únicamente cuando `state == "ready"` y verificar el estado visual/UIA actual (`Snapshot` o `Screenshot`) por si la ventana enfocada cambió.
3. **Al terminar la tarea GUI:**
   - Ejecutar siempre **`ControlStatus(release=true)`** para devolver el control limpio al usuario.

---

## Herramientas no bloqueadas bajo política `relaxed`

Según la configuración actual verificada (`policy: "relaxed"`):
- `ControlStatus`, `DisplayInventory`, `Screenshot`, `Snapshot`, `FileSystem`, `Registry`, `Process`, `PowerShell`, `Scrape`, `Notification` operan sin interferir con el puntero/teclado físico del usuario.
- Cuando sea posible resolver un paso mediante estas herramientas en lugar de GUI, hacerlo siempre para evitar conflictos de control.
