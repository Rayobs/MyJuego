class FinPartida:
    """
    Implementa Fin de partida del UML:
      - Turnos
      + Equipo vivo ()
      + Pant. Victoria/Perdida ()
      + Acortamiento de Escenario ()
    """

    def __init__(self, escenario, equipo_jugador, equipo_ia):
        self.escenario = escenario
        self.equipo_jugador = equipo_jugador
        self.equipo_ia = equipo_ia
        self.vueltas_completadas = 0
        self.partida_terminada = False
        self.ganador = None  # "victoria", "derrota" o "empate"
        self.aviso_activo = False
        self.casillas_marcadas_caida = []

    def equipo_vivo(self, equipo):
        return any(p.esta_vivo() for p in equipo.personajes)

    def comprobar_fin(self):
        vivos_j1 = self.equipo_vivo(self.equipo_jugador)
        vivos_ia = self.equipo_vivo(self.equipo_ia)

        if not vivos_j1 and not vivos_ia:
            self.partida_terminada = True
            self.ganador = "empate"
        elif not vivos_ia:
            self.partida_terminada = True
            self.ganador = "victoria"
        elif not vivos_j1:
            self.partida_terminada = True
            self.ganador = "derrota"

        return self.partida_terminada

    def _obtener_anillo_exterior(self):
        min_x, max_x, min_y, max_y = self.escenario.limites_activos()
        ancho_act = max_x - min_x + 1
        alto_act = max_y - min_y + 1

        # Se detiene exactamente cuando el escenario queda en 5x5
        if ancho_act <= 5 and alto_act <= 5:
            return []

        anillo = []
        for c in self.escenario.casillas:
            if not c.esta_activa():
                continue
            x, y = c.coordenadas
            en_borde_x = (ancho_act >= 7 and (x == min_x or x == max_x)) or (
                ancho_act == 6 and x == max_x
            )
            en_borde_y = (alto_act >= 7 and (y == min_y or y == max_y)) or (
                alto_act == 6 and y == max_y
            )
            if en_borde_x or en_borde_y:
                anillo.append(c)
        return anillo

    def acortamiento_de_escenario(self, vuelta_actual):
        self.vueltas_completadas = vuelta_actual
        mensajes = []

        # 1. Derrumbar las casillas marcadas en la vuelta anterior
        if self.casillas_marcadas_caida:
            muertos_caida = []
            for casilla in self.casillas_marcadas_caida:
                if casilla.esta_activa():
                    p_caido = casilla.derrumbar()
                    if p_caido is not None:
                        muertos_caida.append(p_caido.nombre)
            self.casillas_marcadas_caida = []
            self.aviso_activo = False
            mensajes.append(
                f"¡El anillo exterior se ha derrumbado! "
                f"(Tablero: {self.escenario.dimensiones_activas()[0]}x{self.escenario.dimensiones_activas()[1]})"
            )
            if muertos_caida:
                mensajes.append(
                    f"Personajes caídos al vacío: {', '.join(muertos_caida)}."
                )

        # 2. Desde la vuelta 8, marcar con 1 vuelta de antelación el siguiente anillo hasta llegar a 5x5
        if vuelta_actual >= 8:
            siguiente_anillo = self._obtener_anillo_exterior()
            if siguiente_anillo:
                for c in siguiente_anillo:
                    c.marcar_aviso_caida()
                self.casillas_marcadas_caida = siguiente_anillo
                self.aviso_activo = True
                mensajes.append(
                    "¡AVISO! Las casillas exteriores marcadas en rojo caerán en la siguiente vuelta."
                )

        return mensajes

    def pantalla_victoria_perdida(self):
        if self.ganador == "victoria":
            return "¡VICTORIA!", "Has derrotado a todo el equipo rival."
        if self.ganador == "derrota":
            return "DERROTA", "Todos tus personajes han caído."
        return "EMPATE", "Ambos equipos han quedado fuera de combate."