import pygame

# -------------------------
# Tablero y ventana
# -------------------------
TAMANO_CELDA = 20
COLUMNAS = 30
FILAS = 30

ALTO_HUD = 64
ANCHO_VENTANA = COLUMNAS * TAMANO_CELDA          # 600
ALTO_VENTANA = FILAS * TAMANO_CELDA + ALTO_HUD   # 664

# -------------------------
# Paleta de colores (RGB)
# -------------------------
COLOR_HUD = (24, 26, 32)
COLOR_TABLERO_A = (28, 30, 36)
COLOR_TABLERO_B = (33, 36, 43)
COLOR_LINEA_HUD = (60, 64, 72)

COLOR_CABEZA = (120, 240, 130)
COLOR_CUERPO = (40, 180, 90)
COLOR_COLA = (20, 110, 60)

COLOR_COMIDA = (230, 70, 60)
COLOR_BRILLO_COMIDA = (255, 150, 130)
COLOR_HOJA = (90, 200, 90)
COLOR_TALLO = (120, 80, 40)

COLOR_TEXTO = (240, 240, 240)
COLOR_TEXTO_SUAVE = (150, 155, 165)
COLOR_ACENTO = (250, 200, 60)

# -------------------------
# Ritmo del juego
# -------------------------
VELOCIDAD_INICIAL = 8.0      # movimientos de la serpiente por segundo
INCREMENTO_VELOCIDAD = 0.35
VELOCIDAD_MAXIMA = 18.0
FPS_RENDER = 60              # cuadros de dibujo por segundo