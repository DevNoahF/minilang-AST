from ..diagnosticos import ExceptionSyntax
from .parser_atribuicao import atribuicao
from .parser_controle import bloco, condicional, enquanto, para
from .parser_expressoes import expressao, fator, termo
from .parser_programa import declaracao, item, lista_itens, programa, saida


class Parser:
    def __init__(self, tokens):
        self.tokens = list(tokens)
        if not self.tokens or self.tokens[-1].type != "EOF":
            raise ValueError("A lista de tokens deve terminar com EOF")
        self.current = 0

    def peek(self):
        return self.tokens[self.current]

    def advance(self):
        token = self.peek()
        if not self.at_end():
            self.current += 1
        return token

    def expect(self, expected):
        if self.peek().type != expected:
            raise ExceptionSyntax(self.peek(), expected)
        return self.advance()

    def match(self, *expected):
        if self.peek().type in expected:
            self.advance()
            return True
        return False

    def at_end(self):
        return self.peek().type == "EOF"

    def declaracao(self, permitir_inicializador=False):
        return declaracao(self, permitir_inicializador)

    def fator(self):
        return fator(self)

    def termo(self):
        return termo(self)

    def saida(self):
        return saida(self)

    def expressao(self):
        return expressao(self)

    def atribuicao(self, com_ponto_e_virgula=True):
        return atribuicao(self, com_ponto_e_virgula)

    def bloco(self):
        return bloco(self)

    def condicional(self):
        return condicional(self)

    def enquanto(self):
        return enquanto(self)

    def para(self):
        return para(self)

    def item(self):
        return item(self)

    def lista_itens(self, terminador="EOF"):
        return lista_itens(self, terminador)

    def programa(self):
        return programa(self)
