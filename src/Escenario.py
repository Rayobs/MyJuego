from Casilla import Casilla


class Escenario:
    def __init__(self, nombre, tamano):
        if tamano[0] <= 0 or tamano[1] <= 0:
            raise ValueError("El tamaño del escenario debe ser positivo")

        self.nombre = nombre
        self.tamano = tamano
        self.casillas = []
        self.obstaculos = []
        self._mapa_casillas = {}

        for x in range(tamano[0]):
            for y in range(tamano[1]):
                c = Casilla((x, y), self)
                self.casillas.append(c)
                self._mapa_casillas[(x, y)] = c

    def coordenada_valida(self, x, y):
        return 0 <= x < self.tamano[0] and 0 <= y < self.tamano[1]

    def posicion_obstaculos(self):
        return [
            casilla.coordenadas
            for casilla in self.casillas
            if casilla.obstaculo is not None
        ]

    def obtener_casilla(self, x, y):
        if not self.coordenada_valida(x, y):
            raise ValueError("Las coordenadas están fuera del escenario")
        return self._mapa_casillas[(x, y)]

    def casillas_vecinas(self, x, y, diagonal=False):
        dirs = [(1, 0), (-1, 0), (0, 1), (0, -1)]
        if diagonal:
            dirs += [(1, 1), (1, -1), (-1, 1), (-1, -1)]
        vecinas = []
        for dx, dy in dirs:
            nx, ny = x + dx, y + dy
            if self.coordenada_valida(nx, ny):
                vecinas.append(self._mapa_casillas[(nx, ny)])
        return vecinas

    def limites_activos(self):
        activas = [c.coordenadas for c in self.casillas if c.esta_activa()]
        if not activas:
            return 0, -1, 0, -1
        xs = [p[0] for p in activas]
        ys = [p[1] for p in activas]
        return min(xs), max(xs), min(ys), max(ys)

    def dimensiones_activas(self):
        min_x, max_x, min_y, max_y = self.limites_activos()
        if max_x < min_x or max_y < min_y:
            return (0, 0)
        return (max_x - min_x + 1, max_y - min_y + 1)

    def casillas_mitad_vertical(self, lado="izquierda"):
        """
        Divide el escenario de manera vertical:
        - 'izquierda': columnas de la mitad izquierda
        - 'derecha': columnas de la mitad derecha
        """
        ancho, _ = self.tamano
        mitad = ancho // 2
        if lado == "izquierda":
            cols = range(0, mitad)
        else:
            cols = range(ancho - mitad, ancho)

        return [
            c
            for c in self.casillas
            if c.coordenadas[0] in cols and c.esta_activa()
        ]

    def mover_personaje_a_casilla(self, personaje, destino):
        if personaje.casilla is not None:
            personaje.casilla.liberar()
        dano = destino.ocupar(personaje)
        if not personaje.esta_vivo():
            destino.liberar()
        return dano