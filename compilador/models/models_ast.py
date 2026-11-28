from dataclasses import dataclass

@dataclass
class Programa:
    itens: list


@dataclass
class Declaracao:
    nome: str


@dataclass
class Atribuicao:
    nome: str
    expressao: object


@dataclass
class Saida:
    expressao: object


@dataclass
class Binaria:
    operador: str
    esquerda: object
    direita: object


@dataclass
class VariavelAST:
    nome: str


@dataclass
class Inteiro:
    valor: int

