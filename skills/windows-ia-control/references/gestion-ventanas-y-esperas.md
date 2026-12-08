# Estrategia: Gestión de Ventanas, Aplicaciones y Esperas

## Lanzamiento de aplicaciones

1. **`App(mode="launch_executable")`:**
   - Exige **ruta absoluta** al `.exe` (ej. `C:\Windows\System32\notepad.exe`).
   - Devuelve JSON con `pid` en `< 1 s`.
2. **`App(mode="launch")`:**
   - Usar para apps del Menú Inicio o Store (ej. `"Calculator"`, `"Settings"`), teniendo en cuenta el idioma del sistema si el nombre está localizado.

---

## Esperas inteligentes (Cero `Wait` ciego)

- Usar **`WaitFor`** en lugar de `Wait(n)`:
  - `condition="active_window"` para esperar que una app lanzada reciba el foco (`0.23 s` medidos).
  - `condition="text_exists"` o `condition="element_exists"` para esperar contenido dinámico.
- **Regla de localización:** en Windows en español, evitar asumir títulos en inglés (`Notepad` -> `Bloc de notas`). Filtrar por el nombre del archivo abierto (`window_name="prueba_gui"`) o una parte neutra del título.

---

## Cierre seguro sin pérdida de sesión

- Aplicaciones modernas de Windows 11 (como **Bloc de notas**) restauran pestañas abiertas de sesiones anteriores.
- Para cerrar solo el documento de trabajo sin cerrar las pestañas previas del usuario:
  1. Guardar si corresponde (`Shortcut("ctrl+s")`).
  2. Cerrar únicamente la pestaña activa con **`Shortcut("ctrl+w")`** (o clic en `"Cerrar pestaña"`).
  3. Evitar `Process(mode="kill")` salvo procesos propios bloqueados/sin estado compartido.
