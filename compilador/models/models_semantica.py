from dataclasses import dataclass


@dataclass
class Simbolo:
    id: str
    nome: str
    tipo: str
    escopo: int
    token: object


@dataclass
class Escopo:
    id: int
    pai: object = None
    simbolos: dict 


@dataclass
class Diagnostico:
    codigo: str
    mensagem: str
    linha: int
    coluna: int