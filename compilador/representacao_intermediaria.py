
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
    ExceptionRepresentacaoIntermediaria,
)


InstrucaoRI = Union[
    InstrucaoCopia,
    InstrucaoBinaria,
    InstrucaoImprimir,
]


def gerar_representacao_intermediaria(programa: Programa):
    if not isinstance(programa, Programa):
        raise ExceptionRepresentacaoIntermediaria(
            "A entrada deve ser um no Programa da AST"
        )
    if not isinstance(programa.itens, list):
        raise ExceptionRepresentacaoIntermediaria(
            "Os itens do Programa da AST devem ser uma lista"
        )

    instrucoes = []
    simbolos = {}
    contador = 0

    def gerar_expressao(no):
        nonlocal contador #permite modificar a variável extern
        
        if isinstance(no, Inteiro):
            return Operando(no.valor)
        
        if isinstance(no, VariavelAST):
            if no.nome not in simbolos:
                token = no.token
                raise ExceptionSemantica(
                    f"Variável não declarada: {no.nome}",
                    token.line if token is not None else None,
                    token.column if token is not None else None,
                )

            return Operando(simbolos[no.nome])

        if isinstance(no, Binaria):
            if no.operador not in {"+", "-", "*", "/"}:
                token = no.token
                raise ExceptionRepresentacaoIntermediaria(
                    f"Operador não suportado: {no.operador}",
                    token.line if token is not None else None,
                    token.column if token is not None else None,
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

        token = getattr(no, "token", None)
        raise ExceptionRepresentacaoIntermediaria(
            f"Expressão desconhecida: {type(no).__name__}",
            token.line if token is not None else None,
            token.column if token is not None else None,
        )

    for item in programa.itens:

        if isinstance(item, Declaracao):
            if item.nome in simbolos:
                token = item.token
                raise ExceptionSemantica(
                    f"Variável já declarada: {item.nome}",
                    token.line if token is not None else None,
                    token.column if token is not None else None,
                )

            destino = f"s{len(simbolos)}"
            simbolos[item.nome] = destino

            instrucoes.append(
                InstrucaoCopia(destino, Operando(0))
            )

        elif isinstance(item, Atribuicao):
            if item.nome not in simbolos:
                token = item.token
                raise ExceptionSemantica(
                    f"Variável não declarada: {item.nome}",
                    token.line if token is not None else None,
                    token.column if token is not None else None,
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
            token = getattr(item, "token", None)
            raise ExceptionRepresentacaoIntermediaria(
                f"Instrução desconhecida: {type(item).__name__}",
                token.line if token is not None else None,
                token.column if token is not None else None,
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
            raise ExceptionRepresentacaoIntermediaria(
                f"Instrução de RI desconhecida: {type(instrucao).__name__}"
            )

    return "\n".join(linhas)


def formatar_operando(operando):
    if not isinstance(operando, Operando):
        raise ExceptionRepresentacaoIntermediaria("Operando de RI inválido")

    if type(operando.valor) is int:
        return str(operando.valor)

    if isinstance(operando.valor, str):
        return operando.valor

    raise ExceptionRepresentacaoIntermediaria(
        f"Valor de operando inválido: {type(operando.valor).__name__}"
    )
