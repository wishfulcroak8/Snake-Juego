import math
import random
import pygame
from constants import (
    TAMANO_CELDA, COLUMNAS, FILAS,
    COLOR_COMIDA, COLOR_BRILLO_COMIDA, COLOR_HOJA, COLOR_TALLO,
)


class Food:
    """Representa la comida que aparece en el tablero."""

    def __init__(self):
        self.posicion = (0, 0)
        self.semilla_tiempo = pygame.time.get_ticks()

    def nueva_posicion(self, cuerpo_serpiente):
        """Genera una posición aleatoria que no esté sobre la serpiente."""
        while True:
            x = random.randint(0, COLUMNAS - 1)
            y = random.randint(0, FILAS - 1)
            if (x, y) not in cuerpo_serpiente:
                self.posicion = (x, y)
                break
        self.semilla_tiempo = pygame.time.get_ticks()  # reinicia el pulso

    def dibujar(self, superficie):
        """Dibuja una manzana pulsante con halo, tallo y hoja."""
        x, y = self.posicion
        cx = x * TAMANO_CELDA + TAMANO_CELDA // 2
        cy = y * TAMANO_CELDA + TAMANO_CELDA // 2

        t = (pygame.time.get_ticks() - self.semilla_tiempo) / 1000.0
        pulso = 1.0 + 0.12 * math.sin(t * 5.0)

        # Halo suave detrás de la manzana
        halo = pygame.Surface((TAMANO_CELDA * 2, TAMANO_CELDA * 2), pygame.SRCALPHA)
        pygame.draw.circle(halo, (*COLOR_COMIDA, 45),
                           (TAMANO_CELDA, TAMANO_CELDA), int(14 * pulso))
        superficie.blit(halo, (cx - TAMANO_CELDA, cy - TAMANO_CELDA))

        # Cuerpo, brillo, tallo y hoja
        radio = int(7 * pulso)
        pygame.draw.circle(superficie, COLOR_COMIDA, (cx, cy + 1), radio)
        pygame.draw.circle(superficie, COLOR_BRILLO_COMIDA, (cx - 2, cy - 1), max(radio // 3, 1))
        pygame.draw.line(superficie, COLOR_TALLO,
                         (cx, cy + 1 - radio), (cx + 1, cy - radio - 3), 2)
        pygame.draw.ellipse(superficie, COLOR_HOJA, (cx + 1, cy - radio - 4, 6, 4))