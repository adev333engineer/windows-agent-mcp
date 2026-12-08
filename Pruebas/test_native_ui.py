"""Isolated Tkinter testbed for Windows-MCP Session 02 benchmarks."""

from __future__ import annotations

import json
from pathlib import Path
import tkinter as tk
from tkinter import ttk

RESULT_FILE = Path(__file__).with_name("native_ui_result.json")


def main() -> None:
    root = tk.Tk()
    root.title("Windows IA Control - Banco Nativo")
    root.geometry("820x580+150+120")

    main_frame = ttk.Frame(root, padding=12)
    main_frame.pack(fill="both", expand=True)

    # 1. Inputs for Type(clear=True) and MultiEdit
    inputs_box = ttk.LabelFrame(main_frame, text="Campos de Entrada", padding=8)
    inputs_box.pack(fill="x", pady=6)

    var_nombre = tk.StringVar(value="TEXTO_ANTIGUO_123")
    var_proyecto = tk.StringVar(value="")
    var_etiqueta = tk.StringVar(value="")

    for row, (label_txt, var) in enumerate(
        [("Nombre", var_nombre), ("Proyecto", var_proyecto), ("Etiqueta", var_etiqueta)]
    ):
        ttk.Label(inputs_box, text=label_txt, width=12).grid(row=row, column=0, sticky="w", pady=3)
        entry = ttk.Entry(inputs_box, textvariable=var, width=48)
        entry.grid(row=row, column=1, sticky="w", padx=6, pady=3)

    # 2. Checkboxes for MultiSelect
    checks_box = ttk.LabelFrame(main_frame, text="Opciones MultiSelect", padding=8)
    checks_box.pack(fill="x", pady=6)

    var_a = tk.BooleanVar(value=False)
    var_b = tk.BooleanVar(value=False)
    var_c = tk.BooleanVar(value=False)
    ttk.Checkbutton(checks_box, text="Opc_A", variable=var_a).pack(side="left", padx=10)
    ttk.Checkbutton(checks_box, text="Opc_B", variable=var_b).pack(side="left", padx=10)
    ttk.Checkbutton(checks_box, text="Opc_C", variable=var_c).pack(side="left", padx=10)

    # 3. Delayed enable button for WaitFor(element_enabled)
    wait_box = ttk.LabelFrame(main_frame, text="Prueba WaitFor element_enabled", padding=8)
    wait_box.pack(fill="x", pady=6)

    status_var = tk.StringVar(value="Estado: inicial")
    action_btn = ttk.Button(
        wait_box,
        text="Accion Lista",
        state="disabled",
        command=lambda: status_var.set("Estado: Accion ejecutada"),
    )

    def trigger_delayed_enable() -> None:
        status_var.set("Estado: habilitando en 1.2s...")
        root.after(1200, lambda: action_btn.configure(state="normal"))

    ttk.Button(wait_box, text="Habilitar Accion", command=trigger_delayed_enable).pack(
        side="left", padx=6
    )
    action_btn.pack(side="left", padx=6)
    ttk.Label(wait_box, textvariable=status_var).pack(side="left", padx=12)

    # 4. Wide Text area with horizontal + vertical scrollbars
    text_box = ttk.LabelFrame(main_frame, text="Area Horizontal y Seleccion", padding=8)
    text_box.pack(fill="both", expand=True, pady=6)

    txt = tk.Text(text_box, wrap="none", height=8, width=70)
    x_scroll = ttk.Scrollbar(text_box, orient="horizontal", command=txt.xview)
    y_scroll = ttk.Scrollbar(text_box, orient="vertical", command=txt.yview)
    txt.configure(xscrollcommand=x_scroll.set, yscrollcommand=y_scroll.set)

    txt.grid(row=0, column=0, sticky="nsew")
    y_scroll.grid(row=0, column=1, sticky="ns")
    x_scroll.grid(row=1, column=0, sticky="ew")
    text_box.columnconfigure(0, weight=1)
    text_box.rowconfigure(0, weight=1)

    wide_line = " ".join([f"COL_{i:02d}_DATA" for i in range(1, 22)])
    txt.insert("1.0", f"PRIMERA_PALABRA SEGUNDA_PALABRA TERCERA_PALABRA\n{wide_line}\nLinea 3\n")

    # 5. Save snapshot of widget state to disk
    def save_state() -> None:
        payload = {
            "nombre": var_nombre.get(),
            "proyecto": var_proyecto.get(),
            "etiqueta": var_etiqueta.get(),
            "checks": {"Opc_A": var_a.get(), "Opc_B": var_b.get(), "Opc_C": var_c.get()},
            "status": status_var.get(),
            "action_btn_state": str(action_btn.cget("state")),
            "xview": list(txt.xview()),
            "yview": list(txt.yview()),
        }
        RESULT_FILE.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        status_var.set("Estado: guardado en JSON")

    btns = ttk.Frame(main_frame)
    btns.pack(fill="x", pady=6)
    ttk.Button(btns, text="Guardar Estado", command=save_state).pack(side="left", padx=6)
    ttk.Button(btns, text="Cerrar Banco", command=root.destroy).pack(side="right", padx=6)

    root.mainloop()


if __name__ == "__main__":
    main()
