import random
import pygame
from snake import Snake
from food import Food
from effects import SistemaParticulas
from constants import (
    ANCHO_VENTANA, ALTO_VENTANA, ALTO_HUD,
    COLUMNAS, FILAS, TAMANO_CELDA,
    COLOR_HUD, COLOR_TABLERO_A, COLOR_TABLERO_B, COLOR_LINEA_HUD,
    COLOR_TEXTO, COLOR_TEXTO_SUAVE, COLOR_ACENTO, COLOR_COMIDA, COLOR_CUERPO,
    VELOCIDAD_INICIAL, INCREMENTO_VELOCIDAD, VELOCIDAD_MAXIMA, FPS_RENDER,
)


class Game:
    """Controla el bucle principal, los eventos y los estados del juego."""

    def __init__(self):
        pygame.init()
        self.pantalla = pygame.display.set_mode((ANCHO_VENTANA, ALTO_VENTANA))
        pygame.display.set_caption("Snake")
        self.reloj = pygame.time.Clock()

        self.fuente_hud = pygame.font.Font(None, 28)
        self.fuente_media = pygame.font.Font(None, 34)
        self.fuente_grande = pygame.font.Font(None, 68)

        self.fondo_tablero = self._construir_fondo()
        self.tablero = pygame.Surface((COLUMNAS * TAMANO_CELDA, FILAS * TAMANO_CELDA))

        self.record = self._cargar_record()
        self.reiniciar()
        self.estado = "inicio"

    # -------------------------
    # Preparación
    # -------------------------
    def _construir_fondo(self):
        """Tablero ajedrezado en dos tonos, generado una sola vez."""
        fondo = pygame.Surface((COLUMNAS * TAMANO_CELDA, FILAS * TAMANO_CELDA))
        for fila in range(FILAS):
            for col in range(COLUMNAS):
                color = COLOR_TABLERO_A if (fila + col) % 2 == 0 else COLOR_TABLERO_B
                pygame.draw.rect(fondo, color,
                                 (col * TAMANO_CELDA, fila * TAMANO_CELDA,
                                  TAMANO_CELDA, TAMANO_CELDA))
        return fondo

    def _cargar_record(self):
        try:
            with open("record.txt", "r") as archivo:
                return int(archivo.read().strip())
        except (FileNotFoundError, ValueError):
            return 0

    def _guardar_record(self):
        with open("record.txt", "w") as archivo:
            archivo.write(str(self.record))

    def reiniciar(self):
        """Reinicia todos los estados de la partida."""
        self.serpiente = Snake()
        self.comida = Food()
        self.comida.nueva_posicion(self.serpiente.cuerpo)
        self.particulas = SistemaParticulas()
        self.puntos = 0
        self.velocidad = VELOCIDAD_INICIAL
        self.pausa = False
        self.nuevo_record = False

    # -------------------------
    # Eventos
    # -------------------------
    def manejar_eventos(self):
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                return False
            if evento.type != pygame.KEYDOWN:
                continue

            if evento.key == pygame.K_ESCAPE:
                return False

            if self.estado == "inicio":
                if evento.key in (pygame.K_SPACE, pygame.K_UP, pygame.K_DOWN,
                                  pygame.K_LEFT, pygame.K_RIGHT):
                    self.estado = "jugando"
                    self._aplicar_tecla(evento.key)
            elif self.estado == "jugando":
                if evento.key == pygame.K_p:
                    self.pausa = not self.pausa
                else:
                    self._aplicar_tecla(evento.key)
            elif self.estado == "perdido":
                if evento.key == pygame.K_SPACE:
                    self.reiniciar()
                    self.estado = "jugando"
        return True

    def _aplicar_tecla(self, tecla):
        if tecla == pygame.K_UP:
            self.serpiente.cambiar_direccion((0, -1))
        elif tecla == pygame.K_DOWN:
            self.serpiente.cambiar_direccion((0, 1))
        elif tecla == pygame.K_LEFT:
            self.serpiente.cambiar_direccion((-1, 0))
        elif tecla == pygame.K_RIGHT:
            self.serpiente.cambiar_direccion((1, 0))

    # -------------------------
    # Lógica (paso fijo)
    # -------------------------
    def paso_logica(self):
        """Un movimiento completo de la serpiente."""
        self.serpiente.mover()

        if self.serpiente.cuerpo[0] == self.comida.posicion:
            self.serpiente.crecer = True
            self.puntos += 10
            self.velocidad = min(self.velocidad + INCREMENTO_VELOCIDAD, VELOCIDAD_MAXIMA)
            cx = self.comida.posicion[0] * TAMANO_CELDA + TAMANO_CELDA // 2
            cy = self.comida.posicion[1] * TAMANO_CELDA + TAMANO_CELDA // 2
            self.particulas.explosion(cx, cy, COLOR_COMIDA)
            self.comida.nueva_posicion(self.serpiente.cuerpo)

        if self.serpiente.colisiona_pared() or self.serpiente.colisiona_consigo():
            self._terminar_partida()

    def _terminar_partida(self):
        self.estado = "perdido"
        self.tiempo_muerte = pygame.time.get_ticks()
        cx = self.serpiente.cuerpo[0][0] * TAMANO_CELDA + TAMANO_CELDA // 2
        cy = self.serpiente.cuerpo[0][1] * TAMANO_CELDA + TAMANO_CELDA // 2
        self.particulas.explosion(cx, cy, COLOR_CUERPO, cantidad=22)
        if self.puntos > self.record:
            self.record = self.puntos
            self.nuevo_record = True
            self._guardar_record()

    # -------------------------
    # Dibujo
    # -------------------------
    def dibujar(self):
        ahora = pygame.time.get_ticks()
        self.pantalla.fill(COLOR_HUD)

        # Screen shake breve al perder
        ox, oy = 0, 0
        if self.estado == "perdido" and ahora - self.tiempo_muerte < 250:
            ox = random.randint(-4, 4)
            oy = random.randint(-3, 3)

        self.tablero.blit(self.fondo_tablero, (0, 0))
        self.comida.dibujar(self.tablero)
        self.serpiente.dibujar(self.tablero)
        self.particulas.dibujar(self.tablero)

        # Flash rojo al perder
        if self.estado == "perdido":
            transcurrido = ahora - self.tiempo_muerte
            if transcurrido < 300:
                flash = pygame.Surface(self.tablero.get_size(), pygame.SRCALPHA)
                flash.fill((255, 60, 50, int(120 * (1 - transcurrido / 300))))
                self.tablero.blit(flash, (0, 0))

        self.pantalla.blit(self.tablero, (ox, ALTO_HUD + oy))
        self.dibujar_hud()

        if self.estado == "inicio":
            self.dibujar_overlay(["SNAKE", "", "Flechas: mover la serpiente",
                                  "P: pausa", "", "ESPACIO: comenzar"], COLOR_CUERPO)
        elif self.estado == "perdido":
            mensajes = ["GAME OVER", "", f"Puntos: {self.puntos}"]
            if self.nuevo_record:
                mensajes.append("¡Nuevo récord!")
            mensajes += ["", "ESPACIO: reintentar   ESC: salir"]
            self.dibujar_overlay(mensajes, COLOR_COMIDA)
        elif self.pausa:
            self.dibujar_overlay(["PAUSA", "", "P para continuar"], COLOR_ACENTO)

        pygame.display.flip()

    def dibujar_hud(self):
        texto_puntos = self.fuente_hud.render(f"Puntos: {self.puntos}", True, COLOR_TEXTO)
        texto_record = self.fuente_hud.render(f"Récord: {self.record}", True, COLOR_ACENTO)
        self.pantalla.blit(texto_puntos, (14, ALTO_HUD // 2 - texto_puntos.get_height() // 2))
        self.pantalla.blit(texto_record,
                           (ANCHO_VENTANA - texto_record.get_width() - 14,
                            ALTO_HUD // 2 - texto_record.get_height() // 2))
        pygame.draw.line(self.pantalla, COLOR_LINEA_HUD,
                         (0, ALTO_HUD - 1), (ANCHO_VENTANA, ALTO_HUD - 1), 2)

    def dibujar_overlay(self, lineas, color_titulo):
        """Superficie semitransparente con texto centrado sobre el tablero."""
        overlay = pygame.Surface((ANCHO_VENTANA, ALTO_VENTANA - ALTO_HUD), pygame.SRCALPHA)
        overlay.fill((10, 10, 14, 185))
        self.pantalla.blit(overlay, (0, ALTO_HUD))

        centro_x = ANCHO_VENTANA // 2
        centro_y = ALTO_HUD + (ALTO_VENTANA - ALTO_HUD) // 2
        alto_total = len(lineas) * 38
        y = centro_y - alto_total // 2

        for i, linea in enumerate(lineas):
            if not linea:
                y += 38
                continue
            fuente = self.fuente_grande if i == 0 else self.fuente_media
            color = color_titulo if i == 0 else COLOR_TEXTO
            texto = fuente.render(linea, True, color)
            self.pantalla.blit(texto, (centro_x - texto.get_width() // 2, y))
            y += 38

    # -------------------------
    # Bucle principal
    # -------------------------
    def ejecutar(self):
        """Render a 60 FPS con la lógica de movimiento en paso fijo."""
        corriendo = True
        ultimo = pygame.time.get_ticks()
        acumulador = 0.0

        while corriendo:
            ahora = pygame.time.get_ticks()
            dt = min((ahora - ultimo) / 1000.0, 0.1)
            ultimo = ahora

            corriendo = self.manejar_eventos()

            if self.estado == "jugando" and not self.pausa:
                acumulador += dt
                intervalo = 1.0 / self.velocidad
                while acumulador >= intervalo:
                    self.paso_logica()
                    acumulador -= intervalo
            else:
                acumulador = 0.0

            if not self.pausa:
                self.particulas.actualizar(dt)

            self.dibujar()
            self.reloj.tick(FPS_RENDER)

        pygame.quit()