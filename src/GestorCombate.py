from movimientos import TipoMovimiento


class GestorCombate:
    """
    Implementa Gestor de Combate del UML:
      + Puede actuar ()
      + Personaje activo ()
      + Terminar turno ()
      + Siguiente Turno ()
      + Comprobar Personajes Vivos ()
    """

    def __init__(self, escenario, equipo_jugador, equipo_ia, orden_turnos, fin_partida):
        self.escenario = escenario
        self.equipo_jugador = equipo_jugador
        self.equipo_ia = equipo_ia
        self.orden_turnos = list(orden_turnos)
        self.fin_partida = fin_partida

        self.indice_turno = 0
        self.vuelta_actual = 1

        self.fase_turno = "mover"
        self.casilla_origen_turno = None
        self.movimiento_seleccionado = None
        self.ataque_bloqueado_turno = False
        self.log_combate = []

        # Callbacks opcionales para animaciones visuales en la interfaz
        self.on_movimiento = None
        self.on_ataque = None

    def registrar_mensaje(self, msg):
        if msg:
            self.log_combate.append(msg)
            if len(self.log_combate) > 8:
                self.log_combate.pop(0)

    def personaje_activo(self):
        if not self.orden_turnos:
            return None
        if self.indice_turno >= len(self.orden_turnos):
            self.indice_turno = 0
        return self.orden_turnos[self.indice_turno]

    def es_turno_jugador(self):
        activo = self.personaje_activo()
        return activo is not None and activo.equipo is self.equipo_jugador

    def puede_actuar(self, personaje=None):
        p = personaje or self.personaje_activo()
        if p is None or not p.esta_vivo():
            return False, True

        bloquea_turno = False
        bloquea_ataque = False

        for efecto in list(p.estado):
            if efecto.momento == "inicio":
                res = efecto.actualizar_turno(p, self.escenario, self)
                for m in res["mensajes"]:
                    self.registrar_mensaje(m)
                if res["bloquea_turno"]:
                    bloquea_turno = True
                if res["bloquea_ataque"]:
                    bloquea_ataque = True

        return (not bloquea_turno), bloquea_ataque

    def iniciar_turno_actual(self):
        self.comprobar_personajes_vivos()
        if self.fin_partida.comprobar_fin():
            return

        activo = self.personaje_activo()
        if activo is None:
            return

        activo.regenerar_energia(25)
        self.casilla_origen_turno = activo.casilla
        self.movimiento_seleccionado = activo.movimientos[0] if activo.movimientos else None
        self.fase_turno = "mover"

        puede, ataque_bloq = self.puede_actuar(activo)
        self.ataque_bloqueado_turno = ataque_bloq

        self.comprobar_personajes_vivos()
        if self.fin_partida.comprobar_fin():
            return

        if not activo.esta_vivo() or not puede:
            self.terminar_turno()
            return

        self.registrar_mensaje(
            f"Turno de {activo.nombre} ({activo.equipo.nombre}) - Vel {activo.velocidad_actual()}."
        )

    def mover_personaje_activo(self, casilla_destino):
        activo = self.personaje_activo()
        if activo is None or self.fase_turno != "mover":
            return False, "No es momento de moverse."

        alcanzables = activo.casillas_alcanzables(self.escenario)
        if casilla_destino not in alcanzables:
            return False, "Casilla fuera de tu rango de movimiento."

        origen = activo.casilla
        dano_pisada = activo.moverse(casilla_destino, self.escenario)

        if callable(self.on_movimiento) and origen is not None:
            self.on_movimiento(activo, origen, casilla_destino)

        if dano_pisada > 0:
            self.registrar_mensaje(
                f"{activo.nombre} pisa un obstáculo/trampa y recibe {dano_pisada} de daño."
            )

        self.comprobar_personajes_vivos()
        if self.fin_partida.comprobar_fin():
            return True, "Fin de la partida."

        if not activo.esta_vivo():
            self.terminar_turno()
            return True, f"{activo.nombre} ha caído."

        if self.ataque_bloqueado_turno:
            self.registrar_mensaje(f"{activo.nombre} no puede atacar este turno.")
            self.terminar_turno()
            return True, "Ataque bloqueado este turno."

        self.fase_turno = "elegir_ataque"
        return True, "Selecciona un ataque y un objetivo (o cancela para volver a moverte)."

    def cancelar_movimiento(self):
        activo = self.personaje_activo()
        if activo is None or self.fase_turno != "elegir_ataque":
            return False, "No puedes cancelar el movimiento ahora."

        if (
            self.casilla_origen_turno is not None
            and activo.casilla is not self.casilla_origen_turno
        ):
            if (
                self.casilla_origen_turno.esta_activa()
                and self.casilla_origen_turno.personaje is None
            ):
                origen_previo = activo.casilla
                self.escenario.mover_personaje_a_casilla(
                    activo, self.casilla_origen_turno
                )
                if callable(self.on_movimiento) and origen_previo is not None:
                    self.on_movimiento(activo, origen_previo, self.casilla_origen_turno)

        self.fase_turno = "mover"
        return True, "Movimiento cancelado. Elige otra casilla."

    def ejecutar_ataque_activo(self, movimiento, casilla_objetivo):
        activo = self.personaje_activo()
        if activo is None or self.fase_turno != "elegir_ataque":
            return False, "Primero debes confirmar tu posición de movimiento."

        casilla_atacante = activo.casilla
        resultado = activo.atacar(movimiento, casilla_objetivo, self.escenario)
        for msg in resultado["mensajes"]:
            self.registrar_mensaje(msg)

        if not resultado["exito"]:
            return False, resultado["mensajes"][0]

        if callable(self.on_ataque):
            self.on_ataque(activo, movimiento, casilla_atacante, casilla_objetivo, resultado)

        self.terminar_turno()
        return True, "Ataque ejecutado."

    def pasar_ataque(self):
        activo = self.personaje_activo()
        if activo is not None:
            self.registrar_mensaje(f"{activo.nombre} decide no atacar.")
        self.terminar_turno()

    def terminar_turno(self):
        activo = self.personaje_activo()
        if activo is not None and activo.esta_vivo():
            for efecto in list(activo.estado):
                if efecto.momento == "fin":
                    res = efecto.actualizar_turno(activo, self.escenario, self)
                    for m in res["mensajes"]:
                        self.registrar_mensaje(m)

        self.comprobar_personajes_vivos()
        if self.fin_partida.comprobar_fin():
            return

        self.siguiente_turno()

    def siguiente_turno(self):
        if not self.orden_turnos:
            return

        self.indice_turno += 1
        if self.indice_turno >= len(self.orden_turnos):
            self.indice_turno = 0
            self.vuelta_actual += 1
            msgs_caida = self.fin_partida.acortamiento_de_escenario(self.vuelta_actual)
            for m in msgs_caida:
                self.registrar_mensaje(m)

            self.comprobar_personajes_vivos()
            if self.fin_partida.comprobar_fin():
                return

        self.iniciar_turno_actual()

    def comprobar_personajes_vivos(self):
        personaje_actual_antes = (
            self.orden_turnos[self.indice_turno]
            if self.orden_turnos and self.indice_turno < len(self.orden_turnos)
            else None
        )

        for equipo in (self.equipo_jugador, self.equipo_ia):
            for p in equipo.personajes:
                if not p.esta_vivo() and p.casilla is not None:
                    p.casilla.liberar()

        nueva_lista = [p for p in self.orden_turnos if p.esta_vivo()]
        self.orden_turnos = nueva_lista

        if not self.orden_turnos:
            self.indice_turno = 0
            return

        if personaje_actual_antes in self.orden_turnos:
            self.indice_turno = self.orden_turnos.index(personaje_actual_antes)
        else:
            if self.indice_turno >= len(self.orden_turnos):
                self.indice_turno = 0

    def ejecutar_turno_ia(self):
        ia = self.personaje_activo()
        if ia is None or ia.equipo is not self.equipo_ia or self.fin_partida.partida_terminada:
            return

        enemigos_vivos = [
            p for p in self.equipo_jugador.personajes if p.esta_vivo() and p.casilla is not None
        ]
        aliados_vivos = [
            p for p in self.equipo_ia.personajes if p.esta_vivo() and p.casilla is not None
        ]

        if not enemigos_vivos:
            self.fin_partida.comprobar_fin()
            return

        if self.fase_turno == "mover":
            alcanzables = list(ia.casillas_alcanzables(self.escenario).keys())
            objetivo_enemigo = min(
                enemigos_vivos,
                key=lambda e: ia.distancia_a_casilla(e.casilla, permite_diagonal=False),
            )

            def puntuar_casilla(c):
                ox, oy = objetivo_enemigo.casilla.coordenadas
                cx, cy = c.coordenadas
                dist = abs(cx - ox) + abs(cy - oy)
                penalizacion = 50 if c.aviso_caida else 0
                penalizacion += 20 if (c.obstaculo is not None and c.obstaculo.dano > 0) else 0
                return dist + penalizacion

            mejor_destino = min(alcanzables, key=puntuar_casilla)
            self.mover_personaje_activo(mejor_destino)

        if self.fase_turno == "elegir_ataque" and self.personaje_activo() is ia:
            movimientos_disponibles = [
                m for m in ia.movimientos if ia.p_energia >= m.coste_energia
            ]
            heridos = [a for a in aliados_vivos if a.p_vida < a.p_vida_max * 0.55]
            for mov in movimientos_disponibles:
                if mov.es_curacion and heridos:
                    en_rango = ia.casillas_en_rango_ataque(self.escenario, mov)
                    for aliado in heridos:
                        if aliado.casilla in en_rango:
                            self.ejecutar_ataque_activo(mov, aliado.casilla)
                            return

            for mov in movimientos_disponibles:
                if mov.es_curacion:
                    continue
                en_rango = ia.casillas_en_rango_ataque(self.escenario, mov)
                if mov.tipo == TipoMovimiento.SOPORTE and ia.casilla in en_rango:
                    if not ia.tiene_efecto(mov.efecto):
                        self.ejecutar_ataque_activo(mov, ia.casilla)
                        return
                for enemigo in enemigos_vivos:
                    if enemigo.casilla in en_rango and not (
                        enemigo.invisible and mov.total_casillas == 1
                    ):
                        self.ejecutar_ataque_activo(mov, enemigo.casilla)
                        return

            self.pasar_ataque()