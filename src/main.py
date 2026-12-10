import sys
from pathlib import Path
import pygame

from CatalogoEscenarios import ESCENARIOS, crear_escenarios
from CatalogoPersonajes import (
    CATEGORIAS,
    PERSONAJES,
    personajes_por_categoria,
)
from FinPartida import FinPartida
from GestorCombate import GestorCombate
from InicioPartida import InicioPartida


COLORES_CATEGORIA = {
    "Tanque": (52, 101, 164),
    "Support": (76, 153, 84),
    "Daño (melee)": (190, 60, 60),
    "Daño (distancia)": (140, 80, 170),
}

CATEGORIAS_CORTAS = {
    "Daño (melee)": "Melee",
    "Daño (distancia)": "Dist.",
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

DIR_RECURSOS = Path(__file__).resolve().parent / "recursos"
DIR_FONDOS = DIR_RECURSOS / "fotos de fondo"

FONDOS_ESCENARIO = {
    "Callejón de South Street": "back_alley_background.jpeg",
    "Plaza Central": "plaza_background.jpeg",
    "Alcantarillas": "alcantarilla_background.jpeg",
    "Muelle": "muelle_background.jpeg",
    "Rascacielos": "rascacielos_background.jpeg",
}

ARCHIVOS_PERSONAJE = {
    "Dragón": ("dragon.png", "dragon_f.png"),
    "Paladín": ("paladin.png", "paladin_f.png"),
    "Guardián (BotW)": ("guardian.png", "guardian_f.png"),
    "Sacerdote": ("sacerdote.png", "sacerdote_f.png"),
    "Bardo": ("bardo.png", "bardo_f.png"),
    "Trampero": ("trampero.png", "trampero_f.png"),
    "Velocista": ("velocista.png", "velocista_f.png"),
    "Bárbaro": ("barbaro.png", "barbaro_f.png"),
    "Asesino": ("asesino.png", "asesino_f.png"),
    "Luchador": ("luchador.png", "luchador_f.png"),
    "Arquero": ("arquero.png", "arquero_f.png"),
    "Mago": ("mago.png", "mago_f.png"),
    "Ciborg": ("cyborg.png", "cyborg_f.png"),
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
        self.fuente_titulo_fin = pygame.font.SysFont(
            None, max(58, int(self.pantalla_alto * 0.085))
        )
        self.fuente_escenario_fin = pygame.font.SysFont(
            None, max(26, int(self.pantalla_alto * 0.042))
        )

        self.caras_personajes = {}
        self.sprites_personajes = {}
        self._cache_caras = {}
        self._cache_caras_grises = {}
        self._cache_sprites = {}
        self._cache_fondos = {}
        self.logo_titulo = None
        self._cargar_recursos_visuales()

        self.categorias = personajes_por_categoria()
        self.nombres_personajes = [
            nombre
            for categoria in CATEGORIAS
            for nombre in self.categorias[categoria]
        ]
        self.max_equipo = 3
        self.slots_equipo = [None] * self.max_equipo
        self.slot_activo = None
        self.personaje_resaltado = None
        self.indice_escenario = None
        self.mensaje = ""

        self.escenarios_preview = crear_escenarios()
        self.escenario = None

        self.inicio_partida = InicioPartida()
        self.fin_partida = None
        self.gestor_combate = None
        self.temporizador_ia = 0.0
        self.rects_casillas = {}
        self.rects_movimientos = []

        self.rects_escenarios = self._crear_rects_escenarios()
        self.rect_panel_equipo = self._crear_rect_panel_equipo()
        self.rects_personajes = self._crear_rects_personajes()
        self.rects_slots = self._crear_rects_slots()

        centro_x = self.pantalla_ancho // 2
        self.boton_iniciar_combate = Boton(
            self.ventana,
            "INICIAR COMBATE",
            self.rect_panel_equipo.centerx,
            self.rect_panel_equipo.bottom - 38,
            ancho=self.rect_panel_equipo.width - 24,
            alto=48,
        )
        self.boton_volver_escenarios = Boton(
            self.ventana,
            "Volver a escenarios",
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

    def _cargar_imagen(self, ruta):
        try:
            return pygame.image.load(str(ruta))
        except (pygame.error, OSError):
            return None

    def _recortar_transparente(self, superficie):
        rect = superficie.get_bounding_rect(min_alpha=1)
        if rect.width <= 0 or rect.height <= 0:
            return superficie
        if rect.size == superficie.get_size():
            return superficie
        return superficie.subsurface(rect).copy()

    def _escalar_ajustado(self, superficie, ancho_max, alto_max):
        ancho, alto = superficie.get_size()
        if ancho <= 0 or alto <= 0 or ancho_max <= 0 or alto_max <= 0:
            return superficie

        factor = min(ancho_max / ancho, alto_max / alto)
        nuevo_ancho = max(1, int(round(ancho * factor)))
        nuevo_alto = max(1, int(round(alto * factor)))
        if (nuevo_ancho, nuevo_alto) == (ancho, alto):
            return superficie
        return pygame.transform.smoothscale(
            superficie, (nuevo_ancho, nuevo_alto)
        )

    def _escalar_rellenando(self, superficie, ancho, alto):
        ancho_original, alto_original = superficie.get_size()
        if (
            ancho_original <= 0
            or alto_original <= 0
            or ancho <= 0
            or alto <= 0
        ):
            return superficie

        factor = max(ancho / ancho_original, alto / alto_original)
        nuevo_ancho = max(ancho, int(round(ancho_original * factor)))
        nuevo_alto = max(alto, int(round(alto_original * factor)))
        escalada = pygame.transform.smoothscale(
            superficie, (nuevo_ancho, nuevo_alto)
        )
        x = (nuevo_ancho - ancho) // 2
        y = (nuevo_alto - alto) // 2
        return escalada.subsurface((x, y, ancho, alto)).copy()

    def _fondo_escenario(self, nombre, ancho, alto):
        archivo = FONDOS_ESCENARIO.get(nombre)
        if archivo is None:
            return None

        clave = (archivo, ancho, alto)
        if clave not in self._cache_fondos:
            imagen = self._cargar_imagen(DIR_FONDOS / archivo)
            if imagen is None:
                self._cache_fondos[clave] = None
            else:
                imagen = imagen.convert()
                self._cache_fondos[clave] = self._escalar_rellenando(
                    imagen, ancho, alto
                )
        return self._cache_fondos[clave]

    def _blit_redondeado(self, superficie, rect, radio, superior_recta=False):
        recorte = pygame.Surface(rect.size, pygame.SRCALPHA)
        recorte.blit(superficie, (0, 0))

        mascara = pygame.Surface(rect.size, pygame.SRCALPHA)
        pygame.draw.rect(
            mascara,
            (255, 255, 255, 255),
            mascara.get_rect(),
            border_radius=radio,
        )
        if superior_recta:
            pygame.draw.rect(
                mascara, (255, 255, 255, 255), (0, 0, rect.width, radio)
            )
        recorte.blit(mascara, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        self.ventana.blit(recorte, rect)

    def _dibujar_franja_superior(self, rect, color, radio):
        pygame.draw.rect(self.ventana, color, rect, border_radius=radio)
        pygame.draw.rect(
            self.ventana,
            color,
            (rect.x, rect.bottom - radio, rect.width, radio),
        )

    def _dibujar_panel_claro(self, rect):
        panel = pygame.Surface(rect.size, pygame.SRCALPHA)
        pygame.draw.rect(
            panel, (250, 250, 245, 210), panel.get_rect(), border_radius=14
        )
        pygame.draw.rect(
            panel,
            (255, 255, 255, 120),
            panel.get_rect(),
            width=1,
            border_radius=14,
        )
        self.ventana.blit(panel, rect)

    def _dibujar_cabecera(self, titulo, info):
        centro_x = self.pantalla_ancho // 2
        rect_titulo = titulo.get_rect(center=(centro_x, 28))
        rect_info = info.get_rect(center=(centro_x, 62))
        fondo = rect_titulo.union(rect_info).inflate(40, 20)
        fondo.clamp_ip(self.ventana.get_rect().inflate(-16, -8))
        self._dibujar_panel_claro(fondo)
        self.ventana.blit(titulo, rect_titulo)
        self.ventana.blit(info, rect_info)

    def _cargar_recursos_visuales(self):
        for nombre, (_, archivo_cara) in ARCHIVOS_PERSONAJE.items():
            imagen = self._cargar_imagen(
                DIR_RECURSOS / "caras" / archivo_cara
            )
            if imagen is None:
                continue
            imagen = imagen.convert_alpha()
            imagen = self._recortar_transparente(imagen)
            self.caras_personajes[nombre] = self._escalar_ajustado(
                imagen, 256, 256
            )

        ruta_logo = DIR_RECURSOS / "titulo.jpeg"
        logo = self._cargar_imagen(ruta_logo)
        if logo is None:
            return

        logo = logo.convert()
        mascara = pygame.mask.from_threshold(
            logo, (255, 255, 255), (18, 18, 18, 255)
        )
        mascara.invert()
        rectangulos = mascara.get_bounding_rects()
        if rectangulos:
            contenido = max(rectangulos, key=lambda r: r.width * r.height)
            if contenido.width > 0 and contenido.height > 0:
                logo = logo.subsurface(contenido).copy()

        self.logo_titulo = self._escalar_ajustado(
            logo,
            int(self.pantalla_ancho * 0.68),
            int(self.pantalla_alto * 0.44),
        )

    def _cara_personaje(self, nombre, lado):
        clave = (nombre, lado)
        if clave not in self._cache_caras:
            cara = self.caras_personajes.get(nombre)
            if cara is None:
                self._cache_caras[clave] = None
            else:
                self._cache_caras[clave] = self._escalar_ajustado(
                    cara, lado, lado
                )
        return self._cache_caras[clave]

    def _cara_gris_personaje(self, nombre, lado):
        clave = (nombre, lado)
        if clave not in self._cache_caras_grises:
            cara = self._cara_personaje(nombre, lado)
            if cara is None:
                self._cache_caras_grises[clave] = None
            else:
                gris = pygame.transform.grayscale(cara)
                gris.fill(
                    (185, 185, 185, 255),
                    special_flags=pygame.BLEND_RGBA_MULT,
                )
                self._cache_caras_grises[clave] = gris
        return self._cache_caras_grises[clave]

    def _sprite_personaje(self, nombre, ancho_max, alto_max):
        clave = (nombre, ancho_max, alto_max)
        if clave not in self._cache_sprites:
            sprite = self.sprites_personajes.get(nombre)
            if sprite is None:
                archivos = ARCHIVOS_PERSONAJE.get(nombre)
                if archivos is None:
                    self._cache_sprites[clave] = None
                    return None

                imagen = self._cargar_imagen(DIR_RECURSOS / archivos[0])
                if imagen is None:
                    self._cache_sprites[clave] = None
                    return None

                imagen = imagen.convert_alpha()
                imagen = self._recortar_transparente(imagen)
                sprite = self._escalar_ajustado(imagen, 512, 512)
                self.sprites_personajes[nombre] = sprite

            self._cache_sprites[clave] = self._escalar_ajustado(
                sprite, ancho_max, alto_max
            )
        return self._cache_sprites[clave]

    def _aspecto_sprite_personaje(self, nombre):
        sprite = self._sprite_personaje(nombre, 512, 512)
        if sprite is None:
            return 1.0
        ancho, alto = sprite.get_size()
        return ancho / alto if alto else 1.0

    def _texto_ajustado(self, texto, fuente, color, ancho_max):
        if fuente.size(texto)[0] <= ancho_max:
            return fuente.render(texto, True, color)

        recortado = texto
        while recortado and fuente.size(recortado + "…")[0] > ancho_max:
            recortado = recortado[:-1]
        if not recortado:
            recortado = "…"
        return fuente.render(recortado + "…", True, color)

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
                if self.estado == "inicio":
                    self._entrar_seleccion_escenario()
                    continue
                if event.button != 1:
                    continue

                pos = event.pos

                if self.estado == "escoger_escenario":
                    for indice, rect in enumerate(self.rects_escenarios):
                        if rect.collidepoint(pos):
                            self.indice_escenario = indice
                            self.estado = "escoger_equipo"
                            self.slot_activo = None
                            self.personaje_resaltado = None
                            self.mensaje = ""
                            break

                elif self.estado == "escoger_equipo":
                    if (
                        self._equipo_completo()
                        and self.boton_iniciar_combate.pulsado(pos)
                    ):
                        self._iniciar_partida()
                        continue

                    indice_slot = self._slot_en_pos(pos)
                    if indice_slot is not None:
                        self._seleccionar_slot(indice_slot)
                        continue

                    nombre = self._personaje_en_pos(pos)
                    if nombre is not None:
                        self._seleccionar_personaje(nombre)

                elif self.estado == "colocacion":
                    self._gestionar_clic_colocacion(pos)

                elif self.estado == "jugando":
                    self._gestionar_clic_combate(pos)

                elif self.estado == "fin_partida":
                    if self.boton_volver_escenarios.pulsado(pos):
                        self._volver_a_escenarios()

            elif event.type == pygame.MOUSEMOTION:
                if self.estado == "escoger_equipo":
                    self._actualizar_resaltado(event.pos)

            elif event.type == pygame.KEYDOWN:
                if self.estado == "inicio":
                    self._entrar_seleccion_escenario()
                elif event.key == pygame.K_ESCAPE:
                    if self.estado == "escoger_escenario":
                        self.estado = "inicio"
                    elif self.estado == "escoger_equipo":
                        self._entrar_seleccion_escenario()
                    elif self.estado in ("jugando", "colocacion", "fin_partida"):
                        self._volver_a_escenarios()
                elif self.estado == "escoger_equipo" and event.key in (
                    pygame.K_RETURN,
                    pygame.K_KP_ENTER,
                ):
                    if self._equipo_completo():
                        self._iniciar_partida()

    def actualizaciones(self, dt):
        if self.estado != "jugando" or self.gestor_combate is None:
            return

        if self.fin_partida is not None and self.fin_partida.partida_terminada:
            self.activo = False
            self.estado = "fin_partida"
            return

        if not self.gestor_combate.es_turno_jugador():
            self.temporizador_ia += dt
            if self.temporizador_ia >= 0.75:
                self.temporizador_ia = 0.0
                self.gestor_combate.ejecutar_turno_ia()
                if self.fin_partida.partida_terminada:
                    self.activo = False
                    self.estado = "fin_partida"

    def _entrar_seleccion_escenario(self):
        self.estado = "escoger_escenario"
        self.indice_escenario = None
        self.slot_activo = None
        self.personaje_resaltado = None
        self.mensaje = ""

    def _equipo_completo(self):
        return (
            all(nombre is not None for nombre in self.slots_equipo)
            and len(set(self.slots_equipo)) == self.max_equipo
        )

    def _indice_en_equipo(self, nombre):
        for indice, elegido in enumerate(self.slots_equipo):
            if elegido == nombre:
                return indice
        return None

    def _slot_en_pos(self, pos):
        for indice, rect in enumerate(self.rects_slots):
            if rect.collidepoint(pos):
                return indice
        return None

    def _personaje_en_pos(self, pos):
        for nombre, rect in self.rects_personajes.items():
            if rect.collidepoint(pos):
                return nombre
        return None

    def _actualizar_resaltado(self, pos):
        nombre = self._personaje_en_pos(pos)
        if nombre is not None:
            self.personaje_resaltado = nombre
            return

        indice_slot = self._slot_en_pos(pos)
        if indice_slot is not None:
            self.personaje_resaltado = self.slots_equipo[indice_slot]
            return

        self.personaje_resaltado = None

    def _seleccionar_slot(self, indice):
        nombre = self.slots_equipo[indice]
        if nombre is None:
            self.slot_activo = None
            self.personaje_resaltado = None
            self.mensaje = "Ese puesto está vacío. Elige un personaje."
            return

        self.personaje_resaltado = nombre
        if self.slot_activo == indice:
            self.slot_activo = None
            self.mensaje = ""
            return

        self.slot_activo = indice
        self.mensaje = f"Selecciona el personaje que reemplazará a {nombre}."

    def _seleccionar_personaje(self, nombre):
        self.personaje_resaltado = nombre
        indice_existente = self._indice_en_equipo(nombre)

        if self.slot_activo is not None:
            if indice_existente == self.slot_activo:
                self.slot_activo = None
                self.mensaje = ""
                return

            if indice_existente is not None:
                self.slot_activo = indice_existente
                self.mensaje = f"Selecciona el personaje que reemplazará a {nombre}."
                return

            anterior = self.slots_equipo[self.slot_activo]
            self.slots_equipo[self.slot_activo] = nombre
            self.slot_activo = None
            self.mensaje = f"{nombre} reemplaza a {anterior}."
            return

        if indice_existente is not None:
            self.slot_activo = indice_existente
            self.mensaje = f"Selecciona el personaje que reemplazará a {nombre}."
            return

        if None in self.slots_equipo:
            indice = self.slots_equipo.index(None)
            self.slots_equipo[indice] = nombre
            if self._equipo_completo():
                self.mensaje = "Equipo completo. Pulsa INICIAR COMBATE."
            else:
                self.mensaje = ""
            return

        self.mensaje = (
            "El equipo está completo. Selecciona primero un personaje "
            "del equipo para reemplazarlo."
        )

    def _reiniciar_seleccion_equipo(self):
        self.slots_equipo = [None] * self.max_equipo
        self.slot_activo = None
        self.personaje_resaltado = None
        self.mensaje = ""

    def _volver_a_escenarios(self):
        self.activo = False
        self.estado = "escoger_escenario"
        self.escenario = None
        self.gestor_combate = None
        self.fin_partida = None
        self.inicio_partida = InicioPartida()
        self.rects_casillas = {}
        self.rects_movimientos = []
        self.temporizador_ia = 0.0
        self.indice_escenario = None
        self._reiniciar_seleccion_equipo()

    def _iniciar_partida(self):
        if self.indice_escenario is None:
            self.mensaje = "Selecciona un escenario para iniciar el combate."
            self.estado = "escoger_escenario"
            return

        if not self._equipo_completo():
            self.mensaje = "Selecciona 3 personajes para iniciar el combate."
            return

        nombres = list(self.slots_equipo)
        self.inicio_partida = InicioPartida()
        self.inicio_partida.preparar_colocacion(
            self.indice_escenario, nombres
        )
        self.escenario = self.inicio_partida.escenario
        self.fin_partida = None
        self.gestor_combate = None
        self.rects_casillas = {}
        self.rects_movimientos = []
        self.temporizador_ia = 0.0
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
                    self.activo = False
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

    def _crear_rect_panel_equipo(self):
        margen = 20
        ancho_panel = 232
        alto_barra = 72
        barra_y = self.pantalla_alto - alto_barra - 14
        return pygame.Rect(
            self.pantalla_ancho - margen - ancho_panel,
            105,
            ancho_panel,
            barra_y - 105 - 12,
        )

    def _crear_rects_personajes(self):
        columnas = 5
        filas = 3
        espacio = 8
        x0 = 20
        y0 = 108
        ancho_disponible = self.rect_panel_equipo.x - x0 - 16
        alto_disponible = self.rect_panel_equipo.bottom - y0

        ancho = max(80, (ancho_disponible - espacio * (columnas - 1)) // columnas)
        alto = max(60, (alto_disponible - espacio * (filas - 1)) // filas)
        total_ancho = columnas * ancho + espacio * (columnas - 1)
        total_alto = filas * alto + espacio * (filas - 1)
        x0 += max(0, (ancho_disponible - total_ancho) // 2)
        y0 += max(0, (alto_disponible - total_alto) // 2)

        rects = {}
        for indice, nombre in enumerate(self.nombres_personajes):
            columna = indice % columnas
            fila = indice // columnas
            rects[nombre] = pygame.Rect(
                x0 + columna * (ancho + espacio),
                y0 + fila * (alto + espacio),
                ancho,
                alto,
            )

        return rects

    def _crear_rects_slots(self):
        panel = self.rect_panel_equipo
        espacio = 10
        alto_slot = max(54, (panel.height - 148) // self.max_equipo)
        y0 = panel.y + 58
        return [
            pygame.Rect(
                panel.x + 12,
                y0 + indice * (alto_slot + espacio),
                panel.width - 24,
                alto_slot,
            )
            for indice in range(self.max_equipo)
        ]

    def _rect_barra_inferior(self):
        return pygame.Rect(
            20,
            self.pantalla_alto - 72 - 14,
            self.pantalla_ancho - 40,
            72,
        )

    def _dibujar_inicio(self):
        centro_x = self.pantalla_ancho // 2
        aviso = self.fuente_aviso.render(
            "Pulsa cualquier botón para jugar",
            True,
            (40, 40, 40),
        )

        if self.logo_titulo is not None:
            tarjeta = self.logo_titulo.get_rect()
            tarjeta.inflate_ip(56, 44)
            tarjeta.center = (centro_x, int(self.pantalla_alto * 0.40))
            if tarjeta.top < 18:
                tarjeta.top = 18

            sombra = tarjeta.move(0, 7)
            pygame.draw.rect(
                self.ventana, (110, 165, 175), sombra, border_radius=20
            )
            pygame.draw.rect(
                self.ventana, (255, 255, 255), tarjeta, border_radius=20
            )
            pygame.draw.rect(
                self.ventana,
                (215, 225, 230),
                tarjeta,
                width=2,
                border_radius=20,
            )
            self.ventana.blit(
                self.logo_titulo,
                self.logo_titulo.get_rect(center=tarjeta.center),
            )
            aviso_y = min(
                tarjeta.bottom + 52, self.pantalla_alto - 28
            )
        else:
            titulo = self.fuente_titulo.render(
                "South Street Tactics", True, (25, 45, 65)
            )
            self.ventana.blit(
                titulo,
                titulo.get_rect(
                    center=(centro_x, self.pantalla_alto // 2 - 35)
                ),
            )
            aviso_y = self.pantalla_alto // 2 + 25

        self.ventana.blit(
            aviso,
            aviso.get_rect(center=(centro_x, aviso_y)),
        )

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

        raton = pygame.mouse.get_pos()
        for indice, rect in enumerate(self.rects_escenarios):
            datos = ESCENARIOS[indice]
            seleccionado = indice == self.indice_escenario
            resaltado = rect.collidepoint(raton)
            if seleccionado:
                color_fondo = (235, 245, 230)
            elif resaltado:
                color_fondo = (240, 250, 245)
            else:
                color_fondo = (245, 246, 240)

            if seleccionado:
                color_borde = (40, 140, 90)
            elif resaltado:
                color_borde = (70, 155, 115)
            else:
                color_borde = (90, 100, 90)

            pygame.draw.rect(self.ventana, color_fondo, rect, border_radius=10)

            alto_franja = self.fuente_pequena.get_height() + 18
            franja = pygame.Rect(rect.x, rect.y, rect.width, alto_franja)
            area_foto = pygame.Rect(
                rect.x,
                rect.y + alto_franja,
                rect.width,
                rect.height - alto_franja,
            )
            foto = self._fondo_escenario(
                datos["nombre"], area_foto.width, area_foto.height
            )
            if foto is not None:
                self._blit_redondeado(
                    foto, area_foto, 10, superior_recta=True
                )
            else:
                pygame.draw.rect(self.ventana, (205, 212, 200), area_foto)

            self._dibujar_franja_superior(franja, (255, 255, 255), 10)

            nombre = self.fuente_pequena.render(
                datos["nombre_corto"], True, (25, 45, 65)
            )
            self.ventana.blit(nombre, nombre.get_rect(center=franja.center))

            preview = self.escenarios_preview[indice]
            mini_rect = pygame.Rect(
                rect.x + 12,
                franja.bottom + 6,
                rect.width - 24,
                rect.height - alto_franja - 18,
            )
            self._dibujar_miniatura(mini_rect, preview)

            pygame.draw.rect(
                self.ventana,
                color_borde,
                rect,
                width=4 if seleccionado else (3 if resaltado else 1),
                border_radius=10,
            )

        aviso = self.fuente_pequena.render(
            "Haz clic en un escenario para continuar  |  ESC: volver al inicio",
            True,
            (60, 60, 60),
        )
        self.ventana.blit(
            aviso,
            aviso.get_rect(center=(centro_x, self.pantalla_alto - 24)),
        )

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
        raton = pygame.mouse.get_pos()

        titulo = self.fuente_titulo.render("ESCOGER EQUIPO", True, (25, 45, 65))
        self.ventana.blit(titulo, titulo.get_rect(center=(centro_x, 32)))

        if self.indice_escenario is not None:
            datos_escenario = ESCENARIOS[self.indice_escenario]
            escenario_txt = self.fuente_pequena.render(
                f"Escenario: {datos_escenario['nombre']} "
                f"({datos_escenario['tamano'][0]}x{datos_escenario['tamano'][1]})",
                True,
                (50, 70, 85),
            )
            self.ventana.blit(
                escenario_txt,
                escenario_txt.get_rect(center=(centro_x, 64)),
            )

        texto_ayuda = self.mensaje or (
            f"Elige {self.max_equipo} personajes. Para cambiar uno, selecciona "
            "su puesto y luego elige el reemplazo."
        )
        color_ayuda = (180, 40, 40) if self.mensaje else (60, 60, 60)
        if self.mensaje and (
            self.mensaje.startswith("Equipo completo")
            or "reemplaza a" in self.mensaje
        ):
            color_ayuda = (30, 120, 60)
        ayuda = self.fuente_pequena.render(texto_ayuda, True, color_ayuda)
        self.ventana.blit(ayuda, ayuda.get_rect(center=(centro_x, 90)))

        for nombre in self.nombres_personajes:
            rect = self.rects_personajes[nombre]
            datos = PERSONAJES[nombre]
            categoria = datos["categoria"]
            color_categoria = COLORES_CATEGORIA[categoria]

            indice_equipo = self._indice_en_equipo(nombre)
            seleccionado = indice_equipo is not None
            es_activo = seleccionado and self.slot_activo == indice_equipo
            resaltado = nombre == self.personaje_resaltado or rect.collidepoint(raton)

            if es_activo:
                color_fondo = (255, 235, 220)
                color_borde = (210, 100, 35)
                grosor_borde = 4
            elif seleccionado:
                color_fondo = (228, 244, 232)
                color_borde = (40, 140, 90)
                grosor_borde = 3
            elif resaltado:
                color_fondo = (235, 246, 252)
                color_borde = color_categoria
                grosor_borde = 3
            else:
                color_fondo = (247, 248, 242)
                color_borde = (100, 110, 100)
                grosor_borde = 1

            pygame.draw.rect(self.ventana, color_fondo, rect, border_radius=8)
            pygame.draw.rect(
                self.ventana,
                color_borde,
                rect,
                width=grosor_borde,
                border_radius=8,
            )
            pygame.draw.rect(
                self.ventana,
                color_categoria,
                (rect.x + 1, rect.y + 10, 6, rect.height - 20),
                border_radius=3,
            )

            es_ancha = rect.width >= 230
            if es_ancha:
                lado_cara = max(
                    60,
                    min(rect.height - 36, int(rect.width * 0.42)),
                )
                cara_box = pygame.Rect(
                    rect.x + 12,
                    rect.y + (rect.height - lado_cara) // 2,
                    lado_cara,
                    lado_cara,
                )
                texto_x = cara_box.right + 16
                ancho_texto = rect.right - 12 - texto_x
                if seleccionado:
                    ancho_texto -= 28
                fuente_nombre = self.fuente_texto
                if fuente_nombre.size(nombre)[0] > ancho_texto:
                    fuente_nombre = self.fuente_pequena
                if fuente_nombre.size(nombre)[0] > ancho_texto:
                    fuente_nombre = self.fuente_mini
                nombre_y = rect.y + 18
                categoria_pos = (texto_x, rect.y + 52)
                stats_x = texto_x
                stats_ancho = ancho_texto
                stats_y1 = rect.y + rect.height // 2 + 8
                stats_y2 = stats_y1 + 26
                mostrar_stats = True
            else:
                lado_cara = max(
                    28,
                    min(72, rect.height - 68, rect.width - 24),
                )
                cara_box = pygame.Rect(
                    rect.x + 8,
                    rect.y + 29,
                    lado_cara,
                    lado_cara,
                )
                texto_x = rect.x + 14
                ancho_texto = rect.width - 22
                if seleccionado:
                    ancho_texto -= 28
                fuente_nombre = self.fuente_pequena
                if fuente_nombre.size(nombre)[0] > ancho_texto:
                    fuente_nombre = self.fuente_mini
                nombre_y = rect.y + 5
                categoria_pos = (cara_box.right + 8, rect.y + 32)
                stats_x = rect.x + 10
                stats_ancho = rect.width - 20
                stats_y1 = rect.bottom - 34
                stats_y2 = rect.bottom - 18
                mostrar_stats = rect.height >= 92

            nombre_txt = self._texto_ajustado(
                nombre,
                fuente_nombre,
                (25, 45, 65),
                ancho_texto,
            )
            self.ventana.blit(nombre_txt, (texto_x, nombre_y))

            pygame.draw.rect(
                self.ventana, (252, 253, 250), cara_box, border_radius=8
            )
            pygame.draw.rect(
                self.ventana,
                color_categoria,
                cara_box,
                width=1,
                border_radius=8,
            )
            cara = self._cara_personaje(nombre, lado_cara - 6)
            if cara is not None:
                self.ventana.blit(
                    cara, cara.get_rect(center=cara_box.center)
                )
            else:
                pygame.draw.circle(
                    self.ventana,
                    color_categoria,
                    cara_box.center,
                    max(8, lado_cara // 3),
                )
                inicial = self.fuente_pequena.render(
                    nombre[0].upper(), True, (255, 255, 255)
                )
                self.ventana.blit(
                    inicial, inicial.get_rect(center=cara_box.center)
                )

            categoria_x, categoria_y = categoria_pos
            if es_ancha:
                categoria_ancho = ancho_texto
            else:
                categoria_ancho = rect.right - 8 - categoria_x
            if categoria_ancho > 20:
                categoria_txt = self._texto_ajustado(
                    CATEGORIAS_CORTAS.get(categoria, categoria),
                    self.fuente_mini,
                    color_categoria,
                    categoria_ancho,
                )
                self.ventana.blit(
                    categoria_txt, (categoria_x, categoria_y)
                )

            if mostrar_stats:
                stats_1 = self._texto_ajustado(
                    f"V{datos['p_vida']}  D{datos['p_defensa']}",
                    self.fuente_mini,
                    (60, 60, 60),
                    stats_ancho,
                )
                stats_2 = self._texto_ajustado(
                    f"A{datos['p_ataque']}  R{datos['p_rango']}  "
                    f"Vel{datos['p_velocidad']}",
                    self.fuente_mini,
                    (60, 60, 60),
                    stats_ancho,
                )
                self.ventana.blit(stats_1, (stats_x, stats_y1))
                self.ventana.blit(stats_2, (stats_x, stats_y2))

            if seleccionado:
                color_badge = (210, 100, 35) if es_activo else (40, 140, 90)
                pygame.draw.circle(
                    self.ventana,
                    color_badge,
                    (rect.right - 16, rect.y + 16),
                    12,
                )
                badge = self.fuente_mini.render(
                    str(indice_equipo + 1), True, (255, 255, 255)
                )
                self.ventana.blit(
                    badge,
                    badge.get_rect(center=(rect.right - 16, rect.y + 16)),
                )

        # Barra inferior con el personaje resaltado
        barra = self._rect_barra_inferior()
        pygame.draw.rect(self.ventana, (242, 247, 250), barra, border_radius=10)
        pygame.draw.rect(
            self.ventana, (80, 100, 115), barra, width=2, border_radius=10
        )

        if self.personaje_resaltado is not None:
            datos = PERSONAJES[self.personaje_resaltado]
            categoria = datos["categoria"]
            color_categoria = COLORES_CATEGORIA[categoria]
            pygame.draw.rect(
                self.ventana,
                color_categoria,
                (barra.x + 10, barra.y + 10, 8, barra.height - 20),
                border_radius=4,
            )

            lado_cara = min(56, barra.height - 12)
            cara_box = pygame.Rect(
                barra.x + 26,
                barra.y + (barra.height - lado_cara) // 2,
                lado_cara,
                lado_cara,
            )
            pygame.draw.rect(
                self.ventana, (252, 253, 250), cara_box, border_radius=9
            )
            pygame.draw.rect(
                self.ventana,
                color_categoria,
                cara_box,
                width=2,
                border_radius=9,
            )
            cara = self._cara_personaje(
                self.personaje_resaltado, lado_cara - 8
            )
            if cara is not None:
                self.ventana.blit(
                    cara, cara.get_rect(center=cara_box.center)
                )
            else:
                pygame.draw.circle(
                    self.ventana,
                    color_categoria,
                    cara_box.center,
                    max(8, lado_cara // 3),
                )

            texto_x = cara_box.right + 12
            nombre_txt = self.fuente_aviso.render(
                self.personaje_resaltado, True, (25, 45, 65)
            )
            self.ventana.blit(nombre_txt, (texto_x, barra.y + 7))

            indice_equipo = self._indice_en_equipo(self.personaje_resaltado)
            if indice_equipo is not None:
                puesto_txt = f"Puesto {indice_equipo + 1}"
                if indice_equipo == 0:
                    puesto_txt += " | Líder"
            else:
                puesto_txt = "Sin seleccionar"
            categoria_txt = self.fuente_pequena.render(
                f"{categoria}  |  {puesto_txt}",
                True,
                color_categoria,
            )
            self.ventana.blit(categoria_txt, (texto_x, barra.y + 38))

            stats_txt = self.fuente_mini.render(
                f"Vida {datos['p_vida']}  Defensa {datos['p_defensa']}  "
                f"Ataque {datos['p_ataque']}  Rango {datos['p_rango']}  "
                f"Velocidad {datos['p_velocidad']}",
                True,
                (60, 60, 60),
            )
            self.ventana.blit(stats_txt, (texto_x, barra.y + 54))
        else:
            ayuda_barra = self.fuente_pequena.render(
                "Pasa el cursor sobre un personaje para ver su nombre y estadísticas.",
                True,
                (80, 90, 100),
            )
            self.ventana.blit(
                ayuda_barra,
                ayuda_barra.get_rect(center=(barra.centerx, barra.centery)),
            )

        esc_txt = self.fuente_mini.render(
            "ESC: volver a escenarios", True, (90, 100, 110)
        )
        self.ventana.blit(
            esc_txt,
            esc_txt.get_rect(
                bottomright=(barra.right - 12, barra.bottom - 8)
            ),
        )

        # Panel derecho con los 3 puestos y el botón de inicio
        panel = self.rect_panel_equipo
        pygame.draw.rect(self.ventana, (242, 247, 250), panel, border_radius=10)
        pygame.draw.rect(
            self.ventana, (80, 100, 115), panel, width=2, border_radius=10
        )

        titulo_panel = self.fuente_texto.render("TU EQUIPO", True, (25, 45, 65))
        self.ventana.blit(titulo_panel, (panel.x + 14, panel.y + 12))

        seleccionados = sum(1 for nombre in self.slots_equipo if nombre is not None)
        estado_panel = self.fuente_mini.render(
            f"{seleccionados}/{self.max_equipo} seleccionados",
            True,
            (60, 70, 80),
        )
        self.ventana.blit(estado_panel, (panel.x + 14, panel.y + 36))

        for indice, rect in enumerate(self.rects_slots):
            nombre = self.slots_equipo[indice]
            activo = self.slot_activo == indice
            resaltado_slot = rect.collidepoint(raton)

            if nombre is None:
                color_fondo = (232, 236, 240)
                color_borde = (170, 180, 190)
                color_texto = (115, 125, 135)
                texto_nombre = "Vacío"
                texto_categoria = "Elige un personaje"
            else:
                datos = PERSONAJES[nombre]
                color_categoria = COLORES_CATEGORIA[datos["categoria"]]
                if activo:
                    color_fondo = (255, 235, 220)
                    color_borde = (210, 100, 35)
                else:
                    color_fondo = (228, 244, 232) if resaltado_slot else (238, 246, 240)
                    color_borde = color_categoria
                color_texto = (25, 45, 65)
                texto_nombre = nombre
                texto_categoria = CATEGORIAS_CORTAS.get(
                    datos["categoria"], datos["categoria"]
                )

            pygame.draw.rect(self.ventana, color_fondo, rect, border_radius=8)
            pygame.draw.rect(
                self.ventana,
                color_borde,
                rect,
                width=3 if activo else 1,
                border_radius=8,
            )

            texto_x = rect.x + 42
            if nombre is not None:
                lado_cara = max(
                    40,
                    min(84, rect.height - 18, rect.width - 110),
                )
                cara_box = pygame.Rect(
                    rect.x + 10,
                    rect.centery - lado_cara // 2,
                    lado_cara,
                    lado_cara,
                )
                pygame.draw.rect(
                    self.ventana,
                    (252, 253, 250),
                    cara_box,
                    border_radius=8,
                )
                pygame.draw.rect(
                    self.ventana,
                    color_borde,
                    cara_box,
                    width=1,
                    border_radius=8,
                )
                cara = self._cara_personaje(nombre, lado_cara - 8)
                if cara is not None:
                    self.ventana.blit(
                        cara, cara.get_rect(center=cara_box.center)
                    )

                pygame.draw.circle(
                    self.ventana,
                    color_borde,
                    (cara_box.x + 8, cara_box.y + 8),
                    11,
                )
                numero = self.fuente_mini.render(
                    str(indice + 1), True, (255, 255, 255)
                )
                self.ventana.blit(
                    numero,
                    numero.get_rect(
                        center=(cara_box.x + 8, cara_box.y + 8)
                    ),
                )
                texto_x = cara_box.right + 10
            else:
                pygame.draw.circle(
                    self.ventana,
                    color_borde,
                    (rect.x + 20, rect.centery),
                    13,
                )
                numero = self.fuente_mini.render(
                    str(indice + 1), True, (255, 255, 255)
                )
                self.ventana.blit(
                    numero,
                    numero.get_rect(center=(rect.x + 20, rect.centery)),
                )

            ancho_nombre = rect.right - 8 - texto_x
            if indice == 0 and nombre is not None:
                ancho_nombre -= 36
            fuente_slot = self.fuente_pequena
            if fuente_slot.size(texto_nombre)[0] > ancho_nombre:
                fuente_slot = self.fuente_mini
            nombre_txt = self._texto_ajustado(
                texto_nombre, fuente_slot, color_texto, ancho_nombre
            )
            self.ventana.blit(
                nombre_txt, (texto_x, rect.centery - 24)
            )

            categoria_txt = self._texto_ajustado(
                texto_categoria,
                self.fuente_mini,
                color_borde if nombre else (130, 140, 150),
                rect.right - 8 - texto_x,
            )
            self.ventana.blit(
                categoria_txt, (texto_x, rect.centery + 4)
            )

            if indice == 0 and nombre is not None:
                lider_txt = self.fuente_mini.render("LÍDER", True, (210, 140, 30))
                self.ventana.blit(
                    lider_txt,
                    lider_txt.get_rect(
                        topright=(rect.right - 8, rect.y + 8)
                    ),
                )

        if self._equipo_completo():
            self.boton_iniciar_combate.render_boton()
        else:
            faltan = self.max_equipo - seleccionados
            aviso_panel = self.fuente_pequena.render(
                f"Elige {faltan} personaje{'s' if faltan != 1 else ''} más",
                True,
                (90, 100, 110),
            )
            self.ventana.blit(
                aviso_panel,
                aviso_panel.get_rect(
                    center=(panel.centerx, panel.bottom - 38)
                ),
            )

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

            if casilla.aviso_caida:
                pygame.draw.rect(self.ventana, (220, 45, 45), rect, width=3)
            else:
                pygame.draw.rect(self.ventana, (90, 100, 90), rect, width=1)

            if casilla.obstaculo is not None:
                color_obstaculo = COLORES_OBSTACULO.get(
                    casilla.obstaculo.tipo, (105, 105, 105)
                )
                if casilla.obstaculo.es_trampa:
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
                escala = p.factor_tamano

                color_aro = (
                    (255, 215, 0)
                    if p is activo
                    else (
                        (30, 90, 210)
                        if p.equipo is self.inicio_partida.equipo_jugador
                        else (210, 45, 45)
                    )
                )

                base = pygame.Rect(
                    0,
                    0,
                    max(10, int(rect.width * 0.62)),
                    max(4, int(rect.height * 0.13)),
                )
                base.midbottom = (
                    rect.centerx,
                    rect.bottom - max(2, rect.height // 12),
                )
                pygame.draw.ellipse(
                    self.ventana, color_aro, base.inflate(6, 4)
                )
                pygame.draw.ellipse(
                    self.ventana, (25, 35, 45), base, width=1
                )

                sprite = self._sprite_personaje(
                    p.nombre,
                    max(8, rect.width - 6),
                    max(8, int(rect.height * 0.84 * escala)),
                )
                if sprite is not None:
                    sprite_rect = sprite.get_rect(
                        midbottom=(rect.centerx, base.bottom)
                    )
                    self.ventana.blit(sprite, sprite_rect)
                else:
                    color_personaje = COLORES_CATEGORIA.get(
                        p.categoria, (40, 140, 90)
                    )
                    radio = max(6, int((tam_casilla // 3) * escala))
                    pygame.draw.circle(
                        self.ventana, color_personaje, rect.center, radio
                    )
                    if tam_casilla >= 32:
                        inicial = self.fuente_pequena.render(
                            p.nombre[0].upper(), True, (255, 255, 255)
                        )
                        self.ventana.blit(
                            inicial,
                            inicial.get_rect(center=rect.center),
                        )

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

        ancho_activo, alto_activo = self.escenario.dimensiones_activas()
        vuelta_txt = self.fuente_pequena.render(
            f"Vuelta: {self.gestor_combate.vuelta_actual} | "
            f"Tablero: {ancho_activo}x{alto_activo}",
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
        titulo = self.fuente_aviso.render(
            f"FASE DE DESPLIEGUE - {self.escenario.nombre} (ESC: escenarios)",
            True,
            (25, 45, 65),
        )
        subtitulo = self.fuente_texto.render(
            self.mensaje, True, (30, 80, 45)
        )
        self._dibujar_cabecera(titulo, subtitulo)
        self._dibujar_escenario()

    def _dibujar_jugando(self):
        activo = self.gestor_combate.personaje_activo()
        turno_str = (
            f"Turno de {activo.nombre} ({activo.equipo.nombre})"
            if activo
            else "Combate"
        )
        titulo = self.fuente_aviso.render(
            f"{self.escenario.nombre} | {turno_str} (ESC: escenarios)",
            True,
            (25, 45, 65),
        )
        info = self.fuente_texto.render(
            self.mensaje or "Haz clic en una casilla azul para moverte.",
            True,
            (30, 30, 30),
        )
        self._dibujar_cabecera(titulo, info)

        self._dibujar_panel_izquierdo_turnos()
        self._dibujar_escenario()
        self._dibujar_panel_derecho_acciones()

    def _dibujar_sombra_personaje(self, rect):
        ancho = max(16, int(rect.width * 0.75))
        alto = max(6, int(rect.height * 0.09))
        sombra = pygame.Surface((ancho, alto), pygame.SRCALPHA)
        pygame.draw.ellipse(sombra, (35, 65, 75, 70), sombra.get_rect())
        self.ventana.blit(
            sombra,
            sombra.get_rect(
                center=(rect.centerx, rect.bottom - max(2, alto // 3))
            ),
        )

    def _dibujar_trio_fin(
        self,
        equipo,
        centro_x,
        pie_y,
        alto_lider,
        alto_lateral,
        ancho_max,
    ):
        personajes = list(equipo.personajes)
        if not personajes:
            return

        resto = personajes[1:]
        aspecto_lider = self._aspecto_sprite_personaje(personajes[0].nombre)
        aspectos = [
            self._aspecto_sprite_personaje(personaje.nombre)
            for personaje in resto
        ]
        hueco = max(4, int(alto_lateral * 0.03))
        ancho_requerido = (
            alto_lider * aspecto_lider
            + sum(alto_lateral * aspecto for aspecto in aspectos)
            + hueco * len(resto)
        )
        limite = max(1, ancho_max - 12)
        if ancho_requerido > limite:
            factor = limite / ancho_requerido
            alto_lider = max(1, int(alto_lider * factor))
            alto_lateral = max(1, int(alto_lateral * factor))
            hueco = max(4, int(alto_lateral * 0.03))

        sprite_lider = self._sprite_personaje(
            personajes[0].nombre,
            max(1, int(alto_lider * aspecto_lider) + 2),
            alto_lider,
        )
        if sprite_lider is None:
            return

        rect_lider = sprite_lider.get_rect(midbottom=(centro_x, pie_y))
        borde_izquierdo = rect_lider.left - hueco
        borde_derecho = rect_lider.right + hueco
        laterales = []

        for indice, personaje in enumerate(resto):
            sprite = self._sprite_personaje(
                personaje.nombre,
                max(1, int(alto_lateral * aspectos[indice]) + 2),
                alto_lateral,
            )
            if sprite is None:
                continue
            if indice % 2 == 0:
                rect = sprite.get_rect(bottom=pie_y, right=borde_izquierdo)
                borde_izquierdo = rect.left - hueco
            else:
                rect = sprite.get_rect(bottom=pie_y, left=borde_derecho)
                borde_derecho = rect.right + hueco
            laterales.append((sprite, rect))

        for _, rect in laterales:
            self._dibujar_sombra_personaje(rect)
        self._dibujar_sombra_personaje(rect_lider)

        for sprite, rect in laterales:
            self.ventana.blit(sprite, rect)
        self.ventana.blit(sprite_lider, rect_lider)

    def _dibujar_caras_derrotadas(self, equipo, derecha_x, arriba_y, abajo_y):
        personajes = list(equipo.personajes)
        if not personajes:
            return

        cantidad = len(personajes)
        disponible = max(0, abajo_y - arriba_y)
        if disponible <= 0:
            return
        hueco = max(10, int(self.pantalla_alto * 0.025))
        lado = min(
            int(self.pantalla_ancho * 0.085),
            int(self.pantalla_alto * 0.18),
            max(32, (disponible - hueco * (cantidad - 1)) // cantidad),
        )
        lado = max(32, lado)
        alto_total = cantidad * lado + (cantidad - 1) * hueco
        y = arriba_y + max(0, (disponible - alto_total) // 2)

        for personaje in personajes:
            rect = pygame.Rect(0, 0, lado, lado)
            rect.right = derecha_x
            rect.y = y

            pygame.draw.rect(
                self.ventana, (58, 66, 74), rect, border_radius=12
            )
            pygame.draw.rect(
                self.ventana,
                (160, 160, 160),
                rect,
                width=2,
                border_radius=12,
            )

            cara = self._cara_gris_personaje(personaje.nombre, lado - 12)
            if cara is not None:
                self.ventana.blit(cara, cara.get_rect(center=rect.center))

            y += lado + hueco

    def _dibujar_fin_partida(self):
        ancho = self.pantalla_ancho
        alto = self.pantalla_alto
        centro_x = ancho // 2
        pie_y = int(alto * 0.72)
        escenario_y = pie_y + int(alto * 0.065)
        ganador = self.fin_partida.ganador

        if ganador == "victoria":
            color_titulo = (30, 130, 70)
        elif ganador == "derrota":
            color_titulo = (180, 45, 45)
        else:
            color_titulo = (170, 120, 20)

        titulo = self.fuente_titulo_fin.render(
            self.fin_partida.pantalla_victoria_perdida(),
            True,
            color_titulo,
        )
        titulo_rect = titulo.get_rect(
            center=(centro_x, int(alto * 0.075))
        )
        self._dibujar_panel_claro(titulo_rect.inflate(56, 24))
        self.ventana.blit(titulo, titulo_rect)

        if ganador == "empate":
            margen = max(20, int(ancho * 0.03))
            separacion = max(24, int(ancho * 0.04))
            centro_izquierdo = (
                margen + centro_x - separacion // 2
            ) // 2
            centro_derecho = (
                centro_x + separacion // 2 + ancho - margen
            ) // 2
            ancho_max_trio = (ancho - 2 * margen - separacion) // 2
            for equipo, centro in (
                (self.fin_partida.equipo_jugador, centro_izquierdo),
                (self.fin_partida.equipo_ia, centro_derecho),
            ):
                self._dibujar_trio_fin(
                    equipo,
                    centro,
                    pie_y,
                    int(alto * 0.34),
                    int(alto * 0.28),
                    ancho_max_trio,
                )
        else:
            if ganador == "victoria":
                equipo_centro = self.fin_partida.equipo_jugador
                equipo_derecha = self.fin_partida.equipo_ia
            else:
                equipo_centro = self.fin_partida.equipo_ia
                equipo_derecha = self.fin_partida.equipo_jugador

            margen_izquierdo = max(24, int(ancho * 0.03))
            derecha_x = ancho - max(18, int(ancho * 0.025))
            ancho_columna = max(64, int(ancho * 0.09))
            limite_derecho = (
                derecha_x
                - ancho_columna
                - max(10, int(ancho * 0.01))
            )
            ancho_max_trio = 2 * max(
                0,
                min(
                    centro_x - margen_izquierdo,
                    limite_derecho - centro_x,
                ),
            )
            self._dibujar_trio_fin(
                equipo_centro,
                centro_x,
                pie_y,
                int(alto * 0.42),
                int(alto * 0.36),
                ancho_max_trio,
            )

            arriba_y = titulo_rect.bottom + max(12, int(alto * 0.03))
            abajo_y = escenario_y - max(18, int(alto * 0.035))
            self._dibujar_caras_derrotadas(
                equipo_derecha, derecha_x, arriba_y, abajo_y
            )

        escenario = self.fuente_escenario_fin.render(
            f"Escenario: {self.escenario.nombre}",
            True,
            (45, 55, 65),
        )
        escenario_rect = escenario.get_rect(center=(centro_x, escenario_y))
        self._dibujar_panel_claro(escenario_rect.inflate(48, 20))
        self.ventana.blit(escenario, escenario_rect)
        self.boton_volver_escenarios.render_boton()

    def renderizacion(self):
        fondo = None
        if (
            self.estado in ("colocacion", "jugando", "fin_partida")
            and self.escenario is not None
        ):
            fondo = self._fondo_escenario(
                self.escenario.nombre,
                self.pantalla_ancho,
                self.pantalla_alto,
            )

        if fondo is None:
            self.ventana.fill((150, 220, 230))
        else:
            self.ventana.blit(fondo, (0, 0))

        if self.estado == "inicio":
            self._dibujar_inicio()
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