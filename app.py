import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk
from mascota_logica import MascotaLogica
from audio_manager import play_confirm, play_error, play_game_over, play_intro
import sys
import os
import random


def resource_path(relative_path):
    """Obtiene la ruta absoluta al recurso, funciona para desarrollo y para PyInstaller."""
    # Comprobamos si el script está "congelado" (empaquetado por PyInstaller)
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        # Si es así, la base es la carpeta temporal creada por PyInstaller
        base_path = sys._MEIPASS  # type: ignore
    else:
        # Si no, es la ruta normal del script en desarrollo
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)


class MascotaApp(tk.Tk):
    def __init__(self):
        super().__init__()

        self.disenos_disponibles = ["neo", "trinity", "morpheus", "niobe", "merovingio"]
        self.diseno_actual = random.choice(self.disenos_disponibles)
        self.title(f"Tkinter Pet: {self.diseno_actual.title()}")
        self.geometry("400x450")
        self.resizable(False, False)

        self.animacion_en_curso = False
        self.frames_gif = []
        self.idx_frame_actual = 0
        self.id_temporizador_inactividad = None

        self.logica = MascotaLogica(self.diseno_actual.title())
        self.configurar_estilos_y_widgets()

        self.actualizar_ui_completa()
        self.reiniciar_temporizador_inactividad()
        self.protocol("WM_DELETE_WINDOW", self.al_cerrar_ventana)

    def configurar_estilos_y_widgets(self):
        """Centraliza la configuración de la UI."""
        self.COLOR_FONDO = "#0D0D0D"
        self.COLOR_TEXTO = "#00FF41"
        self.COLOR_TEXTO_SECUNDARIO = "#008F39"
        self.COLOR_ROJO_ALERTA = "#FF0000"
        self.COLOR_AMARILLO = "#FFFF00"
        self.config(bg=self.COLOR_FONDO)

        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure(
            "verde.Horizontal.TProgressbar",
            background=self.COLOR_TEXTO,
            troughcolor=self.COLOR_FONDO,
            bordercolor=self.COLOR_TEXTO,
        )
        style.configure(
            "amarillo.Horizontal.TProgressbar",
            background=self.COLOR_AMARILLO,
            troughcolor=self.COLOR_FONDO,
            bordercolor=self.COLOR_AMARILLO,
        )
        style.configure(
            "rojo.Horizontal.TProgressbar",
            background=self.COLOR_ROJO_ALERTA,
            troughcolor=self.COLOR_FONDO,
            bordercolor=self.COLOR_ROJO_ALERTA,
        )
        style.configure(
            "matrix.TButton",
            background=self.COLOR_FONDO,
            foreground=self.COLOR_TEXTO,
            bordercolor=self.COLOR_TEXTO_SECUNDARIO,
            font=("Consolas", 10, "bold"),
        )
        style.map(
            "matrix.TButton",
            background=[("active", self.COLOR_TEXTO_SECUNDARIO)],
            foreground=[("active", self.COLOR_FONDO)],
        )
        style.configure("TFrame", background=self.COLOR_FONDO)

        imagen_frame = tk.Frame(
            self,
            width=200,
            height=200,
            bg=self.COLOR_FONDO,
            relief="solid",
            borderwidth=1,
        )
        imagen_frame.pack(pady=10)
        imagen_frame.pack_propagate(False)
        self.imagen_label = tk.Label(imagen_frame, bg=self.COLOR_FONDO)
        self.imagen_label.place(relx=0.5, rely=0.5, anchor="center")

        stats_frame = ttk.Frame(self, padding="10", style="TFrame")
        stats_frame.pack(fill="x", padx=10)
        ttk.Label(
            stats_frame,
            text="Hambre:",
            background=self.COLOR_FONDO,
            foreground=self.COLOR_TEXTO,
        ).grid(row=0, column=0, sticky="w")
        self.hambre_bar = ttk.Progressbar(
            stats_frame, length=200, style="verde.Horizontal.TProgressbar"
        )
        self.hambre_bar.grid(row=0, column=1, padx=5)
        ttk.Label(
            stats_frame,
            text="Felicidad:",
            background=self.COLOR_FONDO,
            foreground=self.COLOR_TEXTO,
        ).grid(row=1, column=0, sticky="w")
        self.felicidad_bar = ttk.Progressbar(
            stats_frame, length=200, style="verde.Horizontal.TProgressbar"
        )
        self.felicidad_bar.grid(row=1, column=1, padx=5)

        actions_frame = ttk.Frame(self, padding="10", style="TFrame")
        actions_frame.pack(pady=10)
        self.btn_alimentar = ttk.Button(
            actions_frame,
            text="Alimentar",
            command=self.alimentar_mascota,
            style="matrix.TButton",
        )
        self.btn_alimentar.pack(side="left", padx=5)
        self.btn_jugar = ttk.Button(
            actions_frame,
            text="Jugar",
            command=self.jugar_con_mascota,
            style="matrix.TButton",
        )
        self.btn_jugar.pack(side="left", padx=5)
        self.btn_especial = ttk.Button(
            actions_frame,
            text="Acción Especial",
            command=self.realizar_accion_especial,
            style="matrix.TButton",
        )
        self.btn_especial.pack(side="left", padx=5)

        self.status_label = ttk.Label(
            self,
            text="¡Bienvenido!",
            font=("Consolas", 10, "italic"),
            background=self.COLOR_FONDO,
            foreground=self.COLOR_TEXTO_SECUNDARIO,
        )
        self.status_label.pack(pady=5)
        self.mood_label = ttk.Label(
            self,
            text="Estado: --",
            font=("Consolas", 12, "bold"),
            background=self.COLOR_FONDO,
            foreground=self.COLOR_TEXTO,
        )
        self.mood_label.pack(pady=5)
        self.hint_label = ttk.Label(
            self,
            text="Recomendación: --",
            background=self.COLOR_FONDO,
            foreground=self.COLOR_TEXTO_SECUNDARIO,
        )
        self.hint_label.pack(pady=5)

    # --- Lógica de Tiempo ---
    def reiniciar_temporizador_inactividad(self):
        if self.id_temporizador_inactividad:
            self.after_cancel(self.id_temporizador_inactividad)
        self.id_temporizador_inactividad = self.after(
            3000, self.pasar_tiempo_por_inactividad
        )

    def detener_temporizador_inactividad(self):
        if self.id_temporizador_inactividad:
            self.after_cancel(self.id_temporizador_inactividad)
        self.id_temporizador_inactividad = None

    def pasar_tiempo_por_inactividad(self):
        if not self.logica.esta_viva:
            return
        self.logica.pasar_tiempo()
        if not self.logica.esta_viva:
            self.manejar_muerte()
        else:
            self.actualizar_ui_completa()
            self.reiniciar_temporizador_inactividad()

    # --- Acciones del Jugador (CORREGIDAS) ---
    def alimentar_mascota(self):
        if self.animacion_en_curso:
            return
        self.reiniciar_temporizador_inactividad()
        resultado = self.logica.alimentar()
        if resultado == "comio":
            play_confirm()
            self.status_label.config(text=f"{self.logica.nombre} ha comido.")
            self.reproducir_gif("comiendo.gif", self.actualizar_ui_completa)
        else:
            # play_error()
            self.status_label.config(text=f"{self.logica.nombre} está lleno.")
            self.actualizar_ui_completa()

    def jugar_con_mascota(self):
        if self.animacion_en_curso:
            return
        self.reiniciar_temporizador_inactividad()
        if self.logica.jugar():
            play_confirm()
            self.status_label.config(text=f"¡Estás jugando con {self.logica.nombre}!")
            self.reproducir_gif("jugando.gif", self.actualizar_ui_completa)
        else:
            # play_error()
            self.status_label.config(text=f"{self.logica.nombre} tiene mucha hambre.")
            self.actualizar_ui_completa()

    def realizar_accion_especial(self):
        if self.animacion_en_curso:
            return
        self.reiniciar_temporizador_inactividad()
        if self.logica.accion_especial():
            play_confirm()
            self.status_label.config(text=f"¡{self.logica.nombre} hace algo increíble!")
            self.reproducir_gif("especial.gif", self.actualizar_ui_completa)
        else:
            # play_error()
            self.status_label.config(
                text=f"{self.logica.nombre} no tiene energía para esto."
            )
            self.actualizar_ui_completa()

    # --- Lógica de UI y Animación (CORREGIDA) ---
    def actualizar_ui_completa(self):
        if self.animacion_en_curso:
            return
        hambre_val, felicidad_val = self.logica.hambre, self.logica.felicidad
        self.hambre_bar["value"], self.felicidad_bar["value"] = (
            hambre_val,
            felicidad_val,
        )
        self.hambre_bar.config(
            style=(
                "rojo.Horizontal.TProgressbar"
                if hambre_val > 70
                else (
                    "amarillo.Horizontal.TProgressbar"
                    if hambre_val > 40
                    else "verde.Horizontal.TProgressbar"
                )
            )
        )
        self.felicidad_bar.config(
            style=(
                "rojo.Horizontal.TProgressbar"
                if felicidad_val < 30
                else (
                    "amarillo.Horizontal.TProgressbar"
                    if felicidad_val < 60
                    else "verde.Horizontal.TProgressbar"
                )
            )
        )
        estado_info = self.logica.get_info_estado()
        self.cargar_imagen(f"{estado_info['clave']}.gif")
        self.mood_label.config(text=f"Estado: {estado_info['texto']}")
        self.hint_label.config(text=f"Recomendación: {estado_info['hint']}")

    def construir_ruta_asset(self, filename):
        ruta_relativa = os.path.join("assets", "images", self.diseno_actual, filename)
        return resource_path(ruta_relativa)

    def cargar_imagen(self, filename):
        try:
            path = self.construir_ruta_asset(filename)
            img = Image.open(path)
            img.thumbnail((200, 200))
            self.photo_img = ImageTk.PhotoImage(img)
            self.imagen_label.config(image=self.photo_img)
        except FileNotFoundError:
            self.status_label.config(text=f"Error: No se encontró {filename}")

    def reproducir_gif(self, filename, callback):
        if self.animacion_en_curso:
            return
        self.animacion_en_curso = True
        self.detener_temporizador_inactividad()
        self.frames_gif = []
        self.idx_frame_actual = 0
        try:
            path = self.construir_ruta_asset(filename)
            gif = Image.open(path)
            num_frames = getattr(gif, "n_frames", 1)
            if num_frames > 1:
                for i in range(num_frames):
                    gif.seek(i)
                    duracion = gif.info.get("duration", 100)
                    frame = gif.copy().convert("RGBA")
                    frame.thumbnail((200, 200))
                    self.frames_gif.append((ImageTk.PhotoImage(frame), duracion))
                self.animar_siguiente_frame(callback)
            else:
                self.cargar_imagen(filename)
                self.update()
                self.after(1200, lambda: self.finalizar_animacion(callback))
        except FileNotFoundError:
            self.status_label.config(
                text=f"Error: No se encontró la animación {filename}"
            )
            self.finalizar_animacion(callback)

    def animar_siguiente_frame(self, callback):
        if self.idx_frame_actual < len(self.frames_gif):
            frame_img, duracion = self.frames_gif[self.idx_frame_actual]
            self.imagen_label.config(image=frame_img)
            self.idx_frame_actual += 1
            self.after(duracion, self.animar_siguiente_frame, callback)
        else:
            self.finalizar_animacion(callback)

    def finalizar_animacion(self, callback):
        self.animacion_en_curso = False
        self.reiniciar_temporizador_inactividad()
        if callback:
            callback()

    # --- Lógica de Fin de Juego ---
    def manejar_muerte(self):
        play_error()
        self.detener_temporizador_inactividad()
        self.actualizar_ui_completa()
        self.update_idletasks()
        self.status_label.config(
            text=f"GAME OVER: {self.logica.nombre} se ha desconectado.",
            foreground=self.COLOR_ROJO_ALERTA,
        )
        self.btn_alimentar.config(state="disabled")
        self.btn_jugar.config(state="disabled")
        self.btn_especial.config(state="disabled")

    def al_cerrar_ventana(self):
        """
        Esta función se ejecuta cuando el usuario hace clic en la 'X'.
        """
        play_game_over()
        # para que la próxima actualización de UI muestre el estado correcto.
        self.logica.esta_viva = False
        # Forzamos a Tkinter a procesar los eventos pendientes (como el cambio de texto)
        self.update_idletasks()
        # Le damos un instante para que el sonido comience a reproducirse
        # antes de que la aplicación se cierre por completo.
        # 500ms (medio segundo) suele ser suficiente.
        self.after(4000, self.destroy)


if __name__ == "__main__":
    play_intro()
    app = MascotaApp()
    app.mainloop()
