import sys
import pygame

from Personaje import Personaje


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
        self.estado = "inicio"  # "inicio", "menu", "crear_equipo", "jugando"
        self.clock = pygame.time.Clock()

        # Fuentes
        self.fuente_titulo = pygame.font.SysFont(None, 64)
        self.fuente_aviso = pygame.font.SysFont(None, 36)
        self.fuente_texto = pygame.font.SysFont(None, 30)

        # Equipo de ejemplo
        self.equipos = [
            [
                Personaje("Personaje 1"),
                Personaje("Personaje 2"),
                Personaje("Personaje 3"),
            ]
        ]
        self.indice_equipo = 0
        self.equipo_actual = self.equipos[self.indice_equipo]

        # Botones
        centro_x = self.pantalla_ancho // 2
        self.boton_crear_equipo = Boton(
            self.ventana, "Crear equipo", centro_x, self.pantalla_alto // 2 - 15
        )
        self.boton_jugar = Boton(
            self.ventana, "Jugar", centro_x, self.pantalla_alto // 2 + 55
        )
        self.boton_cambiar_equipo = Boton(
            self.ventana,
            "Cambiar equipo",
            centro_x,
            self.pantalla_alto // 2 + 30,
            ancho=260,
        )
        self.boton_volver = Boton(
            self.ventana,
            "Volver al menú",
            centro_x,
            self.pantalla_alto // 2 + 105,
            ancho=260,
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
                    if self.boton_crear_equipo.pulsado(pos):
                        self.estado = "crear_equipo"
                    elif self.boton_jugar.pulsado(pos):
                        self.activo = True
                        self.estado = "jugando"

                elif self.estado == "crear_equipo":
                    if self.boton_cambiar_equipo.pulsado(pos):
                        self.indice_equipo = (self.indice_equipo + 1) % len(self.equipos)
                        self.equipo_actual = self.equipos[self.indice_equipo]
                    elif self.boton_volver.pulsado(pos):
                        self.estado = "menu"

            elif event.type == pygame.KEYDOWN:
                if self.estado == "inicio":
                    self.estado = "menu"
                elif event.key == pygame.K_ESCAPE and self.estado == "jugando":
                    self.activo = False
                    self.estado = "menu"

    def actualizaciones(self, dt):
        # Aquí irá la lógica del juego cuando esté activo
        pass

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
        titulo = self.fuente_titulo.render("MENÚ", True, (25, 45, 65))
        subtitulo = self.fuente_texto.render(
            f"Equipo: {', '.join(p.nombre for p in self.equipo_actual)}",
            True,
            (50, 50, 50),
        )
        self.ventana.blit(
            titulo,
            titulo.get_rect(
                center=(self.pantalla_ancho // 2, self.pantalla_alto // 2 - 120)
            ),
        )
        self.ventana.blit(
            subtitulo,
            subtitulo.get_rect(
                center=(self.pantalla_ancho // 2, self.pantalla_alto // 2 - 75)
            ),
        )
        self.boton_crear_equipo.render_boton()
        self.boton_jugar.render_boton()

    def _dibujar_crear_equipo(self):
        titulo = self.fuente_titulo.render("CREAR EQUIPO", True, (25, 45, 65))
        equipo_txt = self.fuente_aviso.render(
            f"Equipo actual: {', '.join(p.nombre for p in self.equipo_actual)}",
            True,
            (30, 30, 30),
        )
        self.ventana.blit(
            titulo,
            titulo.get_rect(
                center=(self.pantalla_ancho // 2, self.pantalla_alto // 2 - 95)
            ),
        )
        self.ventana.blit(
            equipo_txt,
            equipo_txt.get_rect(
                center=(self.pantalla_ancho // 2, self.pantalla_alto // 2 - 35)
            ),
        )
        self.boton_cambiar_equipo.render_boton()
        self.boton_volver.render_boton()

    def _dibujar_jugando(self):
        texto = self.fuente_aviso.render(
            f"¡Jugando! Equipo: {', '.join(p.nombre for p in self.equipo_actual)} (ESC para volver al menú)",
            True,
            (25, 45, 65),
        )
        self.ventana.blit(
            texto,
            texto.get_rect(
                center=(self.pantalla_ancho // 2, self.pantalla_alto // 2)
            ),
        )

    def renderizacion(self):
        self.ventana.fill((150, 220, 230))

        if self.estado == "inicio":
            self._dibujar_inicio()
        elif self.estado == "menu":
            self._dibujar_menu()
        elif self.estado == "crear_equipo":
            self._dibujar_crear_equipo()
        elif self.estado == "jugando":
            self._dibujar_jugando()

        pygame.display.flip()


if __name__ == "__main__":
    juego = Juego()
    juego.arrancarJuego()