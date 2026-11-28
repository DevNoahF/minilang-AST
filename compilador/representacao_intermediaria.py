
from typing import Union

from .ast_nodes import (
    Atribuicao,
    Binaria,
    Declaracao,
    Inteiro,
    Programa,
    Saida,
    VariavelAST,
)

from .models.models_representacao_intermediaria import (
    InstrucaoBinaria,
    InstrucaoCopia,
    InstrucaoImprimir,
    VariavelRI as Operando,
)
from .diagnosticos import (
    ExceptionSemantica,
    erro_representacao_intermediaria,
)


InstrucaoRI = Union[
    InstrucaoCopia,
    InstrucaoBinaria,
    InstrucaoImprimir,
]


def gerar_representacao_intermediaria(programa: Programa):
    if not isinstance(programa, Programa):
        erro_representacao_intermediaria(
            "A entrada deve ser um no Programa da AST"
        )
    if not isinstance(programa.itens, list):
        erro_representacao_intermediaria(
            "Os itens do Programa da AST devem ser uma lista"
        )

    instrucoes = []
    simbolos = {}
    contador = 0

    def gerar_expressao(no):
        nonlocal contador

        if isinstance(no, Inteiro):
            return Operando(no.valor)
        
        if isinstance(no, VariavelAST):
            if no.nome not in simbolos:
                raise ExceptionSemantica(
                    f"Variável não declarada: {no.nome}"
                )

            return Operando(simbolos[no.nome])

        if isinstance(no, Binaria):
            if no.operador not in {"+", "-", "*", "/"}:
                erro_representacao_intermediaria(
                    f"Operador não suportado: {no.operador}"
                )

            esquerda = gerar_expressao(no.esquerda)
            direita = gerar_expressao(no.direita)

            contador += 1
            temporaria = f"t{contador}"

            instrucoes.append(
                InstrucaoBinaria(
                    temporaria,
                    esquerda,
                    no.operador,
                    direita
                )
            )

            return Operando(temporaria)

        erro_representacao_intermediaria(
            f"Expressão desconhecida: {type(no).__name__}"
        )

    for item in programa.itens:

        if isinstance(item, Declaracao):
            if item.nome in simbolos:
                raise ExceptionSemantica(
                    f"Variável já declarada: {item.nome}"
                )

            destino = f"s{len(simbolos)}"
            simbolos[item.nome] = destino

            instrucoes.append(
                InstrucaoCopia(destino, Operando(0))
            )

        elif isinstance(item, Atribuicao):
            if item.nome not in simbolos:
                raise ExceptionSemantica(
                    f"Variável não declarada: {item.nome}"
                )

            destino = simbolos[item.nome]
            origem = gerar_expressao(item.expressao)

            instrucoes.append(
                InstrucaoCopia(destino, origem)
            )

        elif isinstance(item, Saida):
            operando = gerar_expressao(item.expressao)

            instrucoes.append(
                InstrucaoImprimir(operando)
            )

        else:
            erro_representacao_intermediaria(
                f"Instrução desconhecida: {type(item).__name__}"
            )

    return instrucoes


def formatar_representacao_intermediaria(instrucoes):
    linhas = []

    for instrucao in instrucoes:

        if isinstance(instrucao, InstrucaoCopia):
            origem = formatar_operando(instrucao.origem)
            linhas.append(f"{instrucao.destino} = {origem}")

        elif isinstance(instrucao, InstrucaoBinaria):
            esquerda = formatar_operando(instrucao.esquerda)
            direita = formatar_operando(instrucao.direita)

            linhas.append(
                f"{instrucao.destino} = {esquerda} "
                f"{instrucao.operador} {direita}"
            )

        elif isinstance(instrucao, InstrucaoImprimir):
            operando = formatar_operando(instrucao.operando)
            linhas.append(f"PRINT {operando}")
        else:
            erro_representacao_intermediaria(
                f"Instrução de RI desconhecida: {type(instrucao).__name__}"
            )

    return "\n".join(linhas)


def formatar_operando(operando):
    if not isinstance(operando, Operando):
        erro_representacao_intermediaria("Operando de RI inválido")

    if type(operando.valor) is int:
        return str(operando.valor)

    if isinstance(operando.valor, str):
        return operando.valor

    erro_representacao_intermediaria(
        f"Valor de operando inválido: {type(operando.valor).__name__}"
    )
