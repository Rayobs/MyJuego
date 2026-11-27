class Personaje:
    def __init__(
        self,
        nombre="Personaje",
        p_vida=100,
        p_defensa=10,
        p_ataque=10,
        p_rango=1,
        p_velocidad=1,
        p_energia=100,
        categoria="",
        movimientos=None,
        estado=None,
    ):
        self.nombre = nombre
        self.p_vida = p_vida
        self.p_defensa = p_defensa
        self.p_ataque = p_ataque
        self.p_rango = p_rango
        self.p_velocidad = p_velocidad
        self.p_energia = p_energia
        self.categoria = categoria
        self.movimientos = movimientos if movimientos is not None else []
        self.estado = estado if estado is not None else []

    def atacar(self):
        pass

    def moverse(self):
        pass

    def defensa(self):
        pass

    def especial(self):
        pass
