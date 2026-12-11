from abc import ABC, abstractmethod
from collections import deque
import random

from movimientos import Efecto


EFECTOS_SUBIDA_ESTADISTICAS = {
    Efecto.INVENCIBLE,
}

EFECTOS_BAJADA_ESTADISTICAS = {
    Efecto.ENANISMO,
}

EFECTOS_NEGATIVOS = {
    Efecto.COMBUSTION_ESPONTANEA,
    Efecto.TIMIDO,
    Efecto.ENANISMO,
    Efecto.NARCOLEPSIA,
    Efecto.EPILEPSICO,
    Efecto.DEPRIMIDO,
    Efecto.ANTISOCIAL,
    Efecto.SUICIDA,
    Efecto.CACHONDO,
}


class InterfazEfectoDeEstado(ABC):
    """Interfaz <<Interfaz>> Efecto de Estado del UML."""

    @abstractmethod
    def aplicar(self, personaje, escenario=None, gestor_combate=None):
        """Aplica el efecto sobre el personaje."""

    @abstractmethod
    def actualizar_turno(self, personaje, escenario=None, gestor_combate=None):
        """Actualiza el efecto al inicio/fin de turno y reduce su duración."""

    @abstractmethod
    def eliminar(self, personaje):
        """Elimina el efecto del personaje y revierte modificaciones temporales."""


class EfectoDeEstado(InterfazEfectoDeEstado):
    def __init__(
        self,
        dano,
        duracion,
        tipo,
        personaje,
        objetivo_cachondo=None,
        momento="inicio",
    ):
        self.dano = dano
        self.duracion = duracion
        self.tipo = tipo if isinstance(tipo, Efecto) else Efecto(tipo)
        self.objetivo_cachondo = objetivo_cachondo
        self.momento = momento  # "inicio" o "fin"
        self.modificador_defensa = 0
        self.aplicado_inicial = False

    @property
    def nombre(self):
        return self.tipo.value

    @property
    def sube_estadisticas(self):
        return self.tipo in EFECTOS_SUBIDA_ESTADISTICAS

    @property
    def baja_estadisticas(self):
        return self.tipo in EFECTOS_BAJADA_ESTADISTICAS

    @property
    def es_negativo(self):
        return self.tipo in EFECTOS_NEGATIVOS or self.baja_estadisticas

    def aplicar(self, personaje, escenario=None, gestor_combate=None):
        """Se invoca al aplicar el estado (sin causar daño inmediato de estado)."""
        if self not in personaje.estado:
            personaje.estado.append(self)

        if self.tipo == Efecto.INVENCIBLE and not self.aplicado_inicial:
            self.modificador_defensa = max(30, personaje.p_defensa * 2)
            personaje.buff_defensa += self.modificador_defensa
            self.aplicado_inicial = True

        elif self.tipo == Efecto.ENANISMO and not self.aplicado_inicial:
            personaje.factor_tamano = 0.65
            self.aplicado_inicial = True

        elif self.tipo == Efecto.IGNORADO_SOCIALMENTE and not self.aplicado_inicial:
            personaje.invisible = True
            self.aplicado_inicial = True

    def _buscar_casilla_alejada(self, personaje, escenario):
        if escenario is None or personaje.casilla is None:
            return None

        ox, oy = personaje.casilla.coordenadas
        visitadas = {(ox, oy)}
        cola = deque([(ox, oy, 0)])
        candidatas = []

        while cola:
            x, y, dist = cola.popleft()
            if dist > 0:
                casilla = escenario.obtener_casilla(x, y)
                if casilla.esta_activa() and casilla.transitable() and casilla.personaje is None:
                    adyacentes = escenario.casillas_vecinas(x, y, diagonal=True)
                    sin_vecinos = all(
                        c.personaje is None or c.personaje is personaje
                        for c in adyacentes
                    )
                    if sin_vecinos:
                        candidatas.append((dist, casilla))

            if dist < 4:
                for nx, ny in [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]:
                    if (nx, ny) not in visitadas and escenario.coordenada_valida(nx, ny):
                        c_vec = escenario.obtener_casilla(nx, ny)
                        if c_vec.esta_activa() and c_vec.transitable() and c_vec.personaje is None:
                            visitadas.add((nx, ny))
                            cola.append((nx, ny, dist + 1))

        if not candidatas:
            return None
        candidatas.sort(key=lambda item: item[0])
        return candidatas[0][1]

    def _acercar_a_peligro(self, personaje, escenario, pasos=2):
        if escenario is None or personaje.casilla is None:
            return []

        eventos = []
        objetivos_peligro = []

        for c in escenario.casillas:
            if not c.esta_activa():
                continue
            if c.obstaculo is not None and c.obstaculo.dano > 0:
                objetivos_peligro.append(c.coordenadas)
            elif c.aviso_caida:
                objetivos_peligro.append(c.coordenadas)
            elif (
                c.coordenadas[0] in (0, escenario.tamano[0] - 1)
                or c.coordenadas[1] in (0, escenario.tamano[1] - 1)
            ):
                objetivos_peligro.append(c.coordenadas)

        if not objetivos_peligro:
            return eventos

        for _ in range(pasos):
            if not personaje.esta_vivo() or personaje.casilla is None:
                break
            cx, cy = personaje.casilla.coordenadas
            mejor_casilla = None
            mejor_dist = min(
                abs(cx - px) + abs(cy - py) for px, py in objetivos_peligro
            )

            for vecina in escenario.casillas_vecinas(cx, cy, diagonal=False):
                if not vecina.esta_activa() or vecina.personaje is not None:
                    continue
                if not vecina.transitable():
                    continue
                vx, vy = vecina.coordenadas
                dist_nueva = min(
                    abs(vx - px) + abs(vy - py) for px, py in objetivos_peligro
                )
                if dist_nueva < mejor_dist:
                    mejor_dist = dist_nueva
                    mejor_casilla = vecina

            if mejor_casilla is None:
                break

            dano_pisada = escenario.mover_personaje_a_casilla(personaje, mejor_casilla)
            eventos.append(
                f"{personaje.nombre} (Suicida) avanza hacia el peligro {mejor_casilla.coordenadas}."
            )
            if dano_pisada > 0:
                eventos.append(
                    f"{personaje.nombre} recibe {dano_pisada} de daño por obstáculo/trampa."
                )

        return eventos

    def actualizar_turno(self, personaje, escenario=None, gestor_combate=None):
        resultado = {
            "bloquea_turno": False,
            "bloquea_ataque": False,
            "mensajes": [],
        }

        if not personaje.esta_vivo():
            self.eliminar(personaje)
            return resultado

        # Combustión espontánea: aplica daño de quemadura al FINAL del turno (5 turnos)
        if self.tipo == Efecto.COMBUSTION_ESPONTANEA:
            if self.momento == "fin":
                dano_real = personaje.recibir_dano_directo(max(1, self.dano or 8))
                resultado["mensajes"].append(
                    f"{personaje.nombre} sufre {dano_real} de daño por Combustión Espontánea."
                )
                self.duracion -= 1
            if self.duracion <= 0:
                self.eliminar(personaje)
            return resultado

        if self.momento != "inicio":
            return resultado

        if self.tipo == Efecto.NARCOLEPSIA:
            if random.random() < 0.40:
                resultado["mensajes"].append(
                    f"¡{personaje.nombre} se ha despertado de la Narcolepsia!"
                )
                self.eliminar(personaje)
                return resultado
            else:
                resultado["bloquea_turno"] = True
                resultado["mensajes"].append(
                    f"{personaje.nombre} sigue dormido (Narcolepsia) y pierde el turno."
                )
                self.duracion -= 1

        elif self.tipo == Efecto.INVENCIBLE:
            resultado["mensajes"].append(
                f"{personaje.nombre} es Invencible (+{self.modificador_defensa} DEF, {self.duracion} turnos)."
            )
            self.duracion -= 1

        elif self.tipo == Efecto.TIMIDO:
            if random.random() < (1 / 3):
                resultado["bloquea_ataque"] = True
                resultado["mensajes"].append(
                    f"{personaje.nombre} se siente Tímido y no ataca este turno."
                )
            self.duracion -= 1

        elif self.tipo == Efecto.ENANISMO:
            resultado["mensajes"].append(
                f"{personaje.nombre} sufre Enanismo (movimiento reducido a la mitad)."
            )
            self.duracion -= 1

        elif self.tipo == Efecto.IGNORADO_SOCIALMENTE:
            resultado["mensajes"].append(
                f"{personaje.nombre} es Ignorado Socialmente (invisible a ataques individuales, curas y estados)."
            )
            self.duracion -= 1

        elif self.tipo == Efecto.EPILEPSICO:
            dano_real = personaje.recibir_dano_directo(max(1, self.dano or 10))
            resultado["bloquea_turno"] = True
            resultado["mensajes"].append(
                f"{personaje.nombre} sufre un ataque Epiléptico (-{dano_real} PS) y pierde el turno."
            )
            self.duracion -= 1

        elif self.tipo == Efecto.DEPRIMIDO:
            resultado["bloquea_turno"] = True
            resultado["mensajes"].append(
                f"{personaje.nombre} está Deprimido y pierde el turno ({self.duracion} restantes)."
            )
            self.duracion -= 1

        elif self.tipo == Efecto.ANTISOCIAL:
            if escenario is not None and personaje.casilla is not None:
                x, y = personaje.casilla.coordenadas
                adyacentes = escenario.casillas_vecinas(x, y, diagonal=True)
                tiene_vecino = any(
                    c.personaje is not None and c.personaje is not personaje
                    for c in adyacentes
                )
                if tiene_vecino:
                    destino = self._buscar_casilla_alejada(personaje, escenario)
                    if destino is not None:
                        dano_pisada = escenario.mover_personaje_a_casilla(personaje, destino)
                        resultado["mensajes"].append(
                            f"{personaje.nombre} (Antisocial) huye a {destino.coordenadas} para estar solo."
                        )
                        if dano_pisada > 0:
                            resultado["mensajes"].append(
                                f"{personaje.nombre} pisa un peligro y recibe {dano_pisada} de daño."
                            )
                    else:
                        dano_real = personaje.recibir_dano_directo(max(1, self.dano or 10))
                        resultado["mensajes"].append(
                            f"{personaje.nombre} (Antisocial) no puede alejarse y recibe {dano_real} de daño."
                        )
            self.duracion -= 1

        elif self.tipo == Efecto.SUICIDA:
            msgs = self._acercar_a_peligro(personaje, escenario, pasos=2)
            resultado["mensajes"].extend(msgs)
            self.duracion -= 1

        elif self.tipo == Efecto.GAY:
            self.duracion -= 1

        elif self.tipo == Efecto.CACHONDO:
            nombre_obj = (
                self.objetivo_cachondo.nombre
                if self.objetivo_cachondo is not None
                else "un rival"
            )
            resultado["mensajes"].append(
                f"{personaje.nombre} está Cachondo por {nombre_obj} (50% de no hacerle daño)."
            )
            self.duracion -= 1

        if self.duracion <= 0:
            self.eliminar(personaje)

        return resultado

    def eliminar(self, personaje):
        if self.tipo == Efecto.INVENCIBLE and self.aplicado_inicial:
            personaje.buff_defensa = max(
                0, personaje.buff_defensa - self.modificador_defensa
            )
            self.aplicado_inicial = False
        elif self.tipo == Efecto.ENANISMO:
            personaje.factor_tamano = 1.0
        elif self.tipo == Efecto.IGNORADO_SOCIALMENTE:
            personaje.invisible = False

        if self in personaje.estado:
            personaje.estado.remove(self)


def crear_efecto_desde_tipo(
    tipo_efecto, personaje_objetivo, dano_base=0, objetivo_cachondo=None
):
    if tipo_efecto is None or tipo_efecto == Efecto.NINGUNO:
        return None

    config = {
        Efecto.COMBUSTION_ESPONTANEA: (max(6, dano_base // 3), 5, "fin"),
        Efecto.NARCOLEPSIA: (0, 4, "inicio"),
        Efecto.INVENCIBLE: (0, 2, "inicio"),
        Efecto.TIMIDO: (0, 2, "inicio"),
        Efecto.ENANISMO: (0, 2, "inicio"),
        Efecto.IGNORADO_SOCIALMENTE: (0, 2, "inicio"),
        Efecto.EPILEPSICO: (max(8, dano_base // 3), 1, "inicio"),
        Efecto.DEPRIMIDO: (0, 2, "inicio"),
        Efecto.ANTISOCIAL: (8, 2, "inicio"),
        Efecto.SUICIDA: (0, 3, "inicio"),
        Efecto.GAY: (0, 2, "inicio"),
        Efecto.CACHONDO: (0, 2, "inicio"),
    }

    if tipo_efecto not in config:
        return None

    dano, duracion, momento = config[tipo_efecto]
    return EfectoDeEstado(
        dano=dano,
        duracion=duracion,
        tipo=tipo_efecto,
        personaje=personaje_objetivo,
        objetivo_cachondo=objetivo_cachondo,
        momento=momento,
    )