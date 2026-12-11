from collections import deque
from movimientos import Efecto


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
        self.p_vida_max = p_vida
        self.p_vida = p_vida
        self.p_defensa = p_defensa
        self.p_ataque = p_ataque
        self.p_rango = p_rango
        self.p_velocidad = p_velocidad
        self.p_energia_max = p_energia
        self.p_energia = p_energia
        self.categoria = categoria
        self.movimientos = movimientos if movimientos is not None else []
        self.estado = estado if estado is not None else []

        self.equipo = None
        self.casilla = None
        self.buff_defensa = 0
        self.buff_ataque = 0
        self.buff_velocidad = 0
        self.factor_tamano = 1.0
        self.invisible = False

    def esta_vivo(self):
        return self.p_vida > 0

    def tiene_efecto(self, tipo_efecto):
        return any(e.tipo == tipo_efecto for e in self.estado)

    def obtener_efecto(self, tipo_efecto):
        for e in self.estado:
            if e.tipo == tipo_efecto:
                return e
        return None

    def velocidad_actual(self):
        vel = max(0, self.p_velocidad + self.buff_velocidad)
        if self.tiene_efecto(Efecto.ENANISMO):
            vel = max(1, vel // 2)
        return vel

    def ataque_actual(self):
        return max(0, self.p_ataque + self.buff_ataque)

    def defensa_actual(self):
        return max(0, self.p_defensa + self.buff_defensa)

    def regenerar_energia(self, cantidad=25):
        self.p_energia = min(self.p_energia_max, self.p_energia + cantidad)

    def recibir_dano_directo(self, cantidad):
        if cantidad <= 0:
            return 0
        dano_real = min(int(cantidad), self.p_vida)
        self.p_vida -= dano_real
        if self.p_vida <= 0 and self.casilla is not None:
            self.casilla.liberar()
        return dano_real

    def curar(self, cantidad):
        if cantidad <= 0 or not self.esta_vivo():
            return 0
        vida_antes = self.p_vida
        self.p_vida = min(self.p_vida_max, self.p_vida + int(cantidad))
        return self.p_vida - vida_antes

    def casillas_alcanzables(self, escenario):
        if self.casilla is None or not self.esta_vivo():
            return {}

        max_pasos = self.velocidad_actual()
        origen = self.casilla
        alcanzables = {origen: 0}
        cola = deque([(origen, 0)])

        while cola:
            actual, pasos = cola.popleft()
            if pasos >= max_pasos:
                continue
            cx, cy = actual.coordenadas
            for vecina in escenario.casillas_vecinas(cx, cy, diagonal=False):
                if not vecina.esta_activa() or not vecina.transitable():
                    continue
                if vecina.personaje is not None and vecina.personaje is not self:
                    continue
                if vecina not in alcanzables:
                    alcanzables[vecina] = pasos + 1
                    cola.append((vecina, pasos + 1))

        return alcanzables

    def distancia_a_casilla(self, casilla_objetivo, permite_diagonal=False):
        if self.casilla is None or casilla_objetivo is None:
            return 9999
        x1, y1 = self.casilla.coordenadas
        x2, y2 = casilla_objetivo.coordenadas
        if permite_diagonal:
            return max(abs(x1 - x2), abs(y1 - y2))
        return abs(x1 - x2) + abs(y1 - y2)

    def casillas_en_rango_ataque(self, escenario, movimiento=None):
        if self.casilla is None or not self.esta_vivo():
            return []
        rango = (
            movimiento.rango_override
            if (movimiento is not None and movimiento.rango_override is not None)
            else self.p_rango
        )
        permite_diag = movimiento.permite_diagonal if movimiento is not None else False
        resultado = []
        for c in escenario.casillas:
            if not c.esta_activa():
                continue
            dist = self.distancia_a_casilla(c, permite_diagonal=permite_diag)
            if dist <= rango:
                if dist == 0 and (movimiento is None or not movimiento.afecta_aliados):
                    continue
                resultado.append(c)
        return resultado

    def atacar(self, movimiento, casilla_objetivo, escenario):
        from SistemaAtaque import SistemaAtaque

        return SistemaAtaque.ejecutar_ataque(self, movimiento, casilla_objetivo, escenario)

    def moverse(self, casilla_destino, escenario):
        if casilla_destino == self.casilla:
            return 0
        alcanzables = self.casillas_alcanzables(escenario)
        if casilla_destino not in alcanzables:
            raise ValueError("La casilla destino está fuera del alcance de movimiento")
        return escenario.mover_personaje_a_casilla(self, casilla_destino)