from Escenario import Escenario
from Obstaculo import Obstaculo


TIPOS_OBSTACULO = {
    "roca": {
        "dano": 10,
        "reglas_bloqueo": "bloquea el paso",
        "destructible": False,
        "es_trampa": False,
    },
    "muro": {
        "dano": 0,
        "reglas_bloqueo": "bloquea el paso",
        "destructible": False,
        "es_trampa": False,
    },
    "rio": {
        "dano": 0,
        "reglas_bloqueo": "no destruible",
        "destructible": False,
        "es_trampa": False,
    },
    "hueco": {
        "dano": 15,
        "reglas_bloqueo": "no destruible",
        "destructible": False,
        "es_trampa": False,
    },
    "caja": {
        "dano": 5,
        "reglas_bloqueo": "se puede romper",
        "destructible": True,
        "vida": 20,
        "es_trampa": False,
    },
    "barril": {
        "dano": 15,
        "reglas_bloqueo": "se puede romper",
        "destructible": True,
        "vida": 30,
        "es_trampa": False,
    },
    "escombro": {
        "dano": 8,
        "reglas_bloqueo": "bloquea el paso",
        "destructible": False,
        "es_trampa": False,
    },
    "trampa": {
        "dano": 18,
        "reglas_bloqueo": "se activa al pisar y se destruye",
        "destructible": True,
        "vida": 1,
        "es_trampa": True,
    },
}


ESCENARIOS = [
    {
        "nombre": "Callejón de South Street",
        "nombre_corto": "Callejón",
        "tamano": (10, 10),
        "obstaculos": [
            {"tipo": "muro", "rect": (2, 1, 1, 7)},
            {"tipo": "muro", "rect": (7, 2, 1, 7)},
            {"tipo": "roca", "casillas": [(4, 2), (5, 2)]},
            {"tipo": "caja", "casillas": [(4, 4), (4, 5)]},
            {"tipo": "barril", "casillas": [(5, 7), (6, 7)]},
            {"tipo": "escombro", "casillas": [(3, 8), (6, 8)]},
            {"tipo": "trampa", "casillas": [(3, 3), (6, 6)]},
        ],
    },
    {
        "nombre": "Plaza Central",
        "nombre_corto": "Plaza",
        "tamano": (12, 9),
        "obstaculos": [
            {"tipo": "muro", "rect": (5, 3, 2, 2)},
            {"tipo": "escombro", "rect": (2, 2, 2, 1)},
            {"tipo": "escombro", "rect": (8, 2, 2, 1)},
            {"tipo": "escombro", "rect": (2, 6, 2, 1)},
            {"tipo": "escombro", "rect": (8, 6, 2, 1)},
            {"tipo": "caja", "rect": (4, 1, 1, 2)},
            {"tipo": "caja", "rect": (7, 6, 1, 2)},
            {"tipo": "barril", "casillas": [(1, 4)]},
            {"tipo": "barril", "casillas": [(10, 4)]},
            {"tipo": "roca", "rect": (5, 7, 2, 1)},
            {"tipo": "trampa", "casillas": [(4, 4), (7, 4)]},
        ],
    },
    {
        "nombre": "Alcantarillas",
        "nombre_corto": "Alcantarillas",
        "tamano": (12, 12),
        "obstaculos": [
            {"tipo": "muro", "rect": (2, 1, 1, 8)},
            {"tipo": "muro", "rect": (9, 3, 1, 8)},
            {"tipo": "rio", "rect": (4, 4, 4, 1)},
            {"tipo": "rio", "rect": (5, 7, 4, 1)},
            {"tipo": "caja", "casillas": [(3, 2), (3, 3)]},
            {"tipo": "barril", "casillas": [(8, 5), (8, 6)]},
            {"tipo": "escombro", "casillas": [(1, 10), (10, 1)]},
            {"tipo": "hueco", "casillas": [(6, 10), (7, 10)]},
            {"tipo": "trampa", "casillas": [(4, 2), (7, 9)]},
        ],
    },
    {
        "nombre": "Muelle",
        "nombre_corto": "Muelle",
        "tamano": (15, 11),
        "obstaculos": [
            {"tipo": "caja", "rect": (3, 2, 2, 1)},
            {"tipo": "caja", "rect": (7, 2, 2, 1)},
            {"tipo": "caja", "rect": (11, 2, 2, 1)},
            {"tipo": "barril", "casillas": [(2, 6), (3, 6), (4, 6)]},
            {"tipo": "barril", "casillas": [(10, 7), (11, 7), (12, 7)]},
            {"tipo": "hueco", "rect": (6, 5, 2, 2)},
            {"tipo": "escombro", "casillas": [(1, 9), (13, 9), (5, 9), (9, 9)]},
            {"tipo": "muro", "rect": (0, 4, 1, 3)},
            {"tipo": "muro", "rect": (14, 4, 1, 3)},
            {"tipo": "trampa", "casillas": [(5, 4), (9, 6)]},
        ],
    },
    {
        "nombre": "Rascacielos",
        "nombre_corto": "Rascacielos",
        "tamano": (14, 14),
        "obstaculos": [
            {"tipo": "muro", "rect": (3, 3, 2, 2)},
            {"tipo": "muro", "rect": (9, 3, 2, 2)},
            {"tipo": "muro", "rect": (3, 9, 2, 2)},
            {"tipo": "muro", "rect": (9, 9, 2, 2)},
            {"tipo": "hueco", "rect": (6, 6, 2, 2)},
            {"tipo": "escombro", "casillas": [(1, 1), (12, 1), (1, 12), (12, 12)]},
            {"tipo": "caja", "casillas": [(5, 10), (8, 10)]},
            {"tipo": "barril", "casillas": [(5, 2), (8, 2)]},
            {"tipo": "muro", "rect": (0, 6, 1, 2)},
            {"tipo": "muro", "rect": (13, 6, 1, 2)},
            {"tipo": "trampa", "casillas": [(4, 6), (9, 7)]},
        ],
    },
]


def _coordenadas_definicion(definicion):
    if "rect" in definicion:
        x, y, ancho, alto = definicion["rect"]
        if ancho < 1 or alto < 1:
            raise ValueError("El rectángulo de un obstáculo debe ser positivo")
        return [
            (cx, cy)
            for cx in range(x, x + ancho)
            for cy in range(y, y + alto)
        ]

    return list(definicion["casillas"])


def _crear_obstaculo(escenario, definicion, ocupadas):
    tipo = definicion["tipo"]
    if tipo not in TIPOS_OBSTACULO:
        raise ValueError(f"Tipo de obstáculo desconocido: {tipo}")

    coordenadas = _coordenadas_definicion(definicion)
    for x, y in coordenadas:
        if not (0 <= x < escenario.tamano[0] and 0 <= y < escenario.tamano[1]):
            raise ValueError(f"Obstáculo fuera del escenario en ({x}, {y})")
        if (x, y) in ocupadas:
            raise ValueError(f"Obstáculo superpuesto en ({x}, {y})")
        ocupadas.add((x, y))

    plantilla = TIPOS_OBSTACULO[tipo]
    casillas = [escenario.obtener_casilla(x, y) for x, y in coordenadas]
    return Obstaculo(
        tipo,
        casillas,
        plantilla["dano"],
        plantilla["reglas_bloqueo"],
        plantilla["destructible"],
        escenario,
        vida=plantilla.get("vida", 50),
        es_trampa=plantilla.get("es_trampa", False),
    )


def crear_escenario(indice):
    if not (0 <= indice < len(ESCENARIOS)):
        raise ValueError(f"Escenario desconocido: {indice}")

    datos = ESCENARIOS[indice]
    escenario = Escenario(datos["nombre"], datos["tamano"])
    ocupadas = set()

    for definicion in datos["obstaculos"]:
        _crear_obstaculo(escenario, definicion, ocupadas)

    return escenario


def crear_escenarios():
    return [crear_escenario(indice) for indice in range(len(ESCENARIOS))]