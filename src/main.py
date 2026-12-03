import sys
import pygame

from CatalogoEscenarios import ESCENARIOS, crear_escenarios
from CatalogoPersonajes import (
    CATEGORIAS,
    PERSONAJES,
    crear_personaje,
    personajes_por_categoria,
)
from Equipo import Equipo
from FinPartida import FinPartida
from GestorCombate import GestorCombate
from InicioPartida import InicioPartida


COLORES_CATEGORIA = {
    "Tanque": (52, 101, 164),
    "Support": (76, 153, 84),
    "Daño (melee)": (190, 60, 60),
    "Daño (distancia)": (140, 80, 170),
}

COLORES_OBSTACULO = {
    "roca": (105, 105, 105),
    "muro": (75, 75, 85),
    "rio": (55, 130, 200),
    "hueco": (35, 35, 45),
    "caja": (150, 110, 70),
    "barril": (170, 90, 50),
    "escombro": (120, 100, 80),
    "trampa": (185, 140, 40),
}


class Boton:
    def __init__(self, ventana, texto, centro_x, centro_y, ancho=240, alto=55, color_normal=(40, 140, 90)):
        self.ventana = ventana
        self.texto = texto
        self.rect = pygame.Rect(0, 0, ancho, alto)
        self.rect.center = (centro_x, centro_y)
        self.color_normal = color_normal
        self.color_hover = tuple(min(255, c + 25) for c in color_normal)
        self.color_texto = (255, 255, 255)
        self.fuente = pygame.font.SysFont(None, 28)

    def pulsado(self, pos):
        return self.rect.collidepoint(pos)

    def render_boton(self):
        raton_encima = self.rect.collidepoint(pygame.mouse.get_pos())
        color = self.color_hover if raton_encima else self.color_normal
        pygame.draw.rect(self.ventana, color, self.rect, border_radius=10)
        pygame.draw.rect(
            self.ventana, (25, 25, 25), self.rect, width=2, border_radius=10
        )

        superficie_texto = self.fuente.render(self.texto, True, self.color_texto)
        rect_texto = superficie_texto.get_rect(center=self.rect.center)
        self.ventana.blit(superficie_texto, rect_texto)


class Juego:
    def __init__(self):
        pygame.init()
        pygame.mixer.init()

        info = pygame.display.Info()
        self.pantalla_ancho = info.current_w - 50
        self.pantalla_alto = info.current_h - 180
        self.ventana = pygame.display.set_mode(
            (self.pantalla_ancho, self.pantalla_alto)
        )
        pygame.display.set_caption("South Street Tactics")

        self.salir = False
        self.activo = False
        self.estado = "inicio"
        self.clock = pygame.time.Clock()

        self.fuente_titulo = pygame.font.SysFont(None, 58)
        self.fuente_aviso = pygame.font.SysFont(None, 32)
        self.fuente_texto = pygame.font.SysFont(None, 26)
        self.fuente_pequena = pygame.font.SysFont(None, 21)
        self.fuente_mini = pygame.font.SysFont(None, 16)

        self.categorias = personajes_por_categoria()
        self.max_equipo = 3
        self.seleccionados = ["Dragón", "Sacerdote", "Arquero"]
        self.indice_escenario = 0
        self.mensaje = ""

        self.escenarios_preview = crear_escenarios()
        self.escenario = None
        self._actualizar_equipo()

        self.inicio_partida = InicioPartida()
        self.fin_partida = None
        self.gestor_combate = None
        self.temporizador_ia = 0.0
        self.rects_casillas = {}
        self.rects_movimientos = []

        self.rects_escenarios = self._crear_rects_escenarios()
        self.rects_personajes = self._crear_rects_personajes()

        centro_x = self.pantalla_ancho // 2
        centro_y = self.pantalla_alto // 2
        self.boton_escoger_escenario = Boton(
            self.ventana, "Escoger escenario", centro_x, centro_y, ancho=320
        )
        self.boton_escoger_equipo = Boton(
            self.ventana, "Escoger equipo", centro_x, centro_y + 75, ancho=320
        )
        self.boton_iniciar = Boton(
            self.ventana, "Iniciar partida", centro_x, centro_y + 150, ancho=320
        )
        self.boton_volver = Boton(
            self.ventana,
            "Volver al menú",
            centro_x,
            self.pantalla_alto - 35,
            ancho=280,
            alto=45,
        )

        self.boton_cancelar_mov = Boton(
            self.ventana,
            "Cancelar movimiento",
            self.pantalla_ancho - 155,
            self.pantalla_alto - 110,
            ancho=240,
            alto=40,
            color_normal=(180, 90, 40),
        )
        self.boton_pasar_ataque = Boton(
            self.ventana,
            "No atacar / Pasar",
            self.pantalla_ancho - 155,
            self.pantalla_alto - 60,
            ancho=240,
            alto=40,
            color_normal=(90, 105, 120),
        )

    def arrancarJuego(self):
        while not self.salir:
            dt = self.clock.tick(60) / 1000
            self.gestionEventos()
            if self.activo:
                self.actualizaciones(dt)
            self.renderizacion()
        pygame.quit()
        sys.exit()

    def gestionEventos(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.salir = True

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                pos = pygame.mouse.get_pos()

                if self.estado == "inicio":
                    self.estado = "menu"

                elif self.estado == "menu":
                    if self.boton_escoger_escenario.pulsado(pos):
                        self.mensaje = ""
                        self.estado = "escoger_escenario"
                    elif self.boton_escoger_equipo.pulsado(pos):
                        self.mensaje = ""
                        self.estado = "escoger_equipo"
                    elif self.boton_iniciar.pulsado(pos):
                        self._iniciar_partida()

                elif self.estado == "escoger_escenario":
                    for indice, rect in enumerate(self.rects_escenarios):
                        if rect.collidepoint(pos):
                            self.indice_escenario = indice
                            break
                    if self.boton_volver.pulsado(pos):
                        self.estado = "menu"

                elif self.estado == "escoger_equipo":
                    for nombre, rect in self.rects_personajes.items():
                        if rect.collidepoint(pos):
                            self._alternar_personaje(nombre)
                            break
                    if self.boton_volver.pulsado(pos):
                        self.mensaje = ""
                        self.estado = "menu"

                elif self.estado == "colocacion":
                    self._gestionar_clic_colocacion(pos)

                elif self.estado == "jugando":
                    self._gestionar_clic_combate(pos)

                elif self.estado == "fin_partida":
                    if self.boton_volver.pulsado(pos):
                        self.activo = False
                        self.estado = "menu"

            elif event.type == pygame.KEYDOWN:
                if self.estado == "inicio":
                    self.estado = "menu"
                elif event.key == pygame.K_ESCAPE:
                    if self.estado in (
                        "jugando",
                        "colocacion",
                        "fin_partida",
                        "escoger_escenario",
                        "escoger_equipo",
                    ):
                        self.activo = False
                        self.mensaje = ""
                        self.estado = "menu"

    def actualizaciones(self, dt):
        if self.estado != "jugando" or self.gestor_combate is None:
            return

        if self.fin_partida is not None and self.fin_partida.partida_terminada:
            self.estado = "fin_partida"
            return

        if not self.gestor_combate.es_turno_jugador():
            self.temporizador_ia += dt
            if self.temporizador_ia >= 0.75:
                self.temporizador_ia = 0.0
                self.gestor_combate.ejecutar_turno_ia()
                if self.fin_partida.partida_terminada:
                    self.estado = "fin_partida"

    def _actualizar_equipo(self):
        personajes = [crear_personaje(nombre) for nombre in self.seleccionados]
        self.equipo_actual = Equipo("Equipo 1", personajes)
        self.equipos = [self.equipo_actual]

    def _alternar_personaje(self, nombre):
        if nombre in self.seleccionados:
            if len(self.seleccionados) == 1:
                self.mensaje = "El equipo debe tener al menos un personaje"
                return
            self.seleccionados.remove(nombre)
        else:
            if len(self.seleccionados) >= self.max_equipo:
                self.mensaje = f"Máximo {self.max_equipo} personajes en el equipo"
                return
            self.seleccionados.append(nombre)

        self.mensaje = ""
        self._actualizar_equipo()

    def _iniciar_partida(self):
        self.inicio_partida = InicioPartida()
        self.inicio_partida.preparar_colocacion(
            self.indice_escenario, self.seleccionados
        )
        self.escenario = self.inicio_partida.escenario
        self.equipo_actual = self.inicio_partida.equipo_jugador
        personaje_actual = self.inicio_partida.personaje_actual_a_colocar()
        self.mensaje = (
            f"Coloca a {personaje_actual.nombre} en tu mitad izquierda del escenario."
        )
        self.activo = True
        self.estado = "colocacion"

    def _gestionar_clic_colocacion(self, pos):
        casilla_clic = self._casilla_en_pos(pos)
        if casilla_clic is None:
            return

        exito, msg = self.inicio_partida.colocar_personaje_jugador(casilla_clic)
        self.mensaje = msg

        if exito and not self.inicio_partida.fase_colocacion:
            orden_turnos = self.inicio_partida.calcular_orden_turnos()
            self.fin_partida = FinPartida(
                self.escenario,
                self.inicio_partida.equipo_jugador,
                self.inicio_partida.equipo_ia,
            )
            self.gestor_combate = GestorCombate(
                self.escenario,
                self.inicio_partida.equipo_jugador,
                self.inicio_partida.equipo_ia,
                orden_turnos,
                self.fin_partida,
            )
            self.gestor_combate.registrar_mensaje(
                f"Moneda al aire: prioridad inicial de desempate para {self.inicio_partida.moneda_ganador}."
            )
            self.gestor_combate.iniciar_turno_actual()
            self.temporizador_ia = 0.0
            self.estado = "jugando"

    def _gestionar_clic_combate(self, pos):
        if not self.gestor_combate.es_turno_jugador():
            return

        activo = self.gestor_combate.personaje_activo()
        if activo is None:
            return

        if self.gestor_combate.fase_turno == "mover":
            casilla_clic = self._casilla_en_pos(pos)
            if casilla_clic is not None:
                exito, msg = self.gestor_combate.mover_personaje_activo(casilla_clic)
                self.mensaje = msg
                if exito and self.gestor_combate.fase_turno == "elegir_ataque":
                    if activo.movimientos:
                        self.gestor_combate.movimiento_seleccionado = activo.movimientos[0]

        elif self.gestor_combate.fase_turno == "elegir_ataque":
            if self.boton_cancelar_mov.pulsado(pos):
                _, msg = self.gestor_combate.cancelar_movimiento()
                self.mensaje = msg
                return

            if self.boton_pasar_ataque.pulsado(pos):
                self.gestor_combate.pasar_ataque()
                self.mensaje = ""
                return

            for mov, rect in self.rects_movimientos:
                if rect.collidepoint(pos):
                    self.gestor_combate.movimiento_seleccionado = mov
                    self.mensaje = f"Movimiento seleccionado: {mov.nombre}"
                    return

            casilla_clic = self._casilla_en_pos(pos)
            mov_sel = self.gestor_combate.movimiento_seleccionado
            if casilla_clic is not None and mov_sel is not None:
                exito, msg = self.gestor_combate.ejecutar_ataque_activo(
                    mov_sel, casilla_clic
                )
                self.mensaje = msg
                if self.fin_partida.partida_terminada:
                    self.estado = "fin_partida"

    def _casilla_en_pos(self, pos):
        for coord, rect in self.rects_casillas.items():
            if rect.collidepoint(pos):
                return self.escenario.obtener_casilla(*coord)
        return None

    def _crear_rects_escenarios(self):
        columnas = len(ESCENARIOS)
        espacio = 10
        ancho = min(
            180,
            (self.pantalla_ancho - 80 - espacio * (columnas - 1)) // columnas,
        )
        alto = 230
        total_ancho = columnas * ancho + espacio * (columnas - 1)
        x0 = (self.pantalla_ancho - total_ancho) // 2
        y0 = 115

        return [
            pygame.Rect(
                x0 + indice * (ancho + espacio),
                y0,
                ancho,
                alto,
            )
            for indice in range(columnas)
        ]

    def _crear_rects_personajes(self):
        columnas = len(CATEGORIAS)
        espacio = 8
        ancho = min(
            210,
            (self.pantalla_ancho - 80 - espacio * (columnas - 1)) // columnas,
        )
        alto = 70
        total_ancho = columnas * ancho + espacio * (columnas - 1)
        x0 = (self.pantalla_ancho - total_ancho) // 2
        y0 = 112

        rects = {}
        for columna, categoria in enumerate(CATEGORIAS):
            for fila, nombre in enumerate(self.categorias[categoria]):
                x = x0 + columna * (ancho + espacio)
                y = y0 + fila * (alto + espacio)
                rects[nombre] = pygame.Rect(x, y, ancho, alto)

        return rects

    def _dibujar_inicio(self):
        titulo = self.fuente_titulo.render("South Street Tactics", True, (25, 45, 65))
        aviso = self.fuente_aviso.render(
            "Pulsa cualquier tecla para empezar",
            True,
            (40, 40, 40),
        )
        self.ventana.blit(
            titulo,
            titulo.get_rect(
                center=(self.pantalla_ancho // 2, self.pantalla_alto // 2 - 35)
            ),
        )
        self.ventana.blit(
            aviso,
            aviso.get_rect(
                center=(self.pantalla_ancho // 2, self.pantalla_alto // 2 + 25)
            ),
        )

    def _dibujar_menu(self):
        datos = ESCENARIOS[self.indice_escenario]
        centro_x = self.pantalla_ancho // 2
        centro_y = self.pantalla_alto // 2

        titulo = self.fuente_titulo.render("MENÚ", True, (25, 45, 65))
        escenario_txt = self.fuente_texto.render(
            f"Escenario: {datos['nombre']} "
            f"({datos['tamano'][0]}x{datos['tamano'][1]})",
            True,
            (50, 50, 50),
        )
        equipo_txt = self.fuente_texto.render(
            f"Equipo: {', '.join(self.seleccionados)}",
            True,
            (50, 50, 50),
        )

        self.ventana.blit(titulo, titulo.get_rect(center=(centro_x, centro_y - 170)))
        self.ventana.blit(escenario_txt, escenario_txt.get_rect(center=(centro_x, centro_y - 120)))
        self.ventana.blit(equipo_txt, equipo_txt.get_rect(center=(centro_x, centro_y - 85)))

        self.boton_escoger_escenario.render_boton()
        self.boton_escoger_equipo.render_boton()
        self.boton_iniciar.render_boton()

    def _dibujar_escoger_escenario(self):
        centro_x = self.pantalla_ancho // 2
        titulo = self.fuente_titulo.render("ESCOGER ESCENARIO", True, (25, 45, 65))
        subtitulo = self.fuente_texto.render(
            "El tamaño de cada escenario es fijo. Elige uno para jugar.",
            True,
            (60, 60, 60),
        )

        self.ventana.blit(titulo, titulo.get_rect(center=(centro_x, 45)))
        self.ventana.blit(subtitulo, subtitulo.get_rect(center=(centro_x, 85)))

        for indice, rect in enumerate(self.rects_escenarios):
            datos = ESCENARIOS[indice]
            seleccionado = indice == self.indice_escenario
            color_fondo = (235, 245, 230) if seleccionado else (245, 246, 240)
            color_borde = (40, 140, 90) if seleccionado else (90, 100, 90)

            pygame.draw.rect(self.ventana, color_fondo, rect, border_radius=10)
            pygame.draw.rect(
                self.ventana,
                color_borde,
                rect,
                width=4 if seleccionado else 1,
                border_radius=10,
            )

            nombre = self.fuente_pequena.render(datos["nombre_corto"], True, (25, 45, 65))
            self.ventana.blit(nombre, nombre.get_rect(center=(rect.centerx, rect.y + 20)))

            tamano = self.fuente_mini.render(
                f"{datos['tamano'][0]} x {datos['tamano'][1]}", True, (60, 60, 60)
            )
            self.ventana.blit(tamano, tamano.get_rect(center=(rect.centerx, rect.y + 45)))

            preview = self.escenarios_preview[indice]
            celdas_obstaculo = len(preview.posicion_obstaculos())
            info1 = self.fuente_mini.render(
                f"{len(preview.obstaculos)} obstáculos", True, (60, 60, 60)
            )
            info2 = self.fuente_mini.render(
                f"{celdas_obstaculo} casillas", True, (60, 60, 60)
            )
            self.ventana.blit(info1, info1.get_rect(center=(rect.centerx, rect.y + 65)))
            self.ventana.blit(info2, info2.get_rect(center=(rect.centerx, rect.y + 83)))

            mini_rect = pygame.Rect(
                rect.x + 12, rect.y + 100, rect.width - 24, rect.height - 115
            )
            self._dibujar_miniatura(mini_rect, preview)

        self.boton_volver.render_boton()

    def _dibujar_miniatura(self, rect, escenario):
        ancho, alto = escenario.tamano
        margen = 8
        disponible_ancho = rect.width - margen * 2
        disponible_alto = rect.height - margen * 2
        celda = max(2, min(disponible_ancho // ancho, disponible_alto // alto))
        tablero_ancho = celda * ancho
        tablero_alto = celda * alto
        x0 = rect.x + (rect.width - tablero_ancho) // 2
        y0 = rect.y + (rect.height - tablero_alto) // 2

        for casilla in escenario.casillas:
            x, y = casilla.coordenadas
            color = (230, 235, 215)
            if casilla.obstaculo is not None:
                color = COLORES_OBSTACULO.get(casilla.obstaculo.tipo, (105, 105, 105))
            pygame.draw.rect(
                self.ventana, color, (x0 + x * celda, y0 + y * celda, celda, celda)
            )

        pygame.draw.rect(
            self.ventana, (60, 60, 60), (x0, y0, tablero_ancho, tablero_alto), width=1
        )

    def _dibujar_escoger_equipo(self):
        centro_x = self.pantalla_ancho // 2
        titulo = self.fuente_titulo.render("ESCOGER EQUIPO", True, (25, 45, 65))
        texto_subtitulo = self.mensaje or (
            f"Elige hasta {self.max_equipo} personajes. "
            "Dragón, Sacerdote y Arquero tienen movimientos completos de prueba."
        )
        color_subtitulo = (180, 40, 40) if self.mensaje else (60, 60, 60)
        subtitulo = self.fuente_texto.render(texto_subtitulo, True, color_subtitulo)

        self.ventana.blit(titulo, titulo.get_rect(center=(centro_x, 45)))
        self.ventana.blit(subtitulo, subtitulo.get_rect(center=(centro_x, 85)))

        for columna, categoria in enumerate(CATEGORIAS):
            color_categoria = COLORES_CATEGORIA[categoria]
            primer_rect = self.rects_personajes[self.categorias[categoria][0]]
            etiqueta = self.fuente_mini.render(categoria, True, color_categoria)
            self.ventana.blit(etiqueta, etiqueta.get_rect(center=(primer_rect.centerx, 100)))

            for nombre in self.categorias[categoria]:
                rect = self.rects_personajes[nombre]
                seleccionado = nombre in self.seleccionados
                color_fondo = (235, 245, 230) if seleccionado else (245, 246, 240)
                color_borde = (40, 140, 90) if seleccionado else (90, 100, 90)

                pygame.draw.rect(self.ventana, color_fondo, rect, border_radius=8)
                pygame.draw.rect(
                    self.ventana,
                    color_borde,
                    rect,
                    width=3 if seleccionado else 1,
                    border_radius=8,
                )
                pygame.draw.rect(
                    self.ventana,
                    color_categoria,
                    (rect.x + 1, rect.y + 10, 6, rect.height - 20),
                    border_radius=3,
                )

                nombre_txt = self.fuente_pequena.render(nombre, True, (25, 45, 65))
                self.ventana.blit(nombre_txt, (rect.x + 16, rect.y + 8))

                datos = PERSONAJES[nombre]
                stats = self.fuente_mini.render(
                    f"V{datos['p_vida']} D{datos['p_defensa']} "
                    f"A{datos['p_ataque']} R{datos['p_rango']} "
                    f"Vel{datos['p_velocidad']}",
                    True,
                    (60, 60, 60),
                )
                self.ventana.blit(stats, (rect.x + 16, rect.y + 40))

        equipo_txt = self.fuente_pequena.render(
            f"Equipo ({len(self.seleccionados)}/{self.max_equipo}): "
            f"{', '.join(self.seleccionados)}",
            True,
            (30, 30, 30),
        )
        self.ventana.blit(
            equipo_txt, equipo_txt.get_rect(center=(centro_x, self.pantalla_alto - 85))
        )
        self.boton_volver.render_boton()

    def _dibujar_escenario(self):
        ancho, alto = self.escenario.tamano
        zona_tablero_ancho = self.pantalla_ancho - 560
        zona_tablero_alto = self.pantalla_alto - 175
        tam_casilla = min(
            70,
            zona_tablero_alto // max(alto, 1),
            zona_tablero_ancho // max(ancho, 1),
        )
        tam_casilla = max(tam_casilla, 22)

        tablero_ancho = ancho * tam_casilla
        tablero_alto = alto * tam_casilla
        origen_x = 280 + (zona_tablero_ancho - tablero_ancho) // 2
        origen_y = 95 + (zona_tablero_alto - tablero_alto) // 2

        self.rects_casillas = {}

        resaltado_colocacion = set()
        resaltado_movimiento = set()
        resaltado_ataque = set()
        activo = None

        if self.estado == "colocacion":
            resaltado_colocacion = set(self.inicio_partida.casillas_validas_jugador)
        elif self.estado == "jugando" and self.gestor_combate is not None:
            activo = self.gestor_combate.personaje_activo()
            if activo is not None and self.gestor_combate.es_turno_jugador():
                if self.gestor_combate.fase_turno == "mover":
                    resaltado_movimiento = set(
                        activo.casillas_alcanzables(self.escenario).keys()
                    )
                elif self.gestor_combate.fase_turno == "elegir_ataque":
                    mov_sel = self.gestor_combate.movimiento_seleccionado
                    resaltado_ataque = set(
                        activo.casillas_en_rango_ataque(self.escenario, mov_sel)
                    )

        for casilla in self.escenario.casillas:
            x, y = casilla.coordenadas
            rect = pygame.Rect(
                origen_x + x * tam_casilla,
                origen_y + y * tam_casilla,
                tam_casilla,
                tam_casilla,
            )
            self.rects_casillas[(x, y)] = rect

            if not casilla.esta_activa():
                pygame.draw.rect(self.ventana, (25, 30, 38), rect)
                pygame.draw.rect(self.ventana, (45, 50, 60), rect, width=1)
                continue

            color_base = (240, 245, 225)
            if casilla in resaltado_colocacion and not casilla.esta_ocupado():
                color_base = (200, 242, 205)
            elif casilla in resaltado_movimiento:
                color_base = (195, 232, 252)
            elif casilla in resaltado_ataque:
                color_base = (255, 212, 200)

            pygame.draw.rect(self.ventana, color_base, rect)

            if getattr(casilla, "aviso_caida", False):
                pygame.draw.rect(self.ventana, (220, 45, 45), rect, width=3)
            else:
                pygame.draw.rect(self.ventana, (90, 100, 90), rect, width=1)

            if casilla.obstaculo is not None:
                color_obstaculo = COLORES_OBSTACULO.get(
                    casilla.obstaculo.tipo, (105, 105, 105)
                )
                if getattr(casilla.obstaculo, "es_trampa", False):
                    puntos = [
                        (rect.centerx, rect.top + 6),
                        (rect.right - 6, rect.centery),
                        (rect.centerx, rect.bottom - 6),
                        (rect.left + 6, rect.centery),
                    ]
                    pygame.draw.polygon(self.ventana, color_obstaculo, puntos)
                else:
                    pygame.draw.rect(
                        self.ventana,
                        color_obstaculo,
                        rect.inflate(-8, -8),
                        border_radius=6,
                    )
                    if (
                        casilla.obstaculo.destructible
                        and casilla.coordenadas
                        == casilla.obstaculo.casillas[0].coordenadas
                    ):
                        vida_txt = self.fuente_mini.render(
                            str(casilla.obstaculo.vida), True, (255, 255, 255)
                        )
                        self.ventana.blit(vida_txt, vida_txt.get_rect(center=rect.center))

            if casilla.personaje is not None:
                p = casilla.personaje
                color_personaje = COLORES_CATEGORIA.get(p.categoria, (40, 140, 90))
                escala = getattr(p, "factor_tamano", 1.0)
                radio = max(6, int((tam_casilla // 3) * escala))

                color_aro = (
                    (255, 215, 0)
                    if p is activo
                    else (
                        (30, 90, 210)
                        if p.equipo is self.inicio_partida.equipo_jugador
                        else (210, 45, 45)
                    )
                )
                pygame.draw.circle(self.ventana, color_aro, rect.center, radio + 3)
                pygame.draw.circle(self.ventana, color_personaje, rect.center, radio)

                if tam_casilla >= 32:
                    inicial = self.fuente_pequena.render(
                        p.nombre[0].upper(), True, (255, 255, 255)
                    )
                    self.ventana.blit(inicial, inicial.get_rect(center=rect.center))

                barra_w = tam_casilla - 8
                ratio_vida = max(0.0, p.p_vida / max(1, p.p_vida_max))
                pygame.draw.rect(
                    self.ventana, (40, 40, 40), (rect.x + 4, rect.y + 3, barra_w, 4)
                )
                pygame.draw.rect(
                    self.ventana,
                    (50, 200, 80),
                    (rect.x + 4, rect.y + 3, int(barra_w * ratio_vida), 4),
                )

    def _dibujar_panel_izquierdo_turnos(self):
        panel = pygame.Rect(15, 95, 250, self.pantalla_alto - 150)
        pygame.draw.rect(self.ventana, (242, 247, 250), panel, border_radius=10)
        pygame.draw.rect(self.ventana, (80, 100, 115), panel, width=2, border_radius=10)

        titulo = self.fuente_texto.render("ORDEN DE TURNOS", True, (25, 45, 65))
        self.ventana.blit(titulo, (panel.x + 15, panel.y + 12))

        if self.gestor_combate is None:
            return

        vuelta_txt = self.fuente_pequena.render(
            f"Vuelta: {self.gestor_combate.vuelta_actual} | "
            f"Tablero: {self.escenario.dimensiones_activas()[0]}x{self.escenario.dimensiones_activas()[1]}",
            True,
            (50, 70, 85),
        )
        self.ventana.blit(vuelta_txt, (panel.x + 15, panel.y + 42))

        activo = self.gestor_combate.personaje_activo()
        y = panel.y + 75
        for idx, p in enumerate(self.gestor_combate.orden_turnos):
            es_actual = p is activo
            bg = (255, 245, 195) if es_actual else (230, 238, 242)
            fila_rect = pygame.Rect(panel.x + 10, y, panel.width - 20, 56)
            pygame.draw.rect(self.ventana, bg, fila_rect, border_radius=6)
            pygame.draw.rect(
                self.ventana,
                (190, 140, 20) if es_actual else (150, 165, 175),
                fila_rect,
                width=2 if es_actual else 1,
                border_radius=6,
            )

            bando = "J1" if p.equipo is self.inicio_partida.equipo_jugador else "IA"
            linea1 = self.fuente_pequena.render(
                f"{idx + 1}. [{bando}] {p.nombre} (Vel {p.velocidad_actual()})",
                True,
                (20, 35, 50),
            )
            linea2 = self.fuente_mini.render(
                f"PS: {p.p_vida}/{p.p_vida_max} | EN: {p.p_energia} | DEF: {p.p_defensa + p.buff_defensa}",
                True,
                (60, 60, 60),
            )
            self.ventana.blit(linea1, (fila_rect.x + 8, fila_rect.y + 6))
            self.ventana.blit(linea2, (fila_rect.x + 8, fila_rect.y + 28))

            if p.estado:
                est_txt = self.fuente_mini.render(
                    ", ".join(e.nombre for e in p.estado), True, (165, 45, 45)
                )
                self.ventana.blit(est_txt, (fila_rect.x + 8, fila_rect.y + 42))

            y += 64

    def _dibujar_panel_derecho_acciones(self):
        panel = pygame.Rect(self.pantalla_ancho - 285, 95, 270, self.pantalla_alto - 150)
        pygame.draw.rect(self.ventana, (242, 247, 250), panel, border_radius=10)
        pygame.draw.rect(self.ventana, (80, 100, 115), panel, width=2, border_radius=10)

        self.rects_movimientos = []
        if self.gestor_combate is None:
            return

        activo = self.gestor_combate.personaje_activo()
        if activo is None:
            return

        titulo = self.fuente_texto.render("ACCIONES", True, (25, 45, 65))
        self.ventana.blit(titulo, (panel.x + 15, panel.y + 12))

        fase_txt = self.fuente_pequena.render(
            f"Fase: {self.gestor_combate.fase_turno.upper()}", True, (40, 95, 130)
        )
        self.ventana.blit(fase_txt, (panel.x + 15, panel.y + 42))

        y = panel.y + 72
        for mov in activo.movimientos:
            rect_m = pygame.Rect(panel.x + 12, y, panel.width - 24, 62)
            seleccionado = mov is self.gestor_combate.movimiento_seleccionado
            bg = (210, 240, 220) if seleccionado else (232, 236, 240)
            pygame.draw.rect(self.ventana, bg, rect_m, border_radius=6)
            pygame.draw.rect(
                self.ventana,
                (40, 140, 90) if seleccionado else (130, 140, 150),
                rect_m,
                width=2 if seleccionado else 1,
                border_radius=6,
            )

            t1 = self.fuente_pequena.render(
                f"{mov.nombre} ({mov.coste_energia} EN)", True, (20, 35, 50)
            )
            tipo_val = f"Cura {mov.dano}" if mov.es_curacion else f"Daño +{mov.dano}"
            t2 = self.fuente_mini.render(
                f"{tipo_val} | Área {mov.casillas_afectadas[0]}x{mov.casillas_afectadas[1]} | Ef: {mov.efecto.value}",
                True,
                (60, 60, 60),
            )
            self.ventana.blit(t1, (rect_m.x + 8, rect_m.y + 8))
            self.ventana.blit(t2, (rect_m.x + 8, rect_m.y + 34))

            self.rects_movimientos.append((mov, rect_m))
            y += 70

        log_y = y + 10
        log_tit = self.fuente_pequena.render("Registro:", True, (25, 45, 65))
        self.ventana.blit(log_tit, (panel.x + 15, log_y))
        log_y += 22
        for linea in self.gestor_combate.log_combate[-5:]:
            txt_l = self.fuente_mini.render(linea[:42], True, (45, 45, 45))
            self.ventana.blit(txt_l, (panel.x + 15, log_y))
            log_y += 18

        if (
            self.gestor_combate.es_turno_jugador()
            and self.gestor_combate.fase_turno == "elegir_ataque"
        ):
            self.boton_cancelar_mov.render_boton()
            self.boton_pasar_ataque.render_boton()

    def _dibujar_colocacion(self):
        centro_x = self.pantalla_ancho // 2
        titulo = self.fuente_aviso.render(
            f"FASE DE DESPLIEGUE - {self.escenario.nombre} (ESC para volver al menú)",
            True,
            (25, 45, 65),
        )
        subtitulo = self.fuente_texto.render(
            self.mensaje, True, (30, 80, 45)
        )
        self.ventana.blit(titulo, titulo.get_rect(center=(centro_x, 28)))
        self.ventana.blit(subtitulo, subtitulo.get_rect(center=(centro_x, 62)))
        self._dibujar_escenario()

    def _dibujar_jugando(self):
        centro_x = self.pantalla_ancho // 2
        activo = self.gestor_combate.personaje_activo()
        turno_str = (
            f"Turno de {activo.nombre} ({activo.equipo.nombre})"
            if activo
            else "Combate"
        )
        titulo = self.fuente_aviso.render(
            f"{self.escenario.nombre} | {turno_str} (ESC para salir)",
            True,
            (25, 45, 65),
        )
        info = self.fuente_texto.render(
            self.mensaje or "Haz clic en una casilla azul para moverte.",
            True,
            (30, 30, 30),
        )
        self.ventana.blit(titulo, titulo.get_rect(center=(centro_x, 28)))
        self.ventana.blit(info, info.get_rect(center=(centro_x, 62)))

        self._dibujar_panel_izquierdo_turnos()
        self._dibujar_escenario()
        self._dibujar_panel_derecho_acciones()

    def _dibujar_fin_partida(self):
        centro_x = self.pantalla_ancho // 2
        centro_y = self.pantalla_alto // 2
        titulo_txt, sub_txt = self.fin_partida.pantalla_victoria_perdida()

        color_titulo = (
            (30, 130, 70)
            if self.fin_partida.ganador == "victoria"
            else (180, 45, 45)
        )
        titulo = self.fuente_titulo.render(titulo_txt, True, color_titulo)
        subtitulo = self.fuente_aviso.render(sub_txt, True, (35, 45, 55))
        resumen = self.fuente_texto.render(
            f"Vueltas jugadas: {self.fin_partida.vueltas_completadas} | "
            f"Escenario: {self.escenario.nombre}",
            True,
            (50, 50, 50),
        )

        self.ventana.blit(titulo, titulo.get_rect(center=(centro_x, centro_y - 80)))
        self.ventana.blit(subtitulo, subtitulo.get_rect(center=(centro_x, centro_y - 20)))
        self.ventana.blit(resumen, resumen.get_rect(center=(centro_x, centro_y + 30)))
        self.boton_volver.render_boton()

    def renderizacion(self):
        self.ventana.fill((150, 220, 230))

        if self.estado == "inicio":
            self._dibujar_inicio()
        elif self.estado == "menu":
            self._dibujar_menu()
        elif self.estado == "escoger_escenario":
            self._dibujar_escoger_escenario()
        elif self.estado == "escoger_equipo":
            self._dibujar_escoger_equipo()
        elif self.estado == "colocacion":
            self._dibujar_colocacion()
        elif self.estado == "jugando":
            self._dibujar_jugando()
        elif self.estado == "fin_partida":
            self._dibujar_fin_partida()

        pygame.display.flip()


if __name__ == "__main__":
    juego = Juego()
    juego.arrancarJuego()