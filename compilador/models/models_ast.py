from dataclasses import dataclass, field


@dataclass
class Programa:
    itens: list


@dataclass
class Declaracao:
    nome: str
    inicializador: object = None
    tipo: str = "int"
    token: object = field(default=None, compare=False)
    simbolo: object = field(default=None, compare=False)


@dataclass
class Atribuicao:
    nome: str
    expressao: object
    token: object = field(default=None, compare=False)
    simbolo: object = field(default=None, compare=False)


@dataclass
class Saida:
    expressao: object
    token: object = field(default=None, compare=False)


@dataclass
class Bloco:
    itens: list


@dataclass
class Condicional:
    condicao: object
    entao: Bloco
    senao: Bloco = None
    token: object = field(default=None, compare=False)


@dataclass
class Enquanto:
    condicao: object
    corpo: Bloco
    token: object = field(default=None, compare=False)


@dataclass
class Para:
    inicializacao: object
    condicao: object
    atualizacao: object
    corpo: Bloco
    token: object = field(default=None, compare=False)


@dataclass
class Binaria:
    operador: str
    esquerda: object
    direita: object
    token: object = field(default=None, compare=False)
    tipo: str = field(default=None, compare=False)


@dataclass
class VariavelAST:
    nome: str
    token: object = field(default=None, compare=False)
    simbolo: object = field(default=None, compare=False)
    tipo: str = field(default=None, compare=False)


@dataclass
class Inteiro:
    valor: int
    token: object = field(default=None, compare=False)
    tipo: str = field(default=None, compare=False)


@dataclass
class Booleano:
    valor: bool
    token: object = field(default=None, compare=False)
    tipo: str = field(default=None, compare=False)
