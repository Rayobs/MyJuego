class Equipo:
    def __init__(self, nombre, personajes):
        if not personajes:
            raise ValueError("Un equipo debe tener al menos un personaje")

        self.nombre = nombre
        self.personajes = list(personajes)
