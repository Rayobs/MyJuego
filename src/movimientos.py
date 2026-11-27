from dataclasses import dataclass
from enum import Enum
from typing import Tuple


class TipoMovimiento(Enum):
    MELEE = "melee"
    A_DISTANCIA = "a distancia"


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

    def __post_init__(self):
        # Validar coste de energía entre 0 y 100
        if not (0 <= self.coste_energia <= 100):
            raise ValueError(
                f"El coste de energía debe estar entre 0 y 100 (recibido: {self.coste_energia})"
            )

        # Validar que el área sea válida (al menos 1x1)
        filas, columnas = self.casillas_afectadas
        if filas < 1 or columnas < 1:
            raise ValueError(
                f"Las casillas afectadas deben ser al menos (1, 1) (recibido: {self.casillas_afectadas})"
            )

    @property
    def total_casillas(self) -> int:
        """Devuelve el número total de casillas que cubre el área."""
        return self.casillas_afectadas[0] * self.casillas_afectadas[1]

    def __str__(self) -> str:
        filas, cols = self.casillas_afectadas
        return (
            f"[{self.nombre}] Tipo: {self.tipo.value} | "
            f"Área: {filas}x{cols} ({self.total_casillas} casillas) | "
            f"Energía: {self.coste_energia} | Efecto: {self.efecto.value}"
        )


# --- Ejemplo de uso ---
"""
if __name__ == "__main__":
    ataque_area = Movimiento(
        nombre="Mirada Incómoda",
        tipo=TipoMovimiento.A_DISTANCIA,
        casillas_afectadas=(2, 3),
        coste_energia=45,
        efecto=Efecto.IGNORADO_SOCIALMENTE,
    )

    golpe_cercano = Movimiento(
        nombre="Chispa Vital",
        tipo=TipoMovimiento.MELEE,
        casillas_afectadas=(1, 1),
        coste_energia=80,
        efecto=Efecto.COMBUSTION_ESPONTANEA,
    )

    print(ataque_area)
    print(golpe_cercano)
"""