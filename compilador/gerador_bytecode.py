from .models.models_bytecode import (
    Constante,
    Referencia,
    RIBinaria,
    RICopia,
    RIGoto,
    RIIfFalse,
    RIPrint,
    RIRotulo,
)
from .diagnosticos import ExceptionBytecode

VERSAO_FORMATO = 1

OPERADORES = {
    "+": "ADD",
    "-": "SUB",
    "*": "MUL",
    "/": "DIV",
    "<": "LT",
    "<=": "LE",
    ">": "GT",
    ">=": "GE",
    "==": "EQ",
    "!=": "NE",
    "AND": "AND",
    "OR": "OR",
}


class GeradorBytecode:
    def __init__(self):
        self.instrucoes = []
        self.source_map = {}
        self.rotulos = {}
        self.posicoes = {}
        self.memory_types = []

    def posicao_de(self, referencia):
        if referencia.nome not in self.posicoes:
            self.posicoes[referencia.nome] = len(self.memory_types)
            self.memory_types.append(referencia.tipo)

        posicao = self.posicoes[referencia.nome]
        if self.memory_types[posicao] != referencia.tipo:
            raise ExceptionBytecode(
                f"{referencia.nome} aparece com dois tipos diferentes"
            )
        return posicao

    def emitir(self, opcode, argumento=None, registro=None):
        instrucao = {"op": opcode}
        if argumento is not None:
            instrucao["arg"] = argumento
        linha = getattr(registro, "linha", None)
        coluna = getattr(registro, "coluna", None)
        indice = len(self.instrucoes)
        self.instrucoes.append(instrucao)
        if linha is not None and coluna is not None:
            self.source_map[str(indice)] = {"line": linha, "column": coluna}

    def empilhar(self, operando, registro):
        if isinstance(operando, Referencia):
            self.emitir("LOAD", self.posicao_de(operando), registro)
        elif isinstance(operando, Constante):
            if isinstance(operando.valor, bool):
                self.emitir("PUSH_BOOL", operando.valor, registro)
            elif isinstance(operando.valor, int):
                self.emitir("PUSH_INT", operando.valor, registro)
            else:
                raise ExceptionBytecode(f"Constante invalida: {operando.valor!r}")
        else:
            raise ExceptionBytecode(f"Operando invalido: {type(operando).__name__}")

    def primeira_passagem(self, ri):
        for registro in ri:
            self.traduzir(registro)
        self.emitir("HALT")

    def traduzir(self, registro):
        if isinstance(registro, RIRotulo):
            if registro.nome in self.rotulos:
                raise ExceptionBytecode(f"Rotulo definido duas vezes: {registro.nome}")
            self.rotulos[registro.nome] = len(self.instrucoes)

        elif isinstance(registro, RICopia):
            self.empilhar(registro.origem, registro)
            self.emitir("STORE", self.posicao_de(registro.destino), registro)

        elif isinstance(registro, RIBinaria):
            if registro.operador not in OPERADORES:
                raise ExceptionBytecode(f"Operador desconhecido: {registro.operador}")
            self.empilhar(registro.esquerda, registro)
            self.empilhar(registro.direita, registro)
            self.emitir(OPERADORES[registro.operador], registro=registro)
            self.emitir("STORE", self.posicao_de(registro.destino), registro)

        elif isinstance(registro, RIGoto):
            self.emitir("JMP", registro.rotulo, registro)

        elif isinstance(registro, RIIfFalse):
            self.empilhar(registro.condicao, registro)
            self.emitir("JMP_FALSE", registro.rotulo, registro)

        elif isinstance(registro, RIPrint):
            self.empilhar(registro.operando, registro)
            self.emitir("PRINT", registro=registro)

        else:
            raise ExceptionBytecode(
                f"Registro de RI desconhecido: {type(registro).__name__}"
            )

    def segunda_passagem(self):
        for instrucao in self.instrucoes:
            if instrucao["op"] in ("JMP", "JMP_FALSE"):
                nome = instrucao["arg"]
                if nome not in self.rotulos:
                    raise ExceptionBytecode(f"Salto para rotulo inexistente: {nome}")
                instrucao["arg"] = self.rotulos[nome]

    def gerar(self, ri):
        self.primeira_passagem(ri)
        self.segunda_passagem()
        return {
            "version": VERSAO_FORMATO,
            "instructions": self.instrucoes,
            "memory_types": self.memory_types,
            "source_map": self.source_map,
        }


def gerar_bytecode(ri):
    return GeradorBytecode().gerar(ri)
