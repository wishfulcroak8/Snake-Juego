import pygame
from constants import TAMANO_CELDA, COLUMNAS, FILAS, COLOR_CABEZA, COLOR_CUERPO, COLOR_COLA


def _mezclar(color_a, color_b, factor):
    """Interpola linealmente entre dos colores RGB."""
    return tuple(int(a + (b - a) * factor) for a, b in zip(color_a, color_b))


class Snake:
    """Representa a la serpiente y toda su lógica de movimiento."""

    def __init__(self):
        self.reiniciar()

    def reiniciar(self):
        """Coloca la serpiente en el centro con 3 segmentos."""
        x_inicial = COLUMNAS // 2
        y_inicial = FILAS // 2
        self.cuerpo = [
            (x_inicial, y_inicial),
            (x_inicial - 1, y_inicial),
            (x_inicial - 2, y_inicial),
        ]
        self.direccion = (1, 0)
        self.crecer = False

    def cambiar_direccion(self, nueva_direccion):
        """Cambia la dirección evitando que la serpiente se devuelva sobre sí misma."""
        dx, dy = nueva_direccion
        dx_actual, dy_actual = self.direccion
        if (dx + dx_actual, dy + dy_actual) != (0, 0):
            self.direccion = nueva_direccion

    def mover(self):
        """Desplaza la serpiente una celda según su dirección actual."""
        dx, dy = self.direccion
        cabeza_x, cabeza_y = self.cuerpo[0]
        nueva_cabeza = (cabeza_x + dx, cabeza_y + dy)

        self.cuerpo.insert(0, nueva_cabeza)

        if not self.crecer:
            self.cuerpo.pop()
        else:
            self.crecer = False

    def colisiona_pared(self):
        cabeza_x, cabeza_y = self.cuerpo[0]
        return cabeza_x < 0 or cabeza_x >= COLUMNAS or cabeza_y < 0 or cabeza_y >= FILAS

    def colisiona_consigo(self):
        return self.cuerpo[0] in self.cuerpo[1:]

    # -------------------------
    # Dibujo
    # -------------------------
    def _color_segmento(self, indice):
        """Degradado del cuerpo: más claro cerca de la cabeza."""
        factor = indice / max(len(self.cuerpo) - 1, 1)
        return _mezclar(COLOR_CUERPO, COLOR_COLA, factor)

    def dibujar(self, superficie):
        # Conectores: unen celdas contiguas para que el cuerpo se vea continuo
        for i in range(len(self.cuerpo) - 1):
            (x1, y1), (x2, y2) = self.cuerpo[i], self.cuerpo[i + 1]
            color = self._color_segmento(i)
            if x1 == x2:  # unión vertical
                rect = pygame.Rect(x1 * TAMANO_CELDA + 3, min(y1, y2) * TAMANO_CELDA + 3,
                                   TAMANO_CELDA - 6, TAMANO_CELDA + (TAMANO_CELDA - 6))
            else:         # unión horizontal
                rect = pygame.Rect(min(x1, x2) * TAMANO_CELDA + 3, y1 * TAMANO_CELDA + 3,
                                   TAMANO_CELDA + (TAMANO_CELDA - 6), TAMANO_CELDA - 6)
            pygame.draw.rect(superficie, color, rect)

        # Segmentos del cuerpo (de la cola hacia adelante)
        for i in range(len(self.cuerpo) - 1, 0, -1):
            x, y = self.cuerpo[i]
            rect = pygame.Rect(x * TAMANO_CELDA + 2, y * TAMANO_CELDA + 2,
                               TAMANO_CELDA - 4, TAMANO_CELDA - 4)
            pygame.draw.rect(superficie, self._color_segmento(i), rect, border_radius=6)

        # Cabeza con ojos orientados según la dirección
        x, y = self.cuerpo[0]
        rect_cabeza = pygame.Rect(x * TAMANO_CELDA + 1, y * TAMANO_CELDA + 1,
                                  TAMANO_CELDA - 2, TAMANO_CELDA - 2)
        pygame.draw.rect(superficie, COLOR_CABEZA, rect_cabeza, border_radius=7)
        self._dibujar_ojos(superficie, x, y)

    def _dibujar_ojos(self, superficie, x, y):
        cx = x * TAMANO_CELDA + TAMANO_CELDA // 2
        cy = y * TAMANO_CELDA + TAMANO_CELDA // 2
        dx, dy = self.direccion

        for lado in (1, -1):
            ex = cx + dx * 4 - dy * 4 * lado
            ey = cy + dy * 4 + dx * 4 * lado
            pygame.draw.circle(superficie, (255, 255, 255), (int(ex), int(ey)), 3)
            pygame.draw.circle(superficie, (15, 15, 20),
                               (int(ex + dx * 1.5), int(ey + dy * 1.5)), 1)