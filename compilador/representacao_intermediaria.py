from .models.models_ast import (
    Atribuicao, Binaria, Bloco, Booleano, Condicional, Declaracao,
    Enquanto, Inteiro, Para, Programa, Saida, VariavelAST,
)
from .diagnosticos import ExceptionRepresentacaoIntermediaria
from .models.models_bytecode import (
    Constante, Referencia, RIBinaria, RICopia, RIGoto,
    RIIfFalse, RIPrint, RIRotulo,
)


def _posicao(token):
    if token is None:
        return None, None
    return token.line, token.column


def _texto_operando(operando):
    if isinstance(operando, Referencia):
        return operando.nome
    if isinstance(operando, Constante):
        if type(operando.valor) is bool:
            return "true" if operando.valor else "false"
        if type(operando.valor) is int:
            return str(operando.valor)
    raise ExceptionRepresentacaoIntermediaria("Operando de RI inválido")


class GeradorRI:
    def __init__(self):
        self.instrucoes = []
        self.temporarios = 0
        self.rotulos = 0

    def novo_temporario(self, tipo):
        if tipo not in ("int", "bool"):
            raise ExceptionRepresentacaoIntermediaria("Expressão sem tipo válido")
        self.temporarios += 1
        return Referencia(f"t{self.temporarios}", tipo)

    def novo_rotulo(self):
        self.rotulos += 1
        return f"L{self.rotulos}"

    def referencia(self, simbolo):
        if simbolo is None:
            raise ExceptionRepresentacaoIntermediaria("Símbolo não resolvido na AST")
        return Referencia(simbolo.id, simbolo.tipo)

    def expressao(self, no):
        if isinstance(no, Inteiro):
            return Constante(no.valor)
        if isinstance(no, Booleano):
            return Constante(no.valor)
        if isinstance(no, VariavelAST):
            return self.referencia(no.simbolo)
        if isinstance(no, Binaria):
            if no.operador not in {
                "+", "-", "*", "/", "<", "<=", ">", ">=",
                "==", "!=", "AND", "OR",
            }:
                raise ExceptionRepresentacaoIntermediaria(
                    f"Operador não suportado: {no.operador}"
                )
            esquerda = self.expressao(no.esquerda)
            direita = self.expressao(no.direita)
            destino = self.novo_temporario(no.tipo)
            linha, coluna = _posicao(no.token)
            self.instrucoes.append(
                RIBinaria(destino, esquerda, no.operador, direita, linha, coluna)
            )
            return destino
        raise ExceptionRepresentacaoIntermediaria(
            f"Expressão desconhecida: {type(no).__name__}"
        )

    def item(self, no):
        if isinstance(no, (Programa, Bloco)):
            for item in no.itens:
                self.item(item)
        elif isinstance(no, Declaracao):
            self.declaracao(no)
        elif isinstance(no, Atribuicao):
            destino = self.referencia(no.simbolo)
            origem = self.expressao(no.expressao)
            linha, coluna = _posicao(no.token)
            self.instrucoes.append(RICopia(destino, origem, linha, coluna))
        elif isinstance(no, Saida):
            operando = self.expressao(no.expressao)
            linha, coluna = _posicao(no.token)
            self.instrucoes.append(RIPrint(operando, linha, coluna))
        elif isinstance(no, Condicional):
            self.condicional(no)
        elif isinstance(no, Enquanto):
            self.enquanto(no)
        elif isinstance(no, Para):
            self.para(no)
        else:
            raise ExceptionRepresentacaoIntermediaria(
                f"Instrução desconhecida: {type(no).__name__}"
            )

    def declaracao(self, no):
        destino = self.referencia(no.simbolo)
        padrao = 0 if destino.tipo == "int" else False
        linha, coluna = _posicao(no.token)
        self.instrucoes.append(RICopia(destino, Constante(padrao), linha, coluna))
        if no.inicializador is not None:
            origem = self.expressao(no.inicializador)
            self.instrucoes.append(RICopia(destino, origem, linha, coluna))

    def condicional(self, no):
        condicao = self.expressao(no.condicao)
        rotulo_senao = self.novo_rotulo()
        linha, coluna = _posicao(no.token)
        self.instrucoes.append(RIIfFalse(condicao, rotulo_senao, linha, coluna))
        self.item(no.entao)

        if no.senao is None:
            self.instrucoes.append(RIRotulo(rotulo_senao))
            return

        rotulo_fim = self.novo_rotulo()
        self.instrucoes.append(RIGoto(rotulo_fim, linha, coluna))
        self.instrucoes.append(RIRotulo(rotulo_senao))
        self.item(no.senao)
        self.instrucoes.append(RIRotulo(rotulo_fim))

    def enquanto(self, no):
        inicio = self.novo_rotulo()
        fim = self.novo_rotulo()
        linha, coluna = _posicao(no.token)

        self.instrucoes.append(RIRotulo(inicio))
        condicao = self.expressao(no.condicao)
        self.instrucoes.append(RIIfFalse(condicao, fim, linha, coluna))
        self.item(no.corpo)
        self.instrucoes.append(RIGoto(inicio, linha, coluna))
        self.instrucoes.append(RIRotulo(fim))

    def para(self, no):
        if no.inicializacao is not None:
            self.item(no.inicializacao)

        inicio = self.novo_rotulo()
        fim = self.novo_rotulo()
        linha, coluna = _posicao(no.token)
        self.instrucoes.append(RIRotulo(inicio))
        if no.condicao is not None:
            condicao = self.expressao(no.condicao)
            self.instrucoes.append(RIIfFalse(condicao, fim, linha, coluna))

        self.item(no.corpo)
        if no.atualizacao is not None:
            self.item(no.atualizacao)
        self.instrucoes.append(RIGoto(inicio, linha, coluna))
        self.instrucoes.append(RIRotulo(fim))


def gerar_representacao_intermediaria(programa):
    if not isinstance(programa, Programa):
        raise ExceptionRepresentacaoIntermediaria("A entrada deve ser um Programa")
    gerador = GeradorRI()
    gerador.item(programa)
    return gerador.instrucoes


def formatar_representacao_intermediaria(instrucoes):
    linhas = []
    for instrucao in instrucoes:
        if isinstance(instrucao, RICopia):
            linhas.append(
                f"{instrucao.destino.nome} = {_texto_operando(instrucao.origem)}"
            )
        elif isinstance(instrucao, RIBinaria):
            linhas.append(
                f"{instrucao.destino.nome} = "
                f"{_texto_operando(instrucao.esquerda)} {instrucao.operador} "
                f"{_texto_operando(instrucao.direita)}"
            )
        elif isinstance(instrucao, RIRotulo):
            linhas.append(f"{instrucao.nome}:")
        elif isinstance(instrucao, RIGoto):
            linhas.append(f"GOTO {instrucao.rotulo}")
        elif isinstance(instrucao, RIIfFalse):
            linhas.append(
                f"IF_FALSE {_texto_operando(instrucao.condicao)} "
                f"GOTO {instrucao.rotulo}"
            )
        elif isinstance(instrucao, RIPrint):
            linhas.append(f"PRINT {_texto_operando(instrucao.operando)}")
        else:
            raise ExceptionRepresentacaoIntermediaria(
                f"Instrução de RI desconhecida: {type(instrucao).__name__}"
            )
    return "\n".join(linhas)
