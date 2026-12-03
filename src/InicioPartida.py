import random

from CatalogoEscenarios import crear_escenario
from CatalogoPersonajes import PERSONAJES, crear_personaje
from Equipo import Equipo


class InicioPartida:
    """
    Implementa Inicio de partida del UML:
      + Posiciones de Inicio ()
      + Selección de personaje ()
      + Selección de Escenario ()
      + Selección Líder ()
    """

    def __init__(self):
        self.indice_escenario = 0
        self.nombres_jugador = ["Dragón", "Sacerdote", "Arquero"]
        self.nombres_ia = []
        self.equipo_jugador = None
        self.equipo_ia = None
        self.escenario = None
        self.fase_colocacion = False
        self.indice_personaje_colocando = 0
        self.casillas_validas_jugador = []
        self.casillas_ocupadas_jugador = []
        self.casillas_ocupadas_ia = []
        self.moneda_ganador = None

    def seleccion_escenario(self, indice):
        self.indice_escenario = indice
        self.escenario = crear_escenario(indice)
        return self.escenario

    def seleccion_personaje(self, lista_nombres_jugador):
        self.nombres_jugador = list(lista_nombres_jugador)
        personajes_j1 = [crear_personaje(n) for n in self.nombres_jugador]
        self.equipo_jugador = Equipo("Jugador", personajes_j1)
        for p in self.equipo_jugador.personajes:
            p.equipo = self.equipo_jugador

        pool = list(PERSONAJES.keys())
        preferidos = [n for n in ["Dragón", "Sacerdote", "Arquero"] if n not in self.nombres_jugador]
        resto = [n for n in pool if n not in preferidos]
        random.shuffle(resto)
        self.nombres_ia = (preferidos + resto)[: len(self.nombres_jugador)]

        personajes_ia = [crear_personaje(n) for n in self.nombres_ia]
        self.equipo_ia = Equipo("Máquina (IA)", personajes_ia)
        for p in self.equipo_ia.personajes:
            p.equipo = self.equipo_ia

        return self.equipo_jugador, self.equipo_ia

    def seleccion_lider(self, equipo, personaje):
        equipo.seleccionar_lider(personaje)

    def preparar_colocacion(self, indice_escenario, nombres_jugador):
        self.seleccion_escenario(indice_escenario)
        self.seleccion_personaje(nombres_jugador)

        self.casillas_validas_jugador = [
            c
            for c in self.escenario.casillas_mitad_vertical("izquierda")
            if c.transitable() and not c.esta_ocupado()
        ]
        if len(self.casillas_validas_jugador) < len(self.equipo_jugador.personajes):
            raise ValueError("No hay suficientes casillas libres en la mitad izquierda")

        self.fase_colocacion = True
        self.indice_personaje_colocando = 0
        self.casillas_ocupadas_jugador = []
        self.casillas_ocupadas_ia = []

    def personaje_actual_a_colocar(self):
        if not self.fase_colocacion:
            return None
        if self.indice_personaje_colocando >= len(self.equipo_jugador.personajes):
            return None
        return self.equipo_jugador.personajes[self.indice_personaje_colocando]

    def colocar_personaje_jugador(self, casilla):
        if not self.fase_colocacion:
            return False, "No estás en fase de colocación."
        if casilla not in self.casillas_validas_jugador or casilla.esta_ocupado():
            return False, "Selecciona una casilla libre de tu mitad izquierda."

        personaje = self.personaje_actual_a_colocar()
        if personaje is None:
            return False, "Ya has colocado todos tus personajes."

        casilla.ocupar(personaje)
        self.casillas_ocupadas_jugador.append(casilla)
        self.indice_personaje_colocando += 1

        if self.indice_personaje_colocando >= len(self.equipo_jugador.personajes):
            self.fase_colocacion = False
            self.posiciones_de_inicio_ia()
            return True, "Todos los personajes colocados. Se muestran las posiciones rivales."

        siguiente = self.personaje_actual_a_colocar()
        return True, f"Colocado {personaje.nombre}. Ahora coloca a {siguiente.nombre}."

    def posiciones_de_inicio_ia(self):
        """Comprueba las casillas del jugador y coloca al equipo rival en la mitad derecha."""
        self.casillas_ocupadas_jugador = [
            p.casilla for p in self.equipo_jugador.personajes if p.casilla is not None
        ]

        validas_ia = [
            c
            for c in self.escenario.casillas_mitad_vertical("derecha")
            if c.transitable() and not c.esta_ocupado()
        ]
        if len(validas_ia) < len(self.equipo_ia.personajes):
            raise ValueError("No hay suficientes casillas libres en la mitad derecha")

        _, alto = self.escenario.tamano
        centro_y = alto // 2
        validas_ia.sort(
            key=lambda c: (
                abs(c.coordenadas[1] - centro_y),
                -c.coordenadas[0],
            )
        )

        self.casillas_ocupadas_ia = []
        for personaje, casilla in zip(self.equipo_ia.personajes, validas_ia):
            casilla.ocupar(personaje)
            self.casillas_ocupadas_ia.append(casilla)

        return self.casillas_ocupadas_ia

    def calcular_orden_turnos(self):
        """
        Ordena de mayor a menor velocidad.
        En empates entre equipos:
          - Lanza una moneda al aire para la prioridad inicial.
          - Si vuelven a coincidir velocidades, intercambia la prioridad.
        """
        todos = list(self.equipo_jugador.personajes) + list(self.equipo_ia.personajes)
        prioridad_actual = random.choice([self.equipo_jugador, self.equipo_ia])
        self.moneda_ganador = prioridad_actual.nombre

        por_velocidad = {}
        for p in todos:
            por_velocidad.setdefault(p.p_velocidad, []).append(p)

        lista_turnos = []
        for vel in sorted(por_velocidad.keys(), reverse=True):
            grupo = por_velocidad[vel]
            if len(grupo) == 1:
                lista_turnos.append(grupo[0])
                continue

            j1_grupo = [p for p in grupo if p.equipo is self.equipo_jugador]
            ia_grupo = [p for p in grupo if p.equipo is self.equipo_ia]

            if j1_grupo and ia_grupo:
                if prioridad_actual is self.equipo_jugador:
                    primero, segundo = j1_grupo, ia_grupo
                    prioridad_actual = self.equipo_ia
                else:
                    primero, segundo = ia_grupo, j1_grupo
                    prioridad_actual = self.equipo_jugador

                max_len = max(len(primero), len(segundo))
                for i in range(max_len):
                    if i < len(primero):
                        lista_turnos.append(primero[i])
                    if i < len(segundo):
                        lista_turnos.append(segundo[i])
            else:
                lista_turnos.extend(grupo)

        return lista_turnos