import sys
import pygame

from CatalogoEscenarios import ESCENARIOS, crear_escenario, crear_escenarios
from CatalogoPersonajes import (
    CATEGORIAS,
    PERSONAJES,
    crear_personaje,
    personajes_por_categoria,
)
from Equipo import Equipo


COLORES_CATEGORIA = {
    "Tanque": (52, 101, 164),
    "Support": (76, 153, 84),
    "Daño (melee)": (190, 60, 60),
    "Daño (distancia)": (140, 80, 170),
}

COLORES_OBSTACULO = {
    "roca": (105, 105, 105),
    "muro": (75, 75, 85),
    "caja": (150, 110, 70),
    "barril": (170, 90, 50),
    "escombro": (120, 100, 80),
}


class Boton:
    def __init__(self, ventana, texto, centro_x, centro_y, ancho=240, alto=55):
        self.ventana = ventana
        self.texto = texto
        self.rect = pygame.Rect(0, 0, ancho, alto)
        self.rect.center = (centro_x, centro_y)
        self.color_normal = (40, 140, 90)
        self.color_hover = (60, 175, 115)
        self.color_texto = (255, 255, 255)
        self.fuente = pygame.font.SysFont(None, 36)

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

        # Pantalla
        info = pygame.display.Info()
        self.pantalla_ancho = info.current_w - 50
        self.pantalla_alto = info.current_h - 250
        self.ventana = pygame.display.set_mode(
            (self.pantalla_ancho, self.pantalla_alto)
        )

        pygame.display.set_caption("South Street Tactics")

        self.salir = False
        self.activo = False
        self.estado = "inicio"
        self.clock = pygame.time.Clock()

        # Fuentes
        self.fuente_titulo = pygame.font.SysFont(None, 64)
        self.fuente_aviso = pygame.font.SysFont(None, 36)
        self.fuente_texto = pygame.font.SysFont(None, 30)
        self.fuente_pequena = pygame.font.SysFont(None, 22)
        self.fuente_mini = pygame.font.SysFont(None, 16)

        # Catálogos
        self.categorias = personajes_por_categoria()
        self.max_equipo = 3
        self.seleccionados = ["Dragón", "Sacerdote", "Arquero"]
        self.indice_escenario = 0
        self.mensaje = ""

        self.escenarios_preview = crear_escenarios()
        self.escenario = None
        self._actualizar_equipo()

        # Distribución de las tarjetas
        self.rects_escenarios = self._crear_rects_escenarios()
        self.rects_personajes = self._crear_rects_personajes()

        # Botones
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

            elif event.type == pygame.MOUSEBUTTONDOWN:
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

            elif event.type == pygame.KEYDOWN:
                if self.estado == "inicio":
                    self.estado = "menu"
                elif event.key == pygame.K_ESCAPE:
                    if self.estado in ("jugando", "escoger_escenario", "escoger_equipo"):
                        self.activo = False
                        self.mensaje = ""
                        self.estado = "menu"

    def actualizaciones(self, dt):
        # Aquí irá la lógica del juego cuando esté activo
        pass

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
        self.escenario = crear_escenario(self.indice_escenario)
        self._actualizar_equipo()
        self._colocar_personajes()
        self.activo = True
        self.estado = "jugando"

    def _colocar_personajes(self):
        ancho, alto = self.escenario.tamano
        objetivo = (ancho // 2, alto - 2)

        libres = [
            casilla
            for casilla in self.escenario.casillas
            if casilla.transitable() and casilla.personaje is None
        ]
        libres.sort(
            key=lambda casilla: (
                abs(casilla.coordenadas[0] - objetivo[0])
                + abs(casilla.coordenadas[1] - objetivo[1]),
                casilla.coordenadas[1],
                casilla.coordenadas[0],
            )
        )

        if len(libres) < len(self.equipo_actual.personajes):
            raise ValueError("No hay suficientes casillas libres para el equipo")

        for personaje, casilla in zip(self.equipo_actual.personajes, libres):
            casilla.ocupar(personaje)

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

    def _nombre_con_estado(self, personaje):
        if not personaje.estado:
            return personaje.nombre
        estados = ", ".join(efecto.tipo for efecto in personaje.estado)
        return f"{personaje.nombre} ({estados})"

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
            f"Equipo: {self.equipo_actual.nombre} - "
            f"{', '.join(self._nombre_con_estado(p) for p in self.equipo_actual.personajes)}",
            True,
            (50, 50, 50),
        )

        self.ventana.blit(
            titulo,
            titulo.get_rect(center=(centro_x, centro_y - 170)),
        )
        self.ventana.blit(
            escenario_txt,
            escenario_txt.get_rect(center=(centro_x, centro_y - 120)),
        )
        self.ventana.blit(
            equipo_txt,
            equipo_txt.get_rect(center=(centro_x, centro_y - 85)),
        )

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

        self.ventana.blit(
            titulo,
            titulo.get_rect(center=(centro_x, 45)),
        )
        self.ventana.blit(
            subtitulo,
            subtitulo.get_rect(center=(centro_x, 85)),
        )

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

            nombre = self.fuente_pequena.render(
                datos["nombre_corto"], True, (25, 45, 65)
            )
            self.ventana.blit(
                nombre,
                nombre.get_rect(center=(rect.centerx, rect.y + 20)),
            )

            tamano = self.fuente_mini.render(
                f"{datos['tamano'][0]} x {datos['tamano'][1]}",
                True,
                (60, 60, 60),
            )
            self.ventana.blit(
                tamano,
                tamano.get_rect(center=(rect.centerx, rect.y + 45)),
            )

            preview = self.escenarios_preview[indice]
            celdas_obstaculo = len(preview.posicion_obstaculos())
            info1 = self.fuente_mini.render(
                f"{len(preview.obstaculos)} obstáculos",
                True,
                (60, 60, 60),
            )
            info2 = self.fuente_mini.render(
                f"{celdas_obstaculo} casillas",
                True,
                (60, 60, 60),
            )
            self.ventana.blit(
                info1,
                info1.get_rect(center=(rect.centerx, rect.y + 65)),
            )
            self.ventana.blit(
                info2,
                info2.get_rect(center=(rect.centerx, rect.y + 83)),
            )

            mini_rect = pygame.Rect(
                rect.x + 12,
                rect.y + 100,
                rect.width - 24,
                rect.height - 115,
            )
            self._dibujar_miniatura(mini_rect, preview)

        self.boton_volver.render_boton()

    def _dibujar_miniatura(self, rect, escenario):
        ancho, alto = escenario.tamano
        margen = 8
        disponible_ancho = rect.width - margen * 2
        disponible_alto = rect.height - margen * 2
        celda = max(
            2,
            min(disponible_ancho // ancho, disponible_alto // alto),
        )
        tablero_ancho = celda * ancho
        tablero_alto = celda * alto
        x0 = rect.x + (rect.width - tablero_ancho) // 2
        y0 = rect.y + (rect.height - tablero_alto) // 2

        for casilla in escenario.casillas:
            x, y = casilla.coordenadas
            color = (230, 235, 215)
            if casilla.obstaculo is not None:
                color = COLORES_OBSTACULO.get(
                    casilla.obstaculo.tipo, (105, 105, 105)
                )
            pygame.draw.rect(
                self.ventana,
                color,
                (x0 + x * celda, y0 + y * celda, celda, celda),
            )

        pygame.draw.rect(
            self.ventana,
            (60, 60, 60),
            (x0, y0, tablero_ancho, tablero_alto),
            width=1,
        )

    def _dibujar_escoger_equipo(self):
        centro_x = self.pantalla_ancho // 2
        titulo = self.fuente_titulo.render("ESCOGER EQUIPO", True, (25, 45, 65))
        texto_subtitulo = self.mensaje or (
            f"Elige hasta {self.max_equipo} personajes. "
            "Las estadísticas no se pueden modificar."
        )
        color_subtitulo = (180, 40, 40) if self.mensaje else (60, 60, 60)
        subtitulo = self.fuente_texto.render(
            texto_subtitulo, True, color_subtitulo
        )

        self.ventana.blit(
            titulo,
            titulo.get_rect(center=(centro_x, 45)),
        )
        self.ventana.blit(
            subtitulo,
            subtitulo.get_rect(center=(centro_x, 85)),
        )

        for columna, categoria in enumerate(CATEGORIAS):
            color_categoria = COLORES_CATEGORIA[categoria]
            primer_rect = self.rects_personajes[
                self.categorias[categoria][0]
            ]
            etiqueta = self.fuente_mini.render(
                categoria, True, color_categoria
            )
            self.ventana.blit(
                etiqueta,
                etiqueta.get_rect(
                    center=(primer_rect.centerx, 100)
                ),
            )

            for nombre in self.categorias[categoria]:
                rect = self.rects_personajes[nombre]
                seleccionado = nombre in self.seleccionados
                color_fondo = (
                    (235, 245, 230) if seleccionado else (245, 246, 240)
                )
                color_borde = (
                    (40, 140, 90) if seleccionado else (90, 100, 90)
                )

                pygame.draw.rect(
                    self.ventana, color_fondo, rect, border_radius=8
                )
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

                nombre_txt = self.fuente_pequena.render(
                    nombre, True, (25, 45, 65)
                )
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
            equipo_txt,
            equipo_txt.get_rect(
                center=(centro_x, self.pantalla_alto - 85)
            ),
        )
        self.boton_volver.render_boton()

    def _dibujar_escenario(self):
        ancho, alto = self.escenario.tamano
        tam_casilla = min(
            80,
            (self.pantalla_alto - 210) // max(alto, 1),
            (self.pantalla_ancho - 100) // max(ancho, 1),
        )
        tam_casilla = max(tam_casilla, 20)

        tablero_ancho = ancho * tam_casilla
        tablero_alto = alto * tam_casilla
        origen_x = (self.pantalla_ancho - tablero_ancho) // 2
        origen_y = 115 + (self.pantalla_alto - 210 - tablero_alto) // 2

        for casilla in self.escenario.casillas:
            x, y = casilla.coordenadas
            rect = pygame.Rect(
                origen_x + x * tam_casilla,
                origen_y + y * tam_casilla,
                tam_casilla,
                tam_casilla,
            )
            pygame.draw.rect(self.ventana, (240, 245, 225), rect)
            pygame.draw.rect(self.ventana, (90, 100, 90), rect, width=1)

            if casilla.obstaculo is not None:
                color_obstaculo = COLORES_OBSTACULO.get(
                    casilla.obstaculo.tipo, (105, 105, 105)
                )
                pygame.draw.rect(
                    self.ventana,
                    color_obstaculo,
                    rect.inflate(-10, -10),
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
                    self.ventana.blit(
                        vida_txt, vida_txt.get_rect(center=rect.center)
                    )

            if casilla.personaje is not None:
                color_personaje = COLORES_CATEGORIA.get(
                    casilla.personaje.categoria, (40, 140, 90)
                )
                radio = max(6, tam_casilla // 3)
                pygame.draw.circle(
                    self.ventana, color_personaje, rect.center, radio
                )
                pygame.draw.circle(
                    self.ventana,
                    (20, 20, 20),
                    rect.center,
                    radio,
                    width=2,
                )
                if tam_casilla >= 36:
                    inicial = self.fuente_pequena.render(
                        casilla.personaje.nombre[0].upper(),
                        True,
                        (255, 255, 255),
                    )
                    self.ventana.blit(
                        inicial, inicial.get_rect(center=rect.center)
                    )

    def _dibujar_leyenda(self):
        items = [
            (COLORES_CATEGORIA["Tanque"], "Tanque"),
            (COLORES_CATEGORIA["Support"], "Support"),
            (COLORES_CATEGORIA["Daño (melee)"], "Melee"),
            (COLORES_CATEGORIA["Daño (distancia)"], "Distancia"),
            ((105, 105, 105), "Gris: bloquea"),
            ((150, 110, 70), "Marrón: destructible"),
        ]

        ancho_total = 0
        for _, texto in items:
            ancho_total += 12 + 5 + self.fuente_mini.size(texto)[0] + 20
        x = (self.pantalla_ancho - ancho_total) // 2
        y = self.pantalla_alto - 25

        for color, texto in items:
            pygame.draw.rect(self.ventana, color, (x, y - 6, 12, 12))
            pygame.draw.rect(
                self.ventana, (40, 40, 40), (x, y - 6, 12, 12), width=1
            )
            etiqueta = self.fuente_mini.render(texto, True, (40, 40, 40))
            self.ventana.blit(etiqueta, (x + 17, y - 8))
            x += 12 + 5 + etiqueta.get_width() + 20

    def _dibujar_jugando(self):
        centro_x = self.pantalla_ancho // 2
        texto = self.fuente_aviso.render(
            f"¡Jugando! Equipo: {self.equipo_actual.nombre} "
            "(ESC para volver al menú)",
            True,
            (25, 45, 65),
        )
        info = self.fuente_texto.render(
            f"Escenario: {self.escenario.nombre} "
            f"({self.escenario.tamano[0]}x{self.escenario.tamano[1]}) | "
            f"Obstáculos: {len(self.escenario.obstaculos)} "
            f"({len(self.escenario.posicion_obstaculos())} casillas)",
            True,
            (30, 30, 30),
        )

        self.ventana.blit(
            texto,
            texto.get_rect(center=(centro_x, 30)),
        )
        self.ventana.blit(
            info,
            info.get_rect(center=(centro_x, 70)),
        )
        self._dibujar_escenario()

        equipo_txt = self.fuente_texto.render(
            f"Equipo: "
            f"{', '.join(self._nombre_con_estado(p) for p in self.equipo_actual.personajes)}",
            True,
            (30, 30, 30),
        )
        self.ventana.blit(
            equipo_txt,
            equipo_txt.get_rect(
                center=(centro_x, self.pantalla_alto - 55)
            ),
        )
        self._dibujar_leyenda()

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
        elif self.estado == "jugando":
            self._dibujar_jugando()

        pygame.display.flip()


if __name__ == "__main__":
    juego = Juego()
    juego.arrancarJuego()
