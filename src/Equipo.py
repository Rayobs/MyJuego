class Equipo:
    def __init__(self, nombre, personajes):
        if not personajes:
            raise ValueError("Un equipo debe tener al menos un personaje")

        self.nombre = nombre
        self.personajes = list(personajes)
        self.lider = self.personajes[0]

    def agregar_personaje(self, personaje):
        if personaje not in self.personajes:
            self.personajes.append(personaje)

    def eliminar_personaje(self, personaje):
        if personaje not in self.personajes:
            return
        if len(self.personajes) == 1:
            raise ValueError("Un equipo debe tener al menos un personaje")

        self.personajes.remove(personaje)
        if self.lider == personaje:
            self.lider = self.personajes[0]

    def seleccionar_lider(self, personaje):
        if personaje not in self.personajes:
            raise ValueError("El líder debe pertenecer al equipo")
        self.lider = personaje
