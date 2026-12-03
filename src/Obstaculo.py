class Obstaculo:
    def __init__(
        self,
        tipo,
        casillas,
        dano,
        reglas_bloqueo,
        destructible,
        escenario,
        vida=50,
        es_trampa=False,
    ):
        if not casillas:
            raise ValueError("Un obstáculo debe ocupar al menos una casilla")
        if destructible and vida <= 0:
            raise ValueError("Un obstáculo destructible debe tener vida positiva")

        self.tipo = tipo
        self.casillas = list(casillas)
        self.dano = dano
        self.reglas_bloqueo = reglas_bloqueo
        self.destructible = destructible
        self.es_trampa = es_trampa
        self.vida = vida if destructible else None
        self.escenario = escenario

        for casilla in self.casillas:
            casilla.obstaculo = self
        escenario.obstaculos.append(self)

    def aplicar_dano(self, personaje):
        if personaje is None:
            return 0

        dano_aplicado = min(self.dano, personaje.p_vida)
        personaje.p_vida -= dano_aplicado
        return dano_aplicado

    def recibir_dano(self, cantidad):
        if not self.destructible:
            return False

        self.vida = max(0, self.vida - cantidad)
        if self.vida == 0:
            self.destruir()
            return True
        return False

    def destruir(self):
        for casilla in self.casillas:
            if casilla.obstaculo is self:
                casilla.obstaculo = None
        if self in self.escenario.obstaculos:
            self.escenario.obstaculos.remove(self)