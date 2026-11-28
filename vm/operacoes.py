from .erros import ErroExecucao

def _nome_tipo(valor):
    if type(valor) is bool:
        return "bool"

    if type(valor) is int:
        return "int"

    return type(valor).__name__


def _exigir_int(opcode, esquerda, direita,linha,coluna):
    if(type(esquerda) is not int or type(direita) is not int):
        raise ErroExecucao(f"{opcode} exigee int e int encontrados {_nome_tipo(esquerda)} e {_nome_tipo(direita)},", linha,coluna)

def _dividir_inteiros(esquerda, direita):
    quociente = abs(esquerda) // abs(direita)
    negativo = (esquerda <0) != (direita< 0)
    return -quociente if negativo else quociente

def aplicar_operacao(opcode, esquerda, direita, linha = None, coluna = None):
    if opcode in ("ADD", "SUB", "MUL", "DIV", "LT", "LE", "GT", "GE"):
        _exigir_int(opcode, esquerda,direita,linha,coluna)

        if opcode == "ADD":
            return esquerda + direita 
        
        if opcode == "SUB":
            return esquerda - direita
        
        if opcode == "MUL":
            return esquerda * direita

        if opcode == "DIV":
            if direita == 0:
                raise ErroExecucao("divisão por zero", linha, coluna)
            return _dividir_inteiros(esquerda,direita)
        
        if opcode == "LT":
            return esquerda < direita
        
        if opcode == "LE":
            return esquerda <= direita
        
        if opcode == "GT":
            return esquerda > direita
        return esquerda >= direita

    if opcode in ("EQ", "NE"):
        tipos_validos = (type(esquerda) is int or type(esquerda) is bool)
        mesmo_tipo = type(esquerda) is type(direita)
        if not tipos_validos or not mesmo_tipo:
            raise ErroExecucao(f"{opcode} exige dois valorres do mesmo tipo, encontrados {_nome_tipo(esquerda)} e {_nome_tipo(direita)}",linha, coluna)
        
        return esquerda == direita if opcode == "EQ" else esquerda != direita
    
    if opcode in ("AND", "OR"):
        if type(esquerda) is not bool or type(direita) is not bool:
            raise ErroExecucao(f"{opcode} exige bool e bool, econtrados {_nome_tipo(esquerda)} e {_nome_tipo(direita)}", linha, coluna,)

        return esquerda and direita if opcode == "AND" else esquerda or direita

    raise ErroExecucao(f"instrução inválida: {opcode}", linha,coluna)