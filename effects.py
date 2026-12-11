import math
import random
import pygame


class Particula:
    """Partícula individual con posición, velocidad y vida decreciente."""

    def __init__(self, x, y, color):
        angulo = random.uniform(0, 2 * math.pi)
        rapidez = random.uniform(40, 140)
        self.posicion = [float(x), float(y)]
        self.velocidad = [math.cos(angulo) * rapidez, math.sin(angulo) * rapidez]
        self.vida = 1.0
        self.decaimiento = random.uniform(1.8, 3.0)
        self.radio = random.uniform(1.5, 3.5)
        self.color = color

    def actualizar(self, dt):
        self.posicion[0] += self.velocidad[0] * dt
        self.posicion[1] += self.velocidad[1] * dt
        friccion = math.exp(-4.0 * dt)
        self.velocidad[0] *= friccion
        self.velocidad[1] *= friccion
        self.vida -= self.decaimiento * dt

    def dibujar(self, superficie):
        if self.vida <= 0:
            return
        color = tuple(int(c * self.vida) for c in self.color)
        pygame.draw.circle(superficie, color,
                           (int(self.posicion[0]), int(self.posicion[1])),
                           max(int(self.radio * self.vida), 1))


class SistemaParticulas:
    """Contenedor y actualizador de todas las partículas activas."""

    def __init__(self):
        self.particulas = []

    def explosion(self, x, y, color, cantidad=14):
        for _ in range(cantidad):
            self.particulas.append(Particula(x, y, color))

    def actualizar(self, dt):
        for particula in self.particulas:
            particula.actualizar(dt)
        self.particulas = [p for p in self.particulas if p.vida > 0]

    def dibujar(self, superficie):
        for particula in self.particulas:
            particula.dibujar(superficie)