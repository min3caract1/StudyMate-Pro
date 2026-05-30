# tareas.py
import tkinter as tk
from tkinter import ttk, messagebox
import database as db

class TareasPanel:
    def __init__(self, parent):
        self.parent = parent
        self.frame = tk.Frame(parent, bg="#f7f9fc")
        self.frame.pack(fill=tk.BOTH, expand=True)

        # Título
        tk.Label(self.frame, text="✅ Mis Pendientes", font=("Segoe UI", 14, "bold"), bg="#f7f9fc").pack(anchor='w', pady=10, padx=10)

        # Entrada para nueva tarea
        add_frame = tk.Frame(self.frame, bg="#f7f9fc")
        add_frame.pack(fill=tk.X, padx=10, pady=5)
        self.entry_tarea = tk.Entry(add_frame, font=("Segoe UI", 11), width=50)
        self.entry_tarea.pack(side=tk.LEFT, padx=(0,5))
        self.entry_tarea.bind("<Return>", lambda e: self.agregar_tarea())
        self.btn_agregar = tk.Button(add_frame, text="➕ Añadir", command=self.agregar_tarea,
                                     bg="#3498db", fg="white", padx=10)
        self.btn_agregar.pack(side=tk.LEFT)

        # Botón eliminar completadas
        self.btn_eliminar_completadas = tk.Button(self.frame, text="🗑️ Eliminar completadas", command=self.eliminar_completadas,
                                                   bg="#e74c3c", fg="white", padx=10)
        self.btn_eliminar_completadas.pack(anchor='e', padx=10, pady=5)

        # Canvas con scroll para la lista de tareas
        canvas = tk.Canvas(self.frame, bg="#f7f9fc", highlightthickness=0)
        scrollbar = tk.Scrollbar(self.frame, orient=tk.VERTICAL, command=canvas.yview)
        self.scrollable_frame = tk.Frame(canvas, bg="#f7f9fc")
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=5)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Diccionario para guardar referencias a widgets de tareas
        self.tareas_widgets = {}  # id -> (frame, check_var, label_frame)

        self.cargar_tareas()

    def agregar_tarea(self):
        descripcion = self.entry_tarea.get().strip()
        if not descripcion:
            messagebox.showwarning("Tarea vacía", "Escribe una descripción para la tarea.")
            return
        db.agregar_tarea(descripcion)
        self.entry_tarea.delete(0, tk.END)
        self.cargar_tareas()  # recargar lista

    def eliminar_completadas(self):
        db.eliminar_tareas_completadas()
        self.cargar_tareas()

    def eliminar_tarea(self, id_tarea):
        db.eliminar_tarea(id_tarea)
        self.cargar_tareas()

    def cambiar_estado(self, id_tarea, var):
        completada = var.get()
        db.actualizar_tarea(id_tarea, completada=completada)
        # Recargar para mantener el orden visual
        self.cargar_tareas()

    def cargar_tareas(self):
        # Limpiar frame
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
        self.tareas_widgets.clear()

        tareas = db.obtener_tareas()
        if not tareas:
            tk.Label(self.scrollable_frame, text="No hay tareas pendientes. ¡Añade una!", bg="#f7f9fc", font=("Segoe UI", 10, "italic")).pack()
            return

        for t in tareas:
            id_tarea = t['id']
            desc = t['descripcion']
            completada = t['completada']

            # Frame contenedor de cada tarea
            tarea_frame = tk.Frame(self.scrollable_frame, bg="white", bd=1, relief=tk.FLAT, pady=5, padx=5)
            tarea_frame.pack(fill=tk.X, pady=2, padx=5)

            # Checkbutton (estilo)
            var = tk.BooleanVar(value=bool(completada))
            chk = tk.Checkbutton(tarea_frame, variable=var, command=lambda i=id_tarea, v=var: self.cambiar_estado(i, v),
                                 bg="white", activebackground="white")
            chk.pack(side=tk.LEFT, padx=5)

            # Etiqueta del texto (con tachado si completada)
            label = tk.Label(tarea_frame, text=desc, font=("Segoe UI", 10), bg="white")
            label.pack(side=tk.LEFT, fill=tk.X, expand=True)
            if completada:
                label.config(fg="gray", font=("Segoe UI", 10, "overstrike"))

            # Botón eliminar individual
            btn_del = tk.Button(tarea_frame, text="✖", command=lambda i=id_tarea: self.eliminar_tarea(i),
                                bg="white", fg="red", bd=0, font=("Segoe UI", 9, "bold"))
            btn_del.pack(side=tk.RIGHT, padx=5)

            # Guardar referencia por si se necesita actualizar dinámicamente
            self.tareas_widgets[id_tarea] = (tarea_frame, var, label)

        # Actualizar scroll region
        self.scrollable_frame.update_idletasks()
        self.scrollable_frame.master.master.yview_moveto(0)  # reset scroll