class Casilla:
    def __init__(self, coordenadas, escenario):
        self.coordenadas = coordenadas
        self.escenario = escenario
        self.personaje = None
        self.obstaculo = None

        # Gestión de caída del escenario tras 8 vueltas
        self.caida = False
        self.aviso_caida = False

    def esta_activa(self):
        return not self.caida

    def transitable(self):
        if self.caida:
            return False
        if self.obstaculo is None:
            return True
        # Las trampas son transitables: al pisarlas hacen daño y se destruyen
        return getattr(self.obstaculo, "es_trampa", False)

    def esta_ocupado(self):
        if self.caida:
            return True
        if self.personaje is not None:
            return True
        if self.obstaculo is not None and not getattr(self.obstaculo, "es_trampa", False):
            return True
        return False

    def ocupar(self, personaje):
        self.personaje = personaje
        if personaje is not None:
            personaje.casilla = self
            if self.caida:
                personaje.p_vida = 0
                self.personaje = None
                personaje.casilla = None
                return 9999
            if self.obstaculo is not None:
                dano = self.obstaculo.aplicar_dano(personaje)
                if getattr(self.obstaculo, "es_trampa", False):
                    self.obstaculo.destruir()
                return dano
        return 0

    def liberar(self):
        if self.personaje is not None and self.personaje.casilla is self:
            self.personaje.casilla = None
        self.personaje = None

    def marcar_aviso_caida(self):
        if not self.caida:
            self.aviso_caida = True

    def derrumbar(self):
        """Hace caer la casilla. Si hay un personaje encima, muere."""
        self.caida = True
        self.aviso_caida = False

        if self.obstaculo is not None:
            self.obstaculo.destruir()

        personaje_caido = self.personaje
        if personaje_caido is not None:
            personaje_caido.p_vida = 0
            personaje_caido.casilla = None
            self.personaje = None
        return personaje_caido