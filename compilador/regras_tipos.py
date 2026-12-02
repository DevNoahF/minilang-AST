ARITMETICOS = ("+", "-", "*", "/")
RELACIONAIS = ("<", "<=", ">", ">=")
IGUALDADE = ("==", "!=")
LOGICOS = ("AND", "OR")


def tipo_resultado(operador, esquerda, direita):
    inteiros = esquerda == "int" and direita == "int"
    booleanos = esquerda == "bool" and direita == "bool"

    if operador in ARITMETICOS and inteiros:
        return "int"
    if operador in RELACIONAIS and inteiros:
        return "bool"
    if operador in IGUALDADE and esquerda == direita:
        return "bool"
    if operador in LOGICOS and booleanos:
        return "bool"
    return None


def tipos_esperados(operador):
    if operador in ARITMETICOS or operador in RELACIONAIS:
        return "int e int"
    if operador in LOGICOS:
        return "bool e bool"
    return "int e int ou bool e bool"
