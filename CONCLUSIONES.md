# CONCLUSIONES Y REGLAS OPERATIVAS

## Aprendizajes principales de la Fase 1

1. **La arquitectura híbrida (Herramienta directa > UIA `Snapshot` > Visión `Screenshot`) es la clave de eficiencia.**
   Cada herramienta tiene un costo distinto:
   - `FileSystem` / `Registry` / `Clipboard` / `Shortcut`: **< 1 s** y determinismo total.
   - `WaitFor`: **~0.23 s** para detección de ventana activa sin sondeos repetidos.
   - `Snapshot(use_vision=False)`: **~1 s** con coordenadas exactas de UI Automation y `label=<id>`.
   - `Screenshot()` completo: **< 1 s**, pero en `1920x1200` requiere multiplicar píxeles por **`1.111111`**.
   - `Type`: **~0.12–0.16 s/carácter**; poco eficiente para bloques largos comparado con `Clipboard + ctrl+v`.
   - `App(mode="resize", name=...)`: **~11 s** por enumeración de ventanas.

2. **Conocer el código fuente evita horas de ensayo y error.**
   Inspeccionar `windows_mcp 0.9.1` reveló de inmediato por qué falla `region`/`display` (`cv2` en `dxcam` sin capturar `ImportError`), por qué `Snapshot` preserva `label` tras un `Screenshot` (`update_labels=use_ui_tree`), qué variables de entorno controlan el rendimiento y por qué `App(launch_executable)` exige rutas absolutas.

3. **El entorno real tiene particularidades críticas:**
   - Monitor `1920x1200` a `125% DPI` (`scale=1.25`), afectado por el límite por defecto `1920x1080`.
   - Sistema operativo en español (nombres de controles y apps localizados).
   - Aplicaciones modernas de Windows 11 (como Bloc de notas) restauran pestañas previas al lanzarse; cerrar con `ctrl+w` tras guardar protege las pestañas del usuario frente a `Alt+F4` o `Process(kill)`.

---

## Reglas permanentes para futuras sesiones con Windows-MCP

1. **Antes de empezar una tarea GUI:** comprobar `ControlStatus` y no asumir el escritorio si el usuario está interactuando.
2. **Para localizar elementos:** usar `Snapshot(use_vision=False)` completo (sin `region` sobre editores de texto) y actuar con `label=<id>`.
3. **Si se usa `Screenshot`:** nunca usar `region` ni `display` hasta que el backend `pillow` esté forzado, y multiplicar siempre las coordenadas de imagen por el factor `Scale` publicado en la respuesta.
4. **Para escribir texto:** usar `Clipboard(mode="set") + Shortcut("ctrl+v")` para > 30 caracteres; reservar `Type` para campos cortos o validación por readback.
5. **Para esperar cambios de UI:** usar `WaitFor` en lugar de `Wait` fijo.
6. **Para lanzar ejecutables:** pasar siempre ruta absoluta en `launch_executable` o usar `launch` con nombre del Menú Inicio.
7. **Al finalizar:** ejecutar siempre `ControlStatus(release=true)`.
8. **Compartición global confirmada:** `CustomWindowsMCP` está configurado globalmente en `~/.gemini/config/mcp_config.json` y el playbook completo está instalado como skill global en `~/.gemini/config/skills/windows-ia-control/SKILL.md`, disponible automáticamente para cualquier futura conversación o proyecto.
