import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
from sentiment_analyzer import detectar_emocion
from recommender import recomendar_tecnica, recomendar_recurso, obtener_config_temporizador
from quotes import obtener_frase
import database as db
import gamification as gm
from stats import mostrar_grafico_emociones, mostrar_evolucion_puntos
from diary import DiaryWindow
from tareas import TareasPanel
from config import (
    COLOR_FONDO, COLOR_PRIMARIO, COLOR_SECUNDARIO, COLOR_EXITO,
    COLOR_ACCENTO, COLOR_ADVERTENCIA, COLOR_TEXTO
)

class StudyMateApp:
    def __init__(self, root):
        self.root = root
        self.root.title("StudyMate Pro - Estudio Inteligente")
        self.root.geometry("1200x850")
        self.root.configure(bg=COLOR_FONDO)
        self.root.minsize(1000, 750)

        self.emocion_actual = ""
        self.tecnica_actual = ""
        self.tecnica_seleccionada = ""
        self.timer_estudio_min = 25
        self.timer_descanso_min = 5
        self.ciclos_totales = 4
        self.ciclo_actual = 1
        self.modo = "estudio"
        self.tiempo_restante_seg = 0
        self.timer_activo = False
        self.timer_pausado = False
        self.after_id = None

        self.setup_styles()
        self.create_header()
        self.create_main_area()
        self.create_status_bar()

        self.actualizar_puntos_racha()
        self.actualizar_ciclos()

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('TNotebook.Tab', font=('Segoe UI', 11, 'bold'), padding=[20, 8])
        style.configure('TButton', font=('Segoe UI', 10), padding=6)
        style.configure('TLabelframe', font=('Segoe UI', 11, 'bold'))
        style.configure('TLabel', font=('Segoe UI', 10))

    def create_header(self):
        header = tk.Frame(self.root, bg=COLOR_PRIMARIO, height=90)
        header.pack(fill=tk.X)
        tk.Label(header, text="📘 StudyMate Pro", font=("Segoe UI", 26, "bold"), fg="white", bg=COLOR_PRIMARIO).pack(pady=20)

    def create_main_area(self):
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='both', expand=True, padx=20, pady=15)

        self.tab_analisis = tk.Frame(self.notebook, bg=COLOR_FONDO)
        self.notebook.add(self.tab_analisis, text="🧠 Analizar y Estudiar")
        self.create_tab_analisis()

        self.tab_diario = tk.Frame(self.notebook, bg=COLOR_FONDO)
        self.notebook.add(self.tab_diario, text="📓 Diario")
        self.create_tab_diario()

        self.tab_stats = tk.Frame(self.notebook, bg=COLOR_FONDO)
        self.notebook.add(self.tab_stats, text="📊 Progreso")
        self.create_tab_stats()

        self.tab_tareas = tk.Frame(self.notebook, bg=COLOR_FONDO)
        self.notebook.add(self.tab_tareas, text="✅ Mis Pendientes")
        TareasPanel(self.tab_tareas)

    def create_tab_analisis(self):
        left_frame = tk.Frame(self.tab_analisis, bg=COLOR_FONDO)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)

        tk.Label(left_frame, text="¿Cómo te sientes hoy?", font=("Segoe UI", 16, "bold"), bg=COLOR_FONDO).pack(anchor='w', pady=5)
        tk.Label(left_frame, text="Describe tu estado de ánimo para obtener una técnica personalizada, o elige una manualmente.",
                 bg=COLOR_FONDO, font=("Segoe UI", 10)).pack(anchor='w', pady=(0,10))

        self.texto_input = scrolledtext.ScrolledText(left_frame, height=4, width=70, font=("Segoe UI", 11),
                                                     relief=tk.FLAT, bd=1, bg="white")
        self.texto_input.pack(fill=tk.X, pady=5)

        self.btn_analizar = tk.Button(left_frame, text="🔍 Analizar mi emoción", command=self.analizar,
                                      bg=COLOR_SECUNDARIO, fg="white", font=("Segoe UI", 11, "bold"),
                                      relief=tk.RAISED, bd=0, padx=20, pady=8)
        self.btn_analizar.pack(pady=10)

        manual_frame = tk.LabelFrame(left_frame, text="O elige manualmente tu técnica de estudio", font=("Segoe UI", 10, "bold"), bg=COLOR_FONDO)
        manual_frame.pack(fill=tk.X, pady=10, padx=5)
        tk.Label(manual_frame, text="Técnica:", bg=COLOR_FONDO).pack(side=tk.LEFT, padx=5)
        self.tecnica_combobox = ttk.Combobox(manual_frame, values=[
            "🎉 Deep Work (feliz)", "😔 Micro-logros (triste)", "🧘 Pomodoro Relajado (estresado)",
            "😤 Reencuadre y descarga (enojado)", "💤 Estudio activo con siesta (cansado)",
            "🌿 Calma y organización (ansioso)"
        ], state="readonly", width=40)
        self.tecnica_combobox.pack(side=tk.LEFT, padx=5)
        self.btn_aplicar_manual = tk.Button(manual_frame, text="Aplicar técnica", command=self.cargar_tecnica_manual,
                                            bg=COLOR_ACCENTO, fg="white", padx=10)
        self.btn_aplicar_manual.pack(side=tk.LEFT, padx=5)

        tk.Label(left_frame, text="Resultados personalizados:", font=("Segoe UI", 12, "bold"), bg=COLOR_FONDO).pack(anchor='w')
        self.resultados_text = scrolledtext.ScrolledText(left_frame, height=12, width=70, font=("Segoe UI", 10),
                                                         bg="#ffffff", relief=tk.FLAT, bd=1)
        self.resultados_text.pack(fill=tk.BOTH, expand=True, pady=5)

        action_frame = tk.Frame(left_frame, bg=COLOR_FONDO)
        action_frame.pack(fill=tk.X, pady=5)
        self.btn_completar = tk.Button(action_frame, text="✅ Completé técnica", command=self.completar_tecnica,
                                       bg=COLOR_EXITO, fg="white", state=tk.DISABLED, padx=10)
        self.btn_completar.pack(side=tk.LEFT, padx=5)
        self.btn_recurso = tk.Button(action_frame, text="🎯 Recurso extra", command=self.mostrar_recurso,
                                     bg=COLOR_ADVERTENCIA, fg="white", state=tk.DISABLED, padx=10)
        self.btn_recurso.pack(side=tk.LEFT, padx=5)

        right_frame = tk.Frame(self.tab_analisis, bg=COLOR_FONDO, relief=tk.RIDGE, bd=2, highlightbackground=COLOR_PRIMARIO)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=10, pady=10)

        tk.Label(right_frame, text="⏱️ Temporizador de Estudio", font=("Segoe UI", 14, "bold"), bg=COLOR_FONDO).pack(pady=10)
        self.lbl_tecnica_timer = tk.Label(right_frame, text="Técnica: --", font=("Segoe UI", 10), bg=COLOR_FONDO, wraplength=300)
        self.lbl_tecnica_timer.pack(pady=5)
        self.lbl_emocion_timer = tk.Label(right_frame, text="Emoción: --", font=("Segoe UI", 10, "italic"), bg=COLOR_FONDO)
        self.lbl_emocion_timer.pack()
        self.reloj_label = tk.Label(right_frame, text="00:00", font=("Segoe UI", 48, "bold"), fg=COLOR_PRIMARIO, bg=COLOR_FONDO)
        self.reloj_label.pack(pady=20)
        self.modo_label = tk.Label(right_frame, text="Modo: ESTUDIO", font=("Segoe UI", 12, "bold"), fg=COLOR_SECUNDARIO, bg=COLOR_FONDO)
        self.modo_label.pack()
        self.progress_bar = ttk.Progressbar(right_frame, length=350, mode='determinate')
        self.progress_bar.pack(pady=10)
        self.ciclo_label = tk.Label(right_frame, text="Ciclo 0 / 0", font=("Segoe UI", 10), bg=COLOR_FONDO)
        self.ciclo_label.pack()

        control_frame = tk.Frame(right_frame, bg=COLOR_FONDO)
        control_frame.pack(pady=15)
        self.btn_iniciar = tk.Button(control_frame, text="▶ Iniciar", command=self.iniciar_timer,
                                     bg=COLOR_EXITO, fg="white", padx=15, state=tk.DISABLED)
        self.btn_iniciar.pack(side=tk.LEFT, padx=5)
        self.btn_pausar = tk.Button(control_frame, text="⏸ Pausar", command=self.pausar_timer,
                                    bg=COLOR_ADVERTENCIA, fg="white", padx=15, state=tk.DISABLED)
        self.btn_pausar.pack(side=tk.LEFT, padx=5)
        self.btn_reiniciar = tk.Button(control_frame, text="🔄 Reiniciar", command=self.reiniciar_timer,
                                       bg=COLOR_ACCENTO, fg="white", padx=15, state=tk.DISABLED)
        self.btn_reiniciar.pack(side=tk.LEFT, padx=5)

        config_frame = tk.LabelFrame(right_frame, text="Ajustar tiempos (minutos)", font=("Segoe UI", 10), bg=COLOR_FONDO)
        config_frame.pack(pady=10, fill=tk.X, padx=20)
        tk.Label(config_frame, text="Estudio:", bg=COLOR_FONDO).grid(row=0, column=0, padx=5, pady=5)
        self.spin_estudio = tk.Spinbox(config_frame, from_=1, to=120, width=5, font=("Segoe UI", 10))
        self.spin_estudio.grid(row=0, column=1, padx=5)
        self.spin_estudio.delete(0, tk.END)
        self.spin_estudio.insert(0, "25")
        tk.Label(config_frame, text="Descanso:", bg=COLOR_FONDO).grid(row=0, column=2, padx=5, pady=5)
        self.spin_descanso = tk.Spinbox(config_frame, from_=1, to=60, width=5, font=("Segoe UI", 10))
        self.spin_descanso.grid(row=0, column=3, padx=5)
        self.spin_descanso.delete(0, tk.END)
        self.spin_descanso.insert(0, "5")
        tk.Label(config_frame, text="Ciclos:", bg=COLOR_FONDO).grid(row=0, column=4, padx=5, pady=5)
        self.spin_ciclos = tk.Spinbox(config_frame, from_=1, to=10, width=5, font=("Segoe UI", 10))
        self.spin_ciclos.grid(row=0, column=5, padx=5)
        self.spin_ciclos.delete(0, tk.END)
        self.spin_ciclos.insert(0, "4")
        tk.Button(config_frame, text="Aplicar", command=self.aplicar_tiempos_manual, bg=COLOR_SECUNDARIO, fg="white").grid(row=0, column=6, padx=10)

        self.btn_cargar_sugerido = tk.Button(right_frame, text="✨ Usar tiempos sugeridos para mi emoción",
                                            command=self.cargar_tiempos_sugeridos, bg=COLOR_ACCENTO, fg="white", state=tk.DISABLED)
        self.btn_cargar_sugerido.pack(pady=5)

    def create_tab_diario(self):
        tk.Label(self.tab_diario, text="📖 Registra tu experiencia diaria", font=("Segoe UI", 14, "bold"), bg=COLOR_FONDO).pack(pady=20)
        self.btn_abrir_diario = tk.Button(self.tab_diario, text="Abrir mi diario", command=self.abrir_diario,
                                          bg="#9b59b6", fg="white", font=("Segoe UI", 12), padx=20, pady=10)
        self.btn_abrir_diario.pack(pady=30)

    def create_tab_stats(self):
        tk.Label(self.tab_stats, text="Estadísticas y Logros", font=("Segoe UI", 14, "bold"), bg=COLOR_FONDO).pack(pady=20)
        btn_frame = tk.Frame(self.tab_stats, bg=COLOR_FONDO)
        btn_frame.pack(pady=10)
        tk.Button(btn_frame, text="📊 Gráfico de emociones", command=mostrar_grafico_emociones,
                  bg=COLOR_SECUNDARIO, fg="white", padx=15).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="📈 Evolución de puntos", command=mostrar_evolucion_puntos,
                  bg=COLOR_EXITO, fg="white", padx=15).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="🏆 Ver logros", command=self.mostrar_logros,
                  bg=COLOR_ADVERTENCIA, fg="white", padx=15).pack(side=tk.LEFT, padx=5)
        self.logros_listbox = tk.Listbox(self.tab_stats, height=8, width=80, font=("Segoe UI", 10))
        self.logros_listbox.pack(pady=20)
        self.actualizar_lista_logros()

    def create_status_bar(self):
        self.status_frame = tk.Frame(self.root, bg=COLOR_PRIMARIO, height=45)
        self.status_frame.pack(side=tk.BOTTOM, fill=tk.X)
        self.label_puntos = tk.Label(self.status_frame, text="⭐ Puntos: 0", font=("Segoe UI", 11, "bold"), fg="white", bg=COLOR_PRIMARIO)
        self.label_puntos.pack(side=tk.LEFT, padx=20)
        self.label_racha = tk.Label(self.status_frame, text="🔥 Racha: 0 días", font=("Segoe UI", 11, "bold"), fg="white", bg=COLOR_PRIMARIO)
        self.label_racha.pack(side=tk.LEFT, padx=20)
        self.label_ciclos = tk.Label(self.status_frame, text="🔄 Ciclos totales: 0", font=("Segoe UI", 11, "bold"), fg="white", bg=COLOR_PRIMARIO)
        self.label_ciclos.pack(side=tk.LEFT, padx=20)

    # ================== Métodos auxiliares ==================
    def actualizar_puntos_racha(self):
        puntos = db.obtener_puntos_totales()
        racha = db.obtener_racha()
        self.label_puntos.config(text=f"⭐ Puntos: {puntos}")
        self.label_racha.config(text=f"🔥 Racha: {racha} días")

    def actualizar_ciclos(self):
        ciclos = db.obtener_ciclos_totales()
        self.label_ciclos.config(text=f"🔄 Ciclos totales: {ciclos}")

    def actualizar_lista_logros(self):
        self.logros_listbox.delete(0, tk.END)
        logros = gm.obtener_logros_desbloqueados()
        if not logros:
            self.logros_listbox.insert(tk.END, "Aún no tienes logros. ¡Sigue usando StudyMate!")
        else:
            for l in logros:
                self.logros_listbox.insert(tk.END, f"🏅 {l}")

    def analizar(self):
        texto = self.texto_input.get("1.0", tk.END).strip()
        if not texto:
            messagebox.showwarning("Texto vacío", "Por favor escribe cómo te sientes.")
            return
        
        emocion = detectar_emocion(texto)
        tecnica = recomendar_tecnica(emocion)
        frase = obtener_frase(emocion)
        self.emocion_actual = emocion
        self.tecnica_actual = tecnica
        self.tecnica_seleccionada = tecnica

        puntos_ganados = db.registrar_sesion(emocion, tecnica, completada=False)
        nuevos_logros = gm.verificar_y_actualizar_logros()

        self.resultados_text.delete("1.0", tk.END)
        self.resultados_text.insert(tk.END, f"🧠 Emoción detectada: {emocion.upper()}\n\n")
        self.resultados_text.insert(tk.END, f"✨ Frase motivadora: {frase}\n\n")
        self.resultados_text.insert(tk.END, f"📘 TÉCNICA RECOMENDADA:\n{tecnica}\n\n")
        self.resultados_text.insert(tk.END, f"💎 Has ganado {puntos_ganados} puntos.\n")
        if nuevos_logros:
            self.resultados_text.insert(tk.END, f"🏆 ¡Nuevos logros: {', '.join(nuevos_logros)}!\n")

        estudio, descanso, ciclos = obtener_config_temporizador(emocion)
        self.spin_estudio.delete(0, tk.END)
        self.spin_estudio.insert(0, str(estudio))
        self.spin_descanso.delete(0, tk.END)
        self.spin_descanso.insert(0, str(descanso))
        self.spin_ciclos.delete(0, tk.END)
        self.spin_ciclos.insert(0, str(ciclos))
        self.aplicar_tiempos_manual()

        self.lbl_tecnica_timer.config(text=f"Técnica: {tecnica[:50]}...")
        self.lbl_emocion_timer.config(text=f"Emoción: {emocion.capitalize()}")
        self.tecnica_combobox.set(self._nombre_tecnica_para_combobox(emocion))

        self.btn_completar.config(state=tk.NORMAL)
        self.btn_recurso.config(state=tk.NORMAL)
        self.btn_cargar_sugerido.config(state=tk.NORMAL)
        self.btn_iniciar.config(state=tk.NORMAL)
        self.btn_reiniciar.config(state=tk.NORMAL)

        self.actualizar_puntos_racha()
        self.actualizar_lista_logros()

    def _nombre_tecnica_para_combobox(self, emocion):
        mapeo = {
            "feliz": "🎉 Deep Work (feliz)",
            "triste": "😔 Micro-logros (triste)",
            "estresado": "🧘 Pomodoro Relajado (estresado)",
            "enojado": "😤 Reencuadre y descarga (enojado)",
            "cansado": "💤 Estudio activo con siesta (cansado)",
            "ansioso": "🌿 Calma y organización (ansioso)"
        }
        return mapeo.get(emocion, "🎉 Deep Work (feliz)")

    def _emocion_desde_combobox(self, nombre_tecnica):
        if "Deep Work" in nombre_tecnica:
            return "feliz"
        elif "Micro-logros" in nombre_tecnica:
            return "triste"
        elif "Pomodoro Relajado" in nombre_tecnica:
            return "estresado"
        elif "Reencuadre" in nombre_tecnica:
            return "enojado"
        elif "siesta" in nombre_tecnica:
            return "cansado"
        elif "Calma" in nombre_tecnica:
            return "ansioso"
        return "feliz"

    def cargar_tecnica_manual(self, event=None):
        seleccion = self.tecnica_combobox.get()
        if not seleccion:
            return
        emocion_manual = self._emocion_desde_combobox(seleccion)
        tecnica_texto = recomendar_tecnica(emocion_manual)
        self.emocion_actual = emocion_manual
        self.tecnica_actual = tecnica_texto
        self.tecnica_seleccionada = tecnica_texto

        self.resultados_text.delete("1.0", tk.END)
        self.resultados_text.insert(tk.END, f"🧠 Técnica seleccionada manualmente: {emocion_manual.upper()}\n\n")
        self.resultados_text.insert(tk.END, f"📘 DESCRIPCIÓN:\n{tecnica_texto}\n\n")
        self.resultados_text.insert(tk.END, "⚙️ Puedes ajustar los tiempos abajo e iniciar el temporizador.\n")

        estudio, descanso, ciclos = obtener_config_temporizador(emocion_manual)
        self.spin_estudio.delete(0, tk.END)
        self.spin_estudio.insert(0, str(estudio))
        self.spin_descanso.delete(0, tk.END)
        self.spin_descanso.insert(0, str(descanso))
        self.spin_ciclos.delete(0, tk.END)
        self.spin_ciclos.insert(0, str(ciclos))
        self.aplicar_tiempos_manual()

        self.lbl_tecnica_timer.config(text=f"Técnica: {tecnica_texto[:50]}...")
        self.lbl_emocion_timer.config(text=f"Emoción: {emocion_manual.capitalize()}")

        self.btn_completar.config(state=tk.NORMAL)
        self.btn_recurso.config(state=tk.NORMAL)
        self.btn_cargar_sugerido.config(state=tk.NORMAL)
        self.btn_iniciar.config(state=tk.NORMAL)
        self.btn_reiniciar.config(state=tk.NORMAL)

    def completar_tecnica(self):
        if not self.tecnica_actual:
            messagebox.showwarning("No hay técnica", "Primero analiza o selecciona una técnica.")
            return
        conn = db.get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM sesiones WHERE completada=0 ORDER BY fecha DESC LIMIT 1")
        row = cursor.fetchone()
        if row:
            sesion_id = row['id']
            cursor.execute("UPDATE sesiones SET completada=1, puntos_ganados = puntos_ganados + ? WHERE id=?", 
                           (db.PUNTOS_COMPLETAR_TECNICA, sesion_id))
            cursor.execute("UPDATE config SET valor = CAST(valor AS INTEGER) + ? WHERE clave='puntos_totales'", 
                           (db.PUNTOS_COMPLETAR_TECNICA,))
            conn.commit()
            db.actualizar_racha()
            nuevos_logros = gm.verificar_y_actualizar_logros()
            self.resultados_text.insert(tk.END, f"\n✅ ¡Excelente! +{db.PUNTOS_COMPLETAR_TECNICA} puntos.\n")
            if nuevos_logros:
                self.resultados_text.insert(tk.END, f"🏆 Nuevos logros: {', '.join(nuevos_logros)}\n")
            self.actualizar_puntos_racha()
            self.actualizar_lista_logros()
        else:
            puntos = db.registrar_sesion(self.emocion_actual, self.tecnica_actual, completada=True)
            self.resultados_text.insert(tk.END, f"\n✅ Has completado la técnica manualmente. +{puntos} puntos.\n")
            self.actualizar_puntos_racha()
        conn.close()
        self.btn_completar.config(state=tk.DISABLED)

    def mostrar_recurso(self):
        if not self.emocion_actual:
            messagebox.showwarning("Sin emoción", "Primero analiza o selecciona una técnica.")
            return
        recurso = recomendar_recurso(self.emocion_actual)
        messagebox.showinfo("Recurso recomendado", recurso)

    # ================== Temporizador ==================
    def aplicar_tiempos_manual(self):
        try:
            self.timer_estudio_min = int(self.spin_estudio.get())
            self.timer_descanso_min = int(self.spin_descanso.get())
            self.ciclos_totales = int(self.spin_ciclos.get())
            self.ciclo_actual = 1
            self.modo = "estudio"
            self.tiempo_restante_seg = self.timer_estudio_min * 60
            self.actualizar_interfaz_timer()
            self.modo_label.config(text="Modo: ESTUDIO", fg=COLOR_SECUNDARIO)
            self.ciclo_label.config(text=f"Ciclo {self.ciclo_actual} / {self.ciclos_totales}")
            self.detener_timer()
            self.btn_pausar.config(state=tk.DISABLED)
        except:
            messagebox.showerror("Error", "Ingresa números válidos")

    def cargar_tiempos_sugeridos(self):
        if self.emocion_actual:
            estudio, descanso, ciclos = obtener_config_temporizador(self.emocion_actual)
            self.spin_estudio.delete(0, tk.END)
            self.spin_estudio.insert(0, str(estudio))
            self.spin_descanso.delete(0, tk.END)
            self.spin_descanso.insert(0, str(descanso))
            self.spin_ciclos.delete(0, tk.END)
            self.spin_ciclos.insert(0, str(ciclos))
            self.aplicar_tiempos_manual()
            messagebox.showinfo("Tiempos cargados", f"Se aplicaron {estudio} min estudio, {descanso} min descanso, {ciclos} ciclos.")
        else:
            messagebox.showwarning("Sin emoción", "Analiza tu estado de ánimo primero.")

    def iniciar_timer(self):
        if self.timer_activo and not self.timer_pausado:
            return
        if self.tiempo_restante_seg <= 0:
            self.aplicar_tiempos_manual()
        self.timer_activo = True
        self.timer_pausado = False
        self.btn_pausar.config(state=tk.NORMAL)
        self.btn_iniciar.config(state=tk.DISABLED)
        self.btn_reiniciar.config(state=tk.NORMAL)
        self.actualizar_timer()

    def pausar_timer(self):
        if self.timer_activo and not self.timer_pausado:
            self.timer_pausado = True
            self.btn_pausar.config(state=tk.DISABLED)
            self.btn_iniciar.config(state=tk.NORMAL)

    def reiniciar_timer(self):
        self.detener_timer()
        self.aplicar_tiempos_manual()
        self.btn_iniciar.config(state=tk.NORMAL)
        self.btn_pausar.config(state=tk.DISABLED)
        self.timer_activo = False

    def detener_timer(self):
        self.timer_activo = False
        self.timer_pausado = False
        if self.after_id:
            self.root.after_cancel(self.after_id)
            self.after_id = None

    def actualizar_timer(self):
        if not self.timer_activo or self.timer_pausado:
            return
        if self.tiempo_restante_seg <= 0:
            if self.modo == "estudio":
                puntos = db.registrar_ciclo(self.emocion_actual, self.timer_estudio_min, self.timer_descanso_min)
                self.actualizar_ciclos()
                self.actualizar_puntos_racha()
                nuevos = gm.verificar_y_actualizar_logros()
                if nuevos:
                    messagebox.showinfo("Logro desbloqueado", f"¡Has desbloqueado: {', '.join(nuevos)}!")
                if self.ciclo_actual < self.ciclos_totales:
                    self.modo = "descanso"
                    self.tiempo_restante_seg = self.timer_descanso_min * 60
                    self.modo_label.config(text="Modo: DESCANSO", fg=COLOR_EXITO)
                    messagebox.showinfo("Descanso", "¡Ciclo completado! Tómate un descanso.")
                else:
                    self.timer_activo = False
                    self.modo_label.config(text="¡SESIÓN COMPLETADA!", fg=COLOR_ACCENTO)
                    self.progress_bar['value'] = 100
                    self.reloj_label.config(text="00:00")
                    messagebox.showinfo("Éxito", f"¡Felicidades! Completaste {self.ciclos_totales} ciclos.")
                    self.btn_iniciar.config(state=tk.NORMAL)
                    self.btn_pausar.config(state=tk.DISABLED)
                    return
            else:
                self.modo = "estudio"
                self.ciclo_actual += 1
                self.tiempo_restante_seg = self.timer_estudio_min * 60
                self.modo_label.config(text="Modo: ESTUDIO", fg=COLOR_SECUNDARIO)
                self.ciclo_label.config(text=f"Ciclo {self.ciclo_actual} / {self.ciclos_totales}")
                messagebox.showinfo("Estudio", "Descanso terminado. ¡Vuelve a estudiar!")
            self.actualizar_interfaz_timer()
            self.after_id = self.root.after(1000, self.actualizar_timer)
        else:
            self.tiempo_restante_seg -= 1
            self.actualizar_interfaz_timer()
            self.after_id = self.root.after(1000, self.actualizar_timer)

    def actualizar_interfaz_timer(self):
        minutos = self.tiempo_restante_seg // 60
        segundos = self.tiempo_restante_seg % 60
        self.reloj_label.config(text=f"{minutos:02d}:{segundos:02d}")
        if self.modo == "estudio":
            total = self.timer_estudio_min * 60
        else:
            total = self.timer_descanso_min * 60
        if total > 0:
            valor = (total - self.tiempo_restante_seg) / total * 100
        else:
            valor = 0
        self.progress_bar['value'] = valor

    def abrir_diario(self):
        DiaryWindow(self.root)
        self.actualizar_puntos_racha()
        self.actualizar_lista_logros()

    def mostrar_logros(self):
        logros = gm.obtener_logros_desbloqueados()
        if logros:
            mensaje = "🏆 TUS LOGROS:\n\n" + "\n".join(f"• {l}" for l in logros)
        else:
            mensaje = "Aún no has desbloqueado logros. Sigue usando StudyMate."
        messagebox.showinfo("Mis logros", mensaje)

def main():
    root = tk.Tk()
    db.inicializar_bd()
    app = StudyMateApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()