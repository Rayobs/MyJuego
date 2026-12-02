from Personaje import Personaje


CATEGORIAS = ["Tanque", "Support", "Daño (melee)", "Daño (distancia)"]

PERSONAJES = {
    "Dragón": {
        "categoria": "Tanque",
        "p_vida": 160,
        "p_defensa": 20,
        "p_ataque": 24,
        "p_rango": 1,
        "p_velocidad": 2,
        "p_energia": 100,
    },
    "Paladín": {
        "categoria": "Tanque",
        "p_vida": 140,
        "p_defensa": 22,
        "p_ataque": 18,
        "p_rango": 1,
        "p_velocidad": 2,
        "p_energia": 100,
    },
    "Guardián (BotW)": {
        "categoria": "Tanque",
        "p_vida": 170,
        "p_defensa": 25,
        "p_ataque": 16,
        "p_rango": 1,
        "p_velocidad": 1,
        "p_energia": 100,
    },
    "Sacerdote": {
        "categoria": "Support",
        "p_vida": 90,
        "p_defensa": 8,
        "p_ataque": 10,
        "p_rango": 3,
        "p_velocidad": 2,
        "p_energia": 100,
    },
    "Bardo": {
        "categoria": "Support",
        "p_vida": 85,
        "p_defensa": 7,
        "p_ataque": 9,
        "p_rango": 3,
        "p_velocidad": 3,
        "p_energia": 100,
    },
    "Trampero": {
        "categoria": "Support",
        "p_vida": 95,
        "p_defensa": 9,
        "p_ataque": 12,
        "p_rango": 2,
        "p_velocidad": 3,
        "p_energia": 100,
    },
    "Velocista": {
        "categoria": "Daño (melee)",
        "p_vida": 80,
        "p_defensa": 6,
        "p_ataque": 16,
        "p_rango": 1,
        "p_velocidad": 5,
        "p_energia": 100,
    },
    "Bárbaro": {
        "categoria": "Daño (melee)",
        "p_vida": 120,
        "p_defensa": 10,
        "p_ataque": 26,
        "p_rango": 1,
        "p_velocidad": 2,
        "p_energia": 100,
    },
    "Asesino": {
        "categoria": "Daño (melee)",
        "p_vida": 85,
        "p_defensa": 7,
        "p_ataque": 28,
        "p_rango": 1,
        "p_velocidad": 4,
        "p_energia": 100,
    },
    "Luchador": {
        "categoria": "Daño (melee)",
        "p_vida": 110,
        "p_defensa": 12,
        "p_ataque": 20,
        "p_rango": 1,
        "p_velocidad": 3,
        "p_energia": 100,
    },
    "Arquero": {
        "categoria": "Daño (distancia)",
        "p_vida": 90,
        "p_defensa": 8,
        "p_ataque": 20,
        "p_rango": 4,
        "p_velocidad": 3,
        "p_energia": 100,
    },
    "Mago": {
        "categoria": "Daño (distancia)",
        "p_vida": 75,
        "p_defensa": 6,
        "p_ataque": 24,
        "p_rango": 5,
        "p_velocidad": 2,
        "p_energia": 100,
    },
    "Ciborg": {
        "categoria": "Daño (distancia)",
        "p_vida": 100,
        "p_defensa": 12,
        "p_ataque": 22,
        "p_rango": 3,
        "p_velocidad": 3,
        "p_energia": 100,
    },
}


def crear_personaje(nombre):
    if nombre not in PERSONAJES:
        raise ValueError(f"Personaje desconocido: {nombre}")

    datos = PERSONAJES[nombre]
    return Personaje(nombre=nombre, **datos)


def crear_personajes():
    return [crear_personaje(nombre) for nombre in PERSONAJES]


def personajes_por_categoria():
    resultado = {categoria: [] for categoria in CATEGORIAS}
    for nombre, datos in PERSONAJES.items():
        resultado[datos["categoria"]].append(nombre)
    return resultado
