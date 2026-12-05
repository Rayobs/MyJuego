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