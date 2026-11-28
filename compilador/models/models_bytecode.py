from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class Constante:
    valor: object  # int ou bool


@dataclass(frozen=True)
class Referencia:
    nome: str
    tipo: str

@dataclass(frozen=True)
class RICopia:
    destino: Referencia
    origem: object
    linha: Optional[int] = None
    coluna: Optional[int] = None


@dataclass(frozen=True)
class RIBinaria:
    destino: Referencia
    esquerda: object
    operador: str
    direita: object
    linha: Optional[int] = None
    coluna: Optional[int] = None


@dataclass(frozen=True)
class RIRotulo:
    nome: str


@dataclass(frozen=True)
class RIGoto:
    rotulo: str
    linha: Optional[int] = None
    coluna: Optional[int] = None


@dataclass(frozen=True)
class RIIfFalse:
    condicao: object
    rotulo: str
    linha: Optional[int] = None
    coluna: Optional[int] = None


@dataclass(frozen=True)
class RIPrint:
    operando: object
    linha: Optional[int] = None
    coluna: Optional[int] = None


