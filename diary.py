# diary.py
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import database as db

class DiaryWindow:
    def __init__(self, parent):
        self.window = tk.Toplevel(parent)
        self.window.title("Diario de Estudio - StudyMate")
        self.window.geometry("600x550")
        self.window.configure(bg="#f5f5f5")
        
        tk.Label(self.window, text="📖 Diario de Estudio", font=("Arial", 16, "bold"), bg="#f5f5f5").pack(pady=10)
        
        # Entrada de reflexión
        tk.Label(self.window, text="¿Cómo fue tu sesión de estudio hoy?", font=("Arial", 11), bg="#f5f5f5").pack(pady=5)
        self.reflexion_text = scrolledtext.ScrolledText(self.window, height=6, width=70, font=("Arial", 10))
        self.reflexion_text.pack(pady=5, padx=20)
        
        # Estado de ánimo (selector)
        tk.Label(self.window, text="Estado de ánimo principal hoy:", bg="#f5f5f5").pack(pady=5)
        self.emocion_var = tk.StringVar(value="feliz")
        emociones = ["feliz", "triste", "estresado", "enojado", "cansado", "ansioso"]
        frame_emociones = tk.Frame(self.window, bg="#f5f5f5")
        frame_emociones.pack(pady=5)
        for e in emociones:
            tk.Radiobutton(frame_emociones, text=e, variable=self.emocion_var, value=e, bg="#f5f5f5").pack(side=tk.LEFT, padx=5)
        
        # Cumplimiento de metas
        tk.Label(self.window, text="¿Cumpliste las metas de estudio que te propusiste?", bg="#f5f5f5").pack(pady=5)
        self.metas_var = tk.StringVar(value="Parcialmente")
        tk.Radiobutton(self.window, text="Sí", variable=self.metas_var, value="Sí", bg="#f5f5f5").pack()
        tk.Radiobutton(self.window, text="Parcialmente", variable=self.metas_var, value="Parcialmente", bg="#f5f5f5").pack()
        tk.Radiobutton(self.window, text="No", variable=self.metas_var, value="No", bg="#f5f5f5").pack()
        
        # Botón guardar
        tk.Button(self.window, text="💾 Guardar en mi diario", command=self.guardar, bg="#3498db", fg="white", font=("Arial", 11)).pack(pady=15)
        
        # Área para mostrar entradas anteriores
        tk.Label(self.window, text="📜 Últimas entradas:", font=("Arial", 11, "bold"), bg="#f5f5f5").pack(pady=5)
        self.historial_text = scrolledtext.ScrolledText(self.window, height=8, width=70, font=("Arial", 9), bg="#fafafa")
        self.historial_text.pack(pady=5, padx=20)
        self.cargar_historial()
    
    def guardar(self):
        reflexion = self.reflexion_text.get("1.0", tk.END).strip()
        if len(reflexion) < 5:
            messagebox.showwarning("Reflexión corta", "Escribe al menos una línea sobre tu estudio.")
            return
        estado = self.emocion_var.get()
        metas = self.metas_var.get()
        exito = db.guardar_diario(reflexion, estado, metas)
        if exito:
            messagebox.showinfo("Guardado", "¡Tu diario se ha guardado! Has ganado 15 puntos.")
            self.reflexion_text.delete("1.0", tk.END)
            self.cargar_historial()
        else:
            messagebox.showerror("Error", "No se pudo guardar. Intenta de nuevo.")
    
    def cargar_historial(self):
        self.historial_text.delete("1.0", tk.END)
        entradas = db.obtener_diario(5)
        if not entradas:
            self.historial_text.insert(tk.END, "Aún no hay entradas. ¡Escribe tu primera reflexión!")
            return
        for e in entradas:
            self.historial_text.insert(tk.END, f"📅 {e['fecha']} - Ánimo: {e['estado_animo']} - Metas: {e['cumpli_metas']}\n")
            self.historial_text.insert(tk.END, f"   {e['reflexion'][:100]}...\n\n")