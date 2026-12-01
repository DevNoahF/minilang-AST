from dataclasses import dataclass, field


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
    simbolos: dict = field(default_factory=dict)


@dataclass
class Diagnostico:
    codigo: str
    mensagem: str
    linha: int
    coluna: int