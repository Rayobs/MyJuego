from dataclasses import dataclass
from enum import Enum
from typing import Optional, Tuple


class TipoMovimiento(Enum):
    MELEE = "melee"
    A_DISTANCIA = "a distancia"
    CURACION = "curacion"
    SOPORTE = "soporte"


class Efecto(Enum):
    NINGUNO = "ninguno"
    COMBUSTION_ESPONTANEA = "combustion espontanea"
    TIMIDO = "timido"
    ENANISMO = "enanismo"
    NARCOLEPSIA = "narcolepsia"
    IGNORADO_SOCIALMENTE = "ignorado socialmente"
    INVENCIBLE = "invencible"
    EPILEPSICO = "epilepsico"
    DEPRIMIDO = "deprimido"
    ANTISOCIAL = "antisocial"
    SUICIDA = "suicida"
    GAY = "gay"
    CACHONDO = "cachondo"

    @property
    def es_negativo(self) -> bool:
        return self in {
            Efecto.COMBUSTION_ESPONTANEA,
            Efecto.TIMIDO,
            Efecto.ENANISMO,
            Efecto.NARCOLEPSIA,
            Efecto.IGNORADO_SOCIALMENTE,
            Efecto.EPILEPSICO,
            Efecto.DEPRIMIDO,
            Efecto.ANTISOCIAL,
            Efecto.SUICIDA,
            Efecto.CACHONDO,
        }


@dataclass
class Movimiento:
    nombre: str
    tipo: TipoMovimiento
    casillas_afectadas: Tuple[int, int]  # (filas, columnas), ej. (2, 3) para 2x3
    coste_energia: int
    efecto: Efecto = Efecto.NINGUNO
    dano: int = 10
    permite_diagonal: bool = False
    rango_override: Optional[int] = None
    afecta_aliados: bool = False

    def __post_init__(self):
        if not (0 <= self.coste_energia <= 100):
            raise ValueError(
                f"El coste de energía debe estar entre 0 y 100 (recibido: {self.coste_energia})"
            )

        filas, columnas = self.casillas_afectadas
        if filas < 1 or columnas < 1:
            raise ValueError(
                f"Las casillas afectadas deben ser al menos (1, 1) (recibido: {self.casillas_afectadas})"
            )

    @property
    def es_curacion(self) -> bool:
        return self.tipo == TipoMovimiento.CURACION

    @property
    def total_casillas(self) -> int:
        return self.casillas_afectadas[0] * self.casillas_afectadas[1]

    @property
    def es_area(self) -> bool:
        return self.total_casillas > 1

    @property
    def es_multiple(self) -> bool:
        palabras_multiples = (
            "lluvia",
            "rafaga",
            "ráfaga",
            "descarga",
            "salva",
            "enjambre",
            "andana",
            "tormenta",
            "multidisparo",
            "varios",
            "muchos",
        )
        nombre_limpio = self.nombre.lower()
        return any(palabra in nombre_limpio for palabra in palabras_multiples)

    def es_ataque_sin_dano_con_estado(self) -> bool:
        return (
            not self.es_curacion
            and self.dano <= 0
            and self.efecto != Efecto.NINGUNO
        )