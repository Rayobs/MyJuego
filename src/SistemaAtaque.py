import random

from EfectoDeEstado import crear_efecto_desde_tipo
from movimientos import Efecto, TipoMovimiento


class SistemaAtaque:
    """
    Implementa Atacar del UML:
      + Calcular Daño ()
      + Aplicar Daño ()
      + Aplicar Efecto ()
    """

    @staticmethod
    def obtener_casillas_area(escenario, casilla_origen, movimiento):
        filas, cols = movimiento.casillas_afectadas
        ox, oy = casilla_origen.coordenadas
        afectadas = []
        for dx in range(cols):
            for dy in range(filas):
                nx, ny = ox + dx, oy + dy
                if escenario.coordenada_valida(nx, ny):
                    c = escenario.obtener_casilla(nx, ny)
                    if c.esta_activa():
                        afectadas.append(c)
        return afectadas

    @staticmethod
    def calcular_dano(atacante, defensor, movimiento):
        """
        Fórmula exacta:
          ataque_total = ataque_base + dano_movimiento
          defensa_total = defensa_base + buff_defensa
          - Si defensa_total > ataque_total:
              no hace daño al defensor y devuelve la mitad del daño del movimiento
              si el atacante está dentro del rango del defensor.
          - En caso contrario:
              dano = ataque_total - defensa_total
        """
        ataque_total = atacante.p_ataque + movimiento.dano
        defensa_total = defensor.p_defensa + defensor.buff_defensa

        if defensa_total > ataque_total:
            contraataque = 0
            dist = defensor.distancia_a_casilla(
                atacante.casilla, permite_diagonal=movimiento.permite_diagonal
            )
            if dist <= defensor.p_rango:
                contraataque = movimiento.dano // 2
            return 0, contraataque

        return max(0, ataque_total - defensa_total), 0

    @staticmethod
    def aplicar_dano(objetivo, cantidad):
        if objetivo is None or cantidad <= 0:
            return 0
        return objetivo.recibir_dano_directo(cantidad)

    @staticmethod
    def aplicar_efecto(atacante, objetivo, movimiento):
        """Aplica el efecto de estado sin ejecutar aún el daño periódico del estado."""
        if objetivo is None or not objetivo.esta_vivo():
            return None
        if movimiento.efecto == Efecto.NINGUNO:
            return None

        existente = objetivo.obtener_efecto(movimiento.efecto)
        if existente is not None:
            existente.eliminar(objetivo)

        objetivo_cachondo = atacante if movimiento.efecto == Efecto.CACHONDO else None
        efecto_obj = crear_efecto_desde_tipo(
            movimiento.efecto,
            objetivo,
            dano_base=atacante.p_ataque + movimiento.dano,
            objetivo_cachondo=objetivo_cachondo,
        )
        if efecto_obj is not None:
            efecto_obj.aplicar(objetivo)
        return efecto_obj

    @classmethod
    def ejecutar_ataque(cls, atacante, movimiento, casilla_objetivo, escenario):
        mensajes = []
        eventos_visuales = []

        if atacante.p_energia < movimiento.coste_energia:
            return {
                "exito": False,
                "mensajes": [f"{atacante.nombre} no tiene energía suficiente para {movimiento.nombre}."],
                "eventos_visuales": [],
            }

        casillas_validas = atacante.casillas_en_rango_ataque(escenario, movimiento)
        if casilla_objetivo not in casillas_validas:
            return {
                "exito": False,
                "mensajes": ["El objetivo está fuera de rango."],
                "eventos_visuales": [],
            }

        atacante.p_energia -= movimiento.coste_energia
        casillas_impactadas = cls.obtener_casillas_area(
            escenario, casilla_objetivo, movimiento
        )
        es_individual = movimiento.total_casillas == 1

        mensajes.append(
            f"{atacante.nombre} usa {movimiento.nombre} en {casilla_objetivo.coordenadas}."
        )

        for casilla in casillas_impactadas:
            # 1. Obstáculos destructibles
            if casilla.obstaculo is not None and casilla.obstaculo.destructible:
                if not movimiento.es_curacion and movimiento.dano > 0:
                    dano_obs = atacante.p_ataque + movimiento.dano
                    destruido = casilla.obstaculo.recibir_dano(dano_obs)
                    if destruido:
                        mensajes.append("¡Un obstáculo destructible ha sido destruido!")
                    else:
                        mensajes.append(
                            f"El obstáculo recibe {dano_obs} de daño (Vida restante: {casilla.obstaculo.vida})."
                        )

            # 2. Personaje en la casilla
            objetivo = casilla.personaje
            if objetivo is None or not objetivo.esta_vivo():
                continue

            if objetivo.invisible and es_individual and objetivo is not atacante:
                mensajes.append(
                    f"{objetivo.nombre} es Ignorado Socialmente y no puede ser afectado."
                )
                continue

            # Curación (cura exactamente movimiento.dano sin mirar otras stats)
            if movimiento.es_curacion:
                curado = objetivo.curar(movimiento.dano)
                mensajes.append(f"{objetivo.nombre} recupera {curado} PS.")
                eventos_visuales.append({
                    "tipo": "curacion",
                    "coord": casilla.coordenadas,
                    "objetivo": objetivo,
                })
                efecto_creado = cls.aplicar_efecto(atacante, objetivo, movimiento)
                if efecto_creado is not None:
                    mensajes.append(
                        f"{objetivo.nombre} recibe el estado: {efecto_creado.nombre}."
                    )
                    if efecto_creado.sube_estadisticas:
                        eventos_visuales.append({
                            "tipo": "subida_estadisticas",
                            "coord": casilla.coordenadas,
                            "objetivo": objetivo,
                        })
                    elif efecto_creado.baja_estadisticas:
                        eventos_visuales.append({
                            "tipo": "bajada_estadisticas",
                            "coord": casilla.coordenadas,
                            "objetivo": objetivo,
                        })
                    if movimiento.es_ataque_sin_dano_con_estado() and efecto_creado.es_negativo:
                        eventos_visuales.append({
                            "tipo": "misil_bajada",
                            "coord": casilla.coordenadas,
                            "objetivo": objetivo,
                        })
                continue

            # Soporte
            if movimiento.tipo == TipoMovimiento.SOPORTE:
                efecto_creado = cls.aplicar_efecto(atacante, objetivo, movimiento)
                if efecto_creado is not None:
                    mensajes.append(
                        f"{objetivo.nombre} recibe el estado: {efecto_creado.nombre}."
                    )
                    if efecto_creado.sube_estadisticas:
                        eventos_visuales.append({
                            "tipo": "subida_estadisticas",
                            "coord": casilla.coordenadas,
                            "objetivo": objetivo,
                        })
                    elif efecto_creado.baja_estadisticas:
                        eventos_visuales.append({
                            "tipo": "bajada_estadisticas",
                            "coord": casilla.coordenadas,
                            "objetivo": objetivo,
                        })
                    if movimiento.es_ataque_sin_dano_con_estado() and efecto_creado.es_negativo:
                        eventos_visuales.append({
                            "tipo": "misil_bajada",
                            "coord": casilla.coordenadas,
                            "objetivo": objetivo,
                        })
                continue

            # Ataque ofensivo
            if objetivo is atacante and not movimiento.afecta_aliados:
                continue

            efecto_cachondo = atacante.obtener_efecto(Efecto.CACHONDO)
            if (
                efecto_cachondo is not None
                and (
                    efecto_cachondo.objetivo_cachondo is None
                    or efecto_cachondo.objetivo_cachondo is objetivo
                )
                and random.random() < 0.50
            ):
                mensajes.append(
                    f"{atacante.nombre} está Cachondo por {objetivo.nombre} y evita hacerle daño."
                )
                continue

            dano_defensor, dano_reflejado = cls.calcular_dano(
                atacante, objetivo, movimiento
            )

            if dano_defensor > 0:
                aplicado = cls.aplicar_dano(objetivo, dano_defensor)
                mensajes.append(f"{objetivo.nombre} recibe {aplicado} de daño.")
            else:
                mensajes.append(
                    f"La defensa de {objetivo.nombre} supera el ataque (0 daño)."
                )
                if dano_reflejado > 0:
                    reflejado_real = cls.aplicar_dano(atacante, dano_reflejado)
                    mensajes.append(
                        f"¡{objetivo.nombre} devuelve {reflejado_real} de daño a {atacante.nombre}!"
                    )

            if objetivo.esta_vivo():
                efecto_creado = cls.aplicar_efecto(atacante, objetivo, movimiento)
                if efecto_creado is not None:
                    mensajes.append(
                        f"{objetivo.nombre} ahora sufre: {efecto_creado.nombre}."
                    )
                    if efecto_creado.sube_estadisticas:
                        eventos_visuales.append({
                            "tipo": "subida_estadisticas",
                            "coord": casilla.coordenadas,
                            "objetivo": objetivo,
                        })
                    elif efecto_creado.baja_estadisticas:
                        eventos_visuales.append({
                            "tipo": "bajada_estadisticas",
                            "coord": casilla.coordenadas,
                            "objetivo": objetivo,
                        })
                    if movimiento.es_ataque_sin_dano_con_estado() and efecto_creado.es_negativo:
                        eventos_visuales.append({
                            "tipo": "misil_bajada",
                            "coord": casilla.coordenadas,
                            "objetivo": objetivo,
                        })

        return {
            "exito": True,
            "mensajes": mensajes,
            "eventos_visuales": eventos_visuales,
        }