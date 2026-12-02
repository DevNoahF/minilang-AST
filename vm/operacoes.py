from .erros import ErroExecucao


OPERACOES_INTEIRAS = ("ADD", "SUB", "MUL", "DIV", "LT", "LE", "GT", "GE")
OPERACOES_IGUALDADE = ("EQ", "NE")
OPERACOES_LOGICAS = ("AND", "OR")
OPERACOES_BINARIAS = (
    OPERACOES_INTEIRAS + OPERACOES_IGUALDADE + OPERACOES_LOGICAS
)


def _nome_tipo(valor):
    if type(valor) is bool:
        return "bool"

    if type(valor) is int:
        return "int"

    return type(valor).__name__


def _exigir_int(opcode, esquerda, direita, linha, coluna):
    if type(esquerda) is not int or type(direita) is not int:
        raise ErroExecucao(
            f"{opcode} exige int e int, encontrados "
            f"{_nome_tipo(esquerda)} e {_nome_tipo(direita)}",
            linha, coluna,
        )


def _dividir_inteiros(esquerda, direita):
    quociente = abs(esquerda) // abs(direita)
    if (esquerda < 0) != (direita < 0):
        return -quociente
    return quociente

def aplicar_operacao(opcode, esquerda, direita, linha=None, coluna=None):
    if opcode in OPERACOES_INTEIRAS:
        _exigir_int(opcode, esquerda, direita, linha, coluna)

        if opcode == "ADD":
            return esquerda + direita
        if opcode == "SUB":
            return esquerda - direita
        if opcode == "MUL":
            return esquerda * direita

        if opcode == "DIV":
            if direita == 0:
                raise ErroExecucao("divisão por zero", linha, coluna)
            return _dividir_inteiros(esquerda, direita)

        if opcode == "LT":
            return esquerda < direita
        if opcode == "LE":
            return esquerda <= direita
        if opcode == "GT":
            return esquerda > direita
        return esquerda >= direita

    if opcode in OPERACOES_IGUALDADE:
        tipos_validos = type(esquerda) in (int, bool)
        mesmo_tipo = type(esquerda) is type(direita)
        if not tipos_validos or not mesmo_tipo:
            raise ErroExecucao(
                f"{opcode} exige dois valores do mesmo tipo, encontrados "
                f"{_nome_tipo(esquerda)} e {_nome_tipo(direita)}",
                linha, coluna,
            )
        if opcode == "EQ":
            return esquerda == direita
        return esquerda != direita

    if opcode in OPERACOES_LOGICAS:
        if type(esquerda) is not bool or type(direita) is not bool:
            raise ErroExecucao(
                f"{opcode} exige bool e bool, encontrados "
                f"{_nome_tipo(esquerda)} e {_nome_tipo(direita)}",
                linha, coluna,
            )

        if opcode == "AND":
            return esquerda and direita
        return esquerda or direita

    raise ErroExecucao(f"instrução inválida: {opcode}", linha, coluna)
