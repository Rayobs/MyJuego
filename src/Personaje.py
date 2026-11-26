import pygame

class Personaje():
    def __init__(self,juego):
        super().__init__()
        self.pa_alto = juego.pantalla_alto
        self.pa_ancho = juego.pantalla_ancho