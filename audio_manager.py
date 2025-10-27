import os
import sys
from threading import Thread
from typing import Callable


# ==============================================================================
# 1. FUNCIÓN ROBUSTA PARA ENCONTRAR RECURSOS
# ==============================================================================
def resource_path(relative_path: str) -> str:
    """
    Obtiene la ruta absoluta al recurso. Funciona para desarrollo
    y para ejecutables de PyInstaller.
    """
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        ### CORRECCIÓN 1: Le decimos al linter que ignore este falso positivo ###
        # Sabemos que _MEIPASS existirá cuando 'frozen' sea True.
        base_path = sys._MEIPASS  # type: ignore
    else:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)


# ==============================================================================
# 2. CARGADOR DE SONIDO A PRUEBA DE ERRORES Y LINTERS
# ==============================================================================


def _playsound_fallback(path: str, block: bool = True):
    """Función de reemplazo que no hace nada si 'playsound' no está instalado."""
    print(
        f"Advertencia: La librería 'playsound' no está instalada. No se reproducirá {os.path.basename(path)}."
    )
    pass


try:
    ### CORRECCIÓN 2: Le decimos al linter que ignore este falso positivo ###
    # Sabemos que el try...except maneja el caso de que la importación falle.
    from playsound import playsound as _playsound_real  # type: ignore

    PLAYSOUND_AVAILABLE = True
    _playsound_func: Callable = _playsound_real
except ImportError:
    PLAYSOUND_AVAILABLE = False
    _playsound_func: Callable = _playsound_fallback


def _play_sound(filename: str):
    """Función interna para reproducir un sonido empaquetado en un hilo."""
    # Construimos la ruta al asset usando nuestra función robusta
    path = resource_path(os.path.join("assets", "sounds", filename))

    try:
        # Usamos nuestra variable _playsound_func que siempre está definida
        thread = Thread(
            target=_playsound_func, args=(path,), kwargs={"block": False}, daemon=True
        )
        thread.start()
    except Exception as e:
        # Atrapa errores si el archivo no existe o está corrupto
        print(f"Advertencia: No se pudo reproducir el sonido '{filename}'. Error: {e}")


# ==============================================================================
# 3. FUNCIONES PÚBLICAS (Sin cambios)
# ==============================================================================


def play_confirm():
    """Sonido para una acción exitosa."""
    _play_sound("confirm.mp3")


def play_error():
    """Sonido para una acción fallida o un error."""
    _play_sound("error.mp3")


def play_game_over():
    """Sonido para el fin del juego."""
    _play_sound("game_over.mp3")


def play_intro():
    """Sonido para el inicio del juego."""
    _play_sound("intro.mp3")
