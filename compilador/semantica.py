"""Análise de nomes, escopos e tipos da MiniLang."""

from .models.models_ast import (
    Atribuicao, Binaria, Bloco, Booleano, Condicional, Declaracao,
    Enquanto, Inteiro, Para, Programa, Saida, VariavelAST,
)
from .models.models_semantica import Diagnostico, Escopo, Simbolo
from .regras_tipos import tipo_resultado, tipos_esperados


ERRO = "ERRO"


class AnalisadorSemantico:
    def __init__(self):
        escopo_global = Escopo(0)
        self.escopos = [escopo_global]
        self.atual = escopo_global
        self.diagnosticos = []
        self.proximo_simbolo = 0

    def analisar(self, programa):
        self.visitar(programa)
        return self

    def erro(self, codigo, mensagem, token):
        self.diagnosticos.append(Diagnostico(
            codigo, mensagem, token.line, token.column,
        ))

    def abrir_escopo(self):
        novo = Escopo(len(self.escopos), self.atual)
        self.escopos.append(novo)
        self.atual = novo

    def fechar_escopo(self):
        self.atual = self.atual.pai

    def resolver(self, nome, token):
        escopo = self.atual
        while escopo is not None:
            if nome in escopo.simbolos:
                return escopo.simbolos[nome]
            escopo = escopo.pai
        self.erro("E_NOME", f"'{nome}' não declarado neste ponto", token)
        return None

    def visitar(self, no):
        if isinstance(no, Programa):
            for item in no.itens:
                self.visitar(item)
        elif isinstance(no, Bloco):
            self.analisar_bloco(no)
        elif isinstance(no, Declaracao):
            self.analisar_declaracao(no)
        elif isinstance(no, Atribuicao):
            self.analisar_atribuicao(no)
        elif isinstance(no, Saida):
            self.tipo_expr(no.expressao)
        elif isinstance(no, Condicional):
            self.verificar_condicao(no.condicao, no.token)
            self.visitar(no.entao)
            if no.senao is not None:
                self.visitar(no.senao)
        elif isinstance(no, Enquanto):
            self.verificar_condicao(no.condicao, no.token)
            self.visitar(no.corpo)
        elif isinstance(no, Para):
            self.analisar_para(no)
        else:
            raise TypeError(f"Nó desconhecido: {type(no).__name__}")

    def analisar_bloco(self, no):
        self.abrir_escopo()
        for item in no.itens:
            self.visitar(item)
        self.fechar_escopo()

    def analisar_declaracao(self, no):
        anterior = self.atual.simbolos.get(no.nome)
        if anterior is not None:
            self.erro(
                "E_REDECLARACAO",
                f"'{no.nome}' já declarado em {anterior.token.line}:{anterior.token.column}",
                no.token,
            )
        else:
            simbolo = Simbolo(
                f"s{self.proximo_simbolo}", no.nome, no.tipo, self.atual.id, no.token,
            )
            self.proximo_simbolo += 1
            self.atual.simbolos[no.nome] = simbolo
            no.simbolo = simbolo

        if no.inicializador is not None:
            tipo = self.tipo_expr(no.inicializador)
            if anterior is None and tipo != ERRO and tipo != no.tipo:
                self.erro(
                    "E_ATRIBUICAO",
                    f"'{no.nome}' é {no.tipo}, mas a expressão é {tipo}", no.token,
                )

    def analisar_atribuicao(self, no):
        no.simbolo = self.resolver(no.nome, no.token)
        tipo = self.tipo_expr(no.expressao)
        if no.simbolo is not None and tipo != ERRO and tipo != no.simbolo.tipo:
            self.erro(
                "E_ATRIBUICAO",
                f"'{no.nome}' é {no.simbolo.tipo}, mas a expressão é {tipo}", no.token,
            )

    def analisar_para(self, no):
        self.abrir_escopo()
        if no.inicializacao is not None:
            self.visitar(no.inicializacao)
        if no.condicao is not None:
            self.verificar_condicao(no.condicao, no.token)
        if no.atualizacao is not None:
            self.visitar(no.atualizacao)
        self.visitar(no.corpo)
        self.fechar_escopo()

    def verificar_condicao(self, expressao, token):
        tipo = self.tipo_expr(expressao)
        if tipo != ERRO and tipo != "bool":
            self.erro("E_CONDICAO", f"condição deve ser bool, mas é {tipo}", token)

    def tipo_expr(self, no):
        if isinstance(no, Inteiro):
            no.tipo = "int"
        elif isinstance(no, Booleano):
            no.tipo = "bool"
        elif isinstance(no, VariavelAST):
            no.simbolo = self.resolver(no.nome, no.token)
            if no.simbolo is None:
                no.tipo = ERRO
            else:
                no.tipo = no.simbolo.tipo
        elif isinstance(no, Binaria):
            no.tipo = self.analisar_binaria(no)
        else:
            raise TypeError(f"Expressão desconhecida: {type(no).__name__}")
        return no.tipo

    def analisar_binaria(self, no):
        esquerda = self.tipo_expr(no.esquerda)
        direita = self.tipo_expr(no.direita)
        if ERRO in (esquerda, direita):
            return ERRO

        resultado = tipo_resultado(no.operador, esquerda, direita)
        if resultado is not None:
            return resultado

        esperado = tipos_esperados(no.operador)
        self.erro(
            "E_OPERANDOS",
            f"operador '{no.operador}' exige {esperado}, "
            f"mas recebeu {esquerda} e {direita}", no.token,
        )
        return ERRO


def formatar_tabelas(escopos):
    linhas = []
    for escopo in escopos:
        descricao = "global" if escopo.pai is None else f"bloco, pai: {escopo.pai.id}"
        linhas.append(f"Escopo {escopo.id} ({descricao})")
        if not escopo.simbolos:
            linhas.append("  (sem declarações)")
        for simbolo in escopo.simbolos.values():
            linhas.append(
                f"  {simbolo.id}  {simbolo.nome}  {simbolo.tipo}  "
                f"{simbolo.token.line}:{simbolo.token.column}"
            )
    return "\n".join(linhas)
