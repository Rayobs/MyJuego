from Personaje import Personaje
from movimientos import Efecto, Movimiento, TipoMovimiento


CATEGORIAS = ["Tanque", "Support", "Daño (melee)", "Daño (distancia)"]


def _movimientos_por_personaje(nombre):
    # 3 PERSONAJES DE PRUEBA COMPLETOS CON SUS MOVIMIENTOS
    if nombre == "Dragón":
        return [
            Movimiento(
                nombre="Aliento Ígneo",
                tipo=TipoMovimiento.A_DISTANCIA,
                casillas_afectadas=(2, 2),
                coste_energia=35,
                efecto=Efecto.COMBUSTION_ESPONTANEA,
                dano=12,
                permite_diagonal=False,
                rango_override=2,
            ),
            Movimiento(
                nombre="Garra Diagonal",
                tipo=TipoMovimiento.MELEE,
                casillas_afectadas=(1, 1),
                coste_energia=20,
                efecto=Efecto.NINGUNO,
                dano=14,
                permite_diagonal=True,
                rango_override=1,
            ),
            Movimiento(
                nombre="Escamas Invencibles",
                tipo=TipoMovimiento.SOPORTE,
                casillas_afectadas=(1, 1),
                coste_energia=40,
                efecto=Efecto.INVENCIBLE,
                dano=0,
                permite_diagonal=False,
                rango_override=0,
                afecta_aliados=True,
            ),
        ]

    if nombre == "Sacerdote":
        return [
            Movimiento(
                nombre="Plegaria Sanadora",
                tipo=TipoMovimiento.CURACION,
                casillas_afectadas=(1, 1),
                coste_energia=25,
                efecto=Efecto.NINGUNO,
                dano=30,  # Cura exactamente 30 PS sin mirar el resto de stats
                permite_diagonal=True,
                rango_override=3,
                afecta_aliados=True,
            ),
            Movimiento(
                nombre="Sermón Somnífero",
                tipo=TipoMovimiento.A_DISTANCIA,
                casillas_afectadas=(1, 1),
                coste_energia=30,
                efecto=Efecto.NARCOLEPSIA,
                dano=8,
                permite_diagonal=False,
                rango_override=3,
            ),
            Movimiento(
                nombre="Exilio Social",
                tipo=TipoMovimiento.A_DISTANCIA,
                casillas_afectadas=(1, 1),
                coste_energia=35,
                efecto=Efecto.IGNORADO_SOCIALMENTE,
                dano=0,
                permite_diagonal=False,
                rango_override=3,
                afecta_aliados=True,
            ),
        ]

    if nombre == "Arquero":
        return [
            Movimiento(
                nombre="Flecha Certera",
                tipo=TipoMovimiento.A_DISTANCIA,
                casillas_afectadas=(1, 1),
                coste_energia=15,
                efecto=Efecto.NINGUNO,
                dano=12,
                permite_diagonal=True,
                rango_override=4,
            ),
            Movimiento(
                nombre="Disparo Encogedor",
                tipo=TipoMovimiento.A_DISTANCIA,
                casillas_afectadas=(1, 1),
                coste_energia=30,
                efecto=Efecto.ENANISMO,
                dano=10,
                permite_diagonal=False,
                rango_override=4,
            ),
            Movimiento(
                nombre="Lluvia de Flechas",
                tipo=TipoMovimiento.A_DISTANCIA,
                casillas_afectadas=(2, 2),
                coste_energia=45,
                efecto=Efecto.TIMIDO,
                dano=14,
                permite_diagonal=False,
                rango_override=4,
            ),
        ]

    return [
        Movimiento(
            nombre="Ataque Básico",
            tipo=TipoMovimiento.MELEE,
            casillas_afectadas=(1, 1),
            coste_energia=15,
            efecto=Efecto.NINGUNO,
            dano=10,
            permite_diagonal=False,
        ),
        Movimiento(
            nombre="Golpe Desmoralizador",
            tipo=TipoMovimiento.MELEE,
            casillas_afectadas=(1, 1),
            coste_energia=35,
            efecto=Efecto.DEPRIMIDO,
            dano=12,
            permite_diagonal=True,
        ),
    ]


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
    return Personaje(
        nombre=nombre,
        movimientos=_movimientos_por_personaje(nombre),
        **datos,
    )


def crear_personajes():
    return [crear_personaje(nombre) for nombre in PERSONAJES]


def personajes_por_categoria():
    resultado = {categoria: [] for categoria in CATEGORIAS}
    for nombre, datos in PERSONAJES.items():
        resultado[datos["categoria"]].append(nombre)
    return resultado