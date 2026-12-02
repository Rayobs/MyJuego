from Casilla import Casilla


class Escenario:
    def __init__(self, nombre, tamano):
        if tamano[0] <= 0 or tamano[1] <= 0:
            raise ValueError("El tamaño del escenario debe ser positivo")

        self.nombre = nombre
        self.tamano = tamano
        self.casillas = []
        self.obstaculos = []

        for x in range(tamano[0]):
            for y in range(tamano[1]):
                self.casillas.append(Casilla((x, y), self))

    def posicion_obstaculos(self):
        return [
            casilla.coordenadas
            for casilla in self.casillas
            if casilla.obstaculo is not None
        ]

    def obtener_casilla(self, x, y):
        if not (0 <= x < self.tamano[0] and 0 <= y < self.tamano[1]):
            raise ValueError("Las coordenadas están fuera del escenario")

        for casilla in self.casillas:
            if casilla.coordenadas == (x, y):
                return casilla
        raise ValueError("La casilla no pertenece al escenario")
