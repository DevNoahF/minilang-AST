import json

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

VERSAO_FORMATO = "1.0"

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
        self.source_map = []
        self.rotulos = {}
        self.posicoes = {}
        self.memory_types = []

    def posicao_de(self, ref):
        if ref.nome not in self.posicoes:
            self.posicoes[ref.nome] = len(self.memory_types)
            self.memory_types.append(ref.tipo)
        elif self.memory_types[self.posicoes[ref.nome]] != ref.tipo:
            raise ExceptionBytecode(f"{ref.nome} aparece com dois tipos diferentes")
        return self.posicoes[ref.nome]

    def emitir(self, opcode, argumento=None, registro=None):
        instrucao = {"op": opcode}
        if argumento is not None:
            instrucao["arg"] = argumento
        self.instrucoes.append(instrucao)

        linha = getattr(registro, "linha", None)
        coluna = getattr(registro, "coluna", None)
        if linha is None or coluna is None:
            self.source_map.append(None)
        else:
            self.source_map.append({"linha": linha, "coluna": coluna})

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
        for r in ri:
            if isinstance(r, RIRotulo):
                if r.nome in self.rotulos:
                    raise ExceptionBytecode(f"Rotulo definido duas vezes: {r.nome}")
                self.rotulos[r.nome] = len(self.instrucoes)

            elif isinstance(r, RICopia):
                self.empilhar(r.origem, r)
                self.emitir("STORE", self.posicao_de(r.destino), r)

            elif isinstance(r, RIBinaria):
                if r.operador not in OPERADORES:
                    raise ExceptionBytecode(f"Operador desconhecido: {r.operador}")
                self.empilhar(r.esquerda, r)
                self.empilhar(r.direita, r)
                self.emitir(OPERADORES[r.operador], None, r)
                self.emitir("STORE", self.posicao_de(r.destino), r)

            elif isinstance(r, RIGoto):
                self.emitir("JMP", r.rotulo, r)

            elif isinstance(r, RIIfFalse):
                self.empilhar(r.condicao, r)
                self.emitir("JMP_FALSE", r.rotulo, r)

            elif isinstance(r, RIPrint):
                self.empilhar(r.operando, r)
                self.emitir("PRINT", None, r)

            else:
                raise ExceptionBytecode(f"Registro de RI desconhecido: {type(r).__name__}")

        self.emitir("HALT")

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
            "versao": VERSAO_FORMATO,
            "instrucoes": self.instrucoes,
            "memory_types": self.memory_types,
            "source_map": self.source_map,
        }


def gerar_bytecode(ri):
    return GeradorBytecode().gerar(ri)


def salvar_bytecode(bytecode, caminho):
    with open(caminho, "w", encoding="utf-8") as arquivo:
        json.dump(bytecode, arquivo, indent=2)


def carregar_bytecode(caminho):
    with open(caminho, "r", encoding="utf-8") as arquivo:
        return json.load(arquivo)


def formatar_bytecode(bytecode):
    linhas = []
    for i, instrucao in enumerate(bytecode["instrucoes"]):
        texto = instrucao["op"]
        if "arg" in instrucao:
            arg = instrucao["arg"]
            if isinstance(arg, bool):
                arg = "true" if arg else "false"
            texto += f" {arg}"
        linhas.append(f"{i:04d}  {texto}")
    return "\n".join(linhas)
