class Casilla:
    def __init__(self, coordenadas, escenario):
        self.coordenadas = coordenadas
        self.escenario = escenario
        self.personaje = None
        self.obstaculo = None

    def transitable(self):
        return self.obstaculo is None

    def esta_ocupado(self):
        return self.personaje is not None or self.obstaculo is not None

    def ocupar(self, personaje):
        self.personaje = personaje
        if personaje is not None and self.obstaculo is not None:
            return self.obstaculo.aplicar_dano(personaje)
        return 0
