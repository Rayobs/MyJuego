import pygame

from CatalogoEscenarios import TIPOS_OBSTACULO
from CatalogoPersonajes import CATEGORIAS, PERSONAJES, crear_personaje
from movimientos import Efecto


DESCRIPCIONES_OBSTACULOS = {
    "roca": (
        "Roca",
        "Bloquea el paso y no es destructible. Inflige 10 de daño si un efecto obliga a pisarla.",
    ),
    "muro": (
        "Muro",
        "Bloquea el paso y no se destruye. Cobertura sólida del escenario sin daño directo.",
    ),
    "rio": (
        "Río",
        "Obstáculo infranqueable no destructible que divide zonas del mapa.",
    ),
    "hueco": (
        "Hueco",
        "Abismo o fosa no transitable y no destructible (15 de daño asociado si hay contacto forzado).",
    ),
    "caja": (
        "Caja",
        "Obstáculo destructible (20 PS) que bloquea el paso. Recibe daño de ataques y puede romperse (daño 5).",
    ),
    "barril": (
        "Barril",
        "Obstáculo destructible (30 PS) que bloquea el paso. Recibe daño de ataques y puede romperse (daño 15).",
    ),
    "escombro": (
        "Escombro",
        "Bloquea el paso y no es destructible (daño 8 asociado).",
    ),
    "trampa": (
        "Trampa",
        "Transitable: al pisarla inflige 18 de daño y se destruye al activarse.",
    ),
}

DESCRIPCIONES_EFECTOS = {
    Efecto.NINGUNO: "Sin estado adicional.",
    Efecto.COMBUSTION_ESPONTANEA: "Quemadura (5 turnos): inflige daño al final de cada turno.",
    Efecto.TIMIDO: "Tímido (2 turnos): 1/3 de probabilidad de no poder atacar al inicio del turno.",
    Efecto.ENANISMO: "Enanismo (2 turnos): reduce el tamaño y divide el movimiento a la mitad (mín. 1).",
    Efecto.NARCOLEPSIA: "Narcolepsia (4 turnos): duerme y pierde el turno (40% de despertar cada turno).",
    Efecto.IGNORADO_SOCIALMENTE: "Ignorado Socialmente (2 turnos): invisible a ataques individuales, curas y estados.",
    Efecto.INVENCIBLE: "Invencible (2 turnos): otorga una gran subida temporal de Defensa.",
    Efecto.EPILEPSICO: "Epiléptico (1 turno): causa daño al inicio del turno y hace perder el turno.",
    Efecto.DEPRIMIDO: "Deprimido (2 turnos): hace perder el turno al inicio.",
    Efecto.ANTISOCIAL: "Antisocial (2 turnos): si tiene vecinos adyacentes intenta huir; si no puede, recibe daño.",
    Efecto.SUICIDA: "Suicida (3 turnos): avanza hacia zonas peligrosas u bordes del mapa.",
    Efecto.GAY: "Gay (2 turnos): estado especial de duración limitada.",
    Efecto.CACHONDO: "Cachondo (2 turnos): 50% de probabilidad de evitar hacer daño al objetivo vinculado.",
}


class GuiaJuego:
    SECCIONES = [
        ("como_jugar", "Cómo jugar"),
        ("personajes", "Personajes"),
        ("obstaculos", "Obstáculos"),
        ("ataques", "Ataques y efectos"),
    ]

    def __init__(self, ventana, ancho, alto, fuente_titulo, fuente_texto, fuente_pequena, fuente_mini):
        self.ventana = ventana
        self.ancho = ancho
        self.alto = alto
        self.fuente_titulo = fuente_titulo
        self.fuente_texto = fuente_texto
        self.fuente_pequena = fuente_pequena
        self.fuente_mini = fuente_mini

        self.seccion_actual = "como_jugar"
        self.scroll_y = 0
        self.max_scroll = 0

        self.panel_rect = pygame.Rect(
            36, 28, max(300, ancho - 72), max(260, alto - 56)
        )
        self.boton_cerrar = pygame.Rect(
            self.panel_rect.right - 110, self.panel_rect.y + 14, 94, 34
        )
        self.rects_pestanas = {}
        self._construir_pestanas()
        self._personajes_muestra = {
            nombre: crear_personaje(nombre) for nombre in PERSONAJES
        }

    def _construir_pestanas(self):
        self.rects_pestanas = {}
        x = self.panel_rect.x + 18
        y = self.panel_rect.y + 58
        for clave, etiqueta in self.SECCIONES:
            w = max(125, self.fuente_pequena.size(etiqueta)[0] + 28)
            self.rects_pestanas[clave] = pygame.Rect(x, y, w, 34)
            x += w + 10

    def abrir(self, seccion="como_jugar"):
        if seccion in self.rects_pestanas:
            self.seccion_actual = seccion
        self.scroll_y = 0

    def manejar_evento(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                return "cerrar"
            if event.key == pygame.K_DOWN:
                self.scroll_y = min(self.max_scroll, self.scroll_y + 36)
            elif event.key == pygame.K_UP:
                self.scroll_y = max(0, self.scroll_y - 36)
        elif event.type == pygame.MOUSEWHEEL:
            self.scroll_y = max(
                0, min(self.max_scroll, self.scroll_y - event.y * 36)
            )
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = event.pos
            if self.boton_cerrar.collidepoint(pos):
                return "cerrar"
            for clave, rect in self.rects_pestanas.items():
                if rect.collidepoint(pos):
                    self.seccion_actual = clave
                    self.scroll_y = 0
                    return None
        return None

    def _lineas_envueltas(self, texto, fuente, ancho_max):
        palabras = texto.split()
        if not palabras:
            return [""]
        lineas = []
        actual = palabras[0]
        for palabra in palabras[1:]:
            prueba = f"{actual} {palabra}"
            if fuente.size(prueba)[0] <= ancho_max:
                actual = prueba
            else:
                lineas.append(actual)
                actual = palabra
        lineas.append(actual)
        return lineas

    def _dibujar_bloque_texto(self, lineas_datos, area_contenido):
        superficie_scroll = pygame.Surface(
            (area_contenido.width, max(area_contenido.height, 2600)),
            pygame.SRCALPHA,
        )
        y = 6 - self.scroll_y
        total_altura = 12

        for texto, fuente, color, extra in lineas_datos:
            for linea in self._lineas_envueltas(texto, fuente, area_contenido.width - 16):
                alto_l = fuente.get_height()
                if -alto_l <= y <= area_contenido.height:
                    surf = fuente.render(linea, True, color)
                    superficie_scroll.blit(surf, (8, y))
                y += alto_l + 3
                total_altura += alto_l + 3
            y += extra
            total_altura += extra

        self.max_scroll = max(0, total_altura - area_contenido.height)

        recorte = superficie_scroll.subsurface(
            (0, 0, area_contenido.width, area_contenido.height)
        )
        self.ventana.blit(recorte, area_contenido.topleft)

        if self.max_scroll > 0:
            track_rect = pygame.Rect(
                area_contenido.right - 8,
                area_contenido.y + 4,
                5,
                area_contenido.height - 8,
            )
            pygame.draw.rect(self.ventana, (215, 222, 228), track_rect, border_radius=3)
            proporcion = area_contenido.height / (area_contenido.height + self.max_scroll)
            thumb_h = max(24, int(track_rect.height * proporcion))
            ratio_scroll = self.scroll_y / max(1, self.max_scroll)
            thumb_y = track_rect.y + int((track_rect.height - thumb_h) * ratio_scroll)
            pygame.draw.rect(
                self.ventana,
                (90, 115, 135),
                (track_rect.x, thumb_y, track_rect.width, thumb_h),
                border_radius=3,
            )

    def _contenido_como_jugar(self):
        return [
            ("1. Preparación y despliegue", self.fuente_texto, (25, 45, 65), 4),
            (
                "• Elige uno de los 5 escenarios disponibles y forma un equipo de 3 personajes.",
                self.fuente_pequena,
                (45, 55, 65),
                2,
            ),
            (
                "• En la fase de despliegue coloca a tus personajes en casillas libres de la mitad izquierda del mapa; la IA se ubicará en la mitad derecha.",
                self.fuente_pequena,
                (45, 55, 65),
                8,
            ),
            ("2. Turnos, velocidad y energía", self.fuente_texto, (25, 45, 65), 4),
            (
                "• El orden de turnos se decide de mayor a menor Velocidad. En empates entre equipos se lanza una moneda al aire y se alterna prioridad si vuelven a empatar.",
                self.fuente_pequena,
                (45, 55, 65),
                2,
            ),
            (
                "• Cada turno regenera +25 de Energía (hasta 100). Usar movimientos consume su coste de Energía.",
                self.fuente_pequena,
                (45, 55, 65),
                8,
            ),
            ("3. Fases del turno", self.fuente_texto, (25, 45, 65), 4),
            (
                "• Mover: haz clic en una casilla iluminada para desplazarte dentro de tu alcance de movimiento.",
                self.fuente_pequena,
                (45, 55, 65),
                2,
            ),
            (
                "• Elegir ataque: selecciona un movimiento y haz clic en una casilla válida (se muestra el área de impacto). Puedes cancelar el movimiento o pasar turno.",
                self.fuente_pequena,
                (45, 55, 65),
                8,
            ),
            ("4. Cálculo de daño y derrumbe del escenario", self.fuente_texto, (25, 45, 65), 4),
            (
                "• Daño = (Ataque del atacante + Daño del movimiento) - (Defensa + Bonificaciones del defensor). Si la defensa supera al ataque, el daño es 0 y si el atacante está en rango del defensor puede sufrir contraataque.",
                self.fuente_pequena,
                (45, 55, 65),
                2,
            ),
            (
                "• A partir de la vuelta 8, el anillo exterior se avisa en rojo y se derrumba en la siguiente vuelta (los personajes en casillas caídas mueren) hasta quedar un tablero de 5x5.",
                self.fuente_pequena,
                (45, 55, 65),
                8,
            ),
        ]

    def _contenido_personajes(self):
        lineas = [
            (
                "Estadísticas: PS (Vida), DEF (Defensa), ATQ (Ataque), RANGO (Alcance base), VEL (Velocidad de casillas), EN (Energía).",
                self.fuente_pequena,
                (35, 85, 120),
                8,
            )
        ]
        for categoria in CATEGORIAS:
            lineas.append((f"=== {categoria} ===", self.fuente_texto, (25, 45, 65), 4))
            for nombre, datos in PERSONAJES.items():
                if datos["categoria"] != categoria:
                    continue
                lineas.append((f"• {nombre}", self.fuente_pequena, (20, 35, 50), 1))
                lineas.append((
                    f"  PS: {datos['p_vida']} | DEF: {datos['p_defensa']} | ATQ: {datos['p_ataque']} | Rango: {datos['p_rango']} | Vel: {datos['p_velocidad']} | EN: {datos['p_energia']}",
                    self.fuente_mini,
                    (65, 75, 85),
                    1,
                ))
                personaje_obj = self._personajes_muestra[nombre]
                resumen_movs = ", ".join(
                    f"{m.nombre} ({m.coste_energia} EN, {m.tipo.value})"
                    for m in personaje_obj.movimientos
                )
                lineas.append((
                    f"  Ataques: {resumen_movs}",
                    self.fuente_mini,
                    (40, 110, 75),
                    6,
                ))
        return lineas

    def _contenido_obstaculos(self):
        lineas = [
            (
                "Obstáculos presentes en los escenarios y cómo interactúan con el combate:",
                self.fuente_pequena,
                (35, 85, 120),
                8,
            )
        ]
        for tipo, plantilla in TIPOS_OBSTACULO.items():
            titulo, desc = DESCRIPCIONES_OBSTACULOS.get(
                tipo, (tipo.capitalize(), f"Daño: {plantilla['dano']}")
            )
            estado_str = (
                "Transitable (se activa al pisar)"
                if plantilla.get("es_trampa")
                else ("Destructible" if plantilla["destructible"] else "Bloquea paso / Indestructible")
            )
            lineas.append((f"• {titulo} — {estado_str}", self.fuente_pequena, (25, 45, 65), 2))
            lineas.append((f"  {desc}", self.fuente_mini, (60, 70, 80), 7))
        return lineas

    def _contenido_ataques(self):
        lineas = [
            ("Ataques por personaje", self.fuente_texto, (25, 45, 65), 4)
        ]
        for nombre, personaje_obj in self._personajes_muestra.items():
            lineas.append((f"▸ {nombre}:", self.fuente_pequena, (30, 85, 120), 2))
            for mov in personaje_obj.movimientos:
                rango_txt = mov.rango_override if mov.rango_override is not None else personaje_obj.p_rango
                valor_txt = f"Cura {mov.dano} PS" if mov.es_curacion else f"Daño base +{mov.dano}"
                diag_txt = "Sí" if mov.permite_diagonal else "No"
                lineas.append((
                    f"  - {mov.nombre} [{mov.tipo.value}]: {valor_txt} | Coste {mov.coste_energia} EN | Área {mov.casillas_afectadas[0]}x{mov.casillas_afectadas[1]} | Rango {rango_txt} | Diag: {diag_txt} | Efecto: {mov.efecto.value}",
                    self.fuente_mini,
                    (45, 55, 65),
                    3,
                ))

        lineas.append(("", self.fuente_mini, (0, 0, 0), 6))
        lineas.append(("Estados y efectos explicados", self.fuente_texto, (25, 45, 65), 4))
        for efecto, explicacion in DESCRIPCIONES_EFECTOS.items():
            if efecto == Efecto.NINGUNO:
                continue
            lineas.append((f"• {explicacion}", self.fuente_mini, (60, 70, 80), 4))
        return lineas

    def render(self):
        velo = pygame.Surface((self.ancho, self.alto), pygame.SRCALPHA)
        velo.fill((15, 25, 35, 175))
        self.ventana.blit(velo, (0, 0))

        pygame.draw.rect(self.ventana, (248, 250, 246), self.panel_rect, border_radius=14)
        pygame.draw.rect(self.ventana, (55, 80, 100), self.panel_rect, width=2, border_radius=14)

        titulo = self.fuente_titulo.render("GUÍA DEL JUEGO", True, (25, 45, 65))
        self.ventana.blit(titulo, (self.panel_rect.x + 20, self.panel_rect.y + 14))

        pygame.draw.rect(self.ventana, (185, 65, 65), self.boton_cerrar, border_radius=8)
        cerrar_txt = self.fuente_pequena.render("Cerrar", True, (255, 255, 255))
        self.ventana.blit(cerrar_txt, cerrar_txt.get_rect(center=self.boton_cerrar.center))

        for clave, etiqueta in self.SECCIONES:
            rect = self.rects_pestanas[clave]
            activa = clave == self.seccion_actual
            color_bg = (40, 140, 90) if activa else (225, 232, 238)
            color_fg = (255, 255, 255) if activa else (35, 50, 65)
            pygame.draw.rect(self.ventana, color_bg, rect, border_radius=8)
            pygame.draw.rect(self.ventana, (80, 105, 125), rect, width=1, border_radius=8)
            txt = self.fuente_pequena.render(etiqueta, True, color_fg)
            self.ventana.blit(txt, txt.get_rect(center=rect.center))

        area_contenido = pygame.Rect(
            self.panel_rect.x + 18,
            self.panel_rect.y + 102,
            self.panel_rect.width - 36,
            self.panel_rect.bottom - (self.panel_rect.y + 102) - 24,
        )
        pygame.draw.rect(self.ventana, (255, 255, 255), area_contenido, border_radius=10)
        pygame.draw.rect(self.ventana, (180, 192, 202), area_contenido, width=1, border_radius=10)

        if self.seccion_actual == "como_jugar":
            lineas = self._contenido_como_jugar()
        elif self.seccion_actual == "personajes":
            lineas = self._contenido_personajes()
        elif self.seccion_actual == "obstaculos":
            lineas = self._contenido_obstaculos()
        else:
            lineas = self._contenido_ataques()

        self._dibujar_bloque_texto(lineas, area_contenido)

        ayuda_scroll = self.fuente_mini.render(
            "Rueda del ratón o ↑/↓ para desplazarse  |  ESC para cerrar",
            True,
            (95, 105, 115),
        )
        self.ventana.blit(
            ayuda_scroll,
            (self.panel_rect.x + 22, self.panel_rect.bottom - 18),
        )