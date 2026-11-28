from .erros import ErroExecucao

class PilhaOperandos:
    def __init__(self):
        self._valores = []

    def push(self, valor):
        self._valores.append(valor)

    def pop(self, linha=None, coluna=None):
        if not self._valores:
            raise ErroExecucao("pilha insuficiente", linha, coluna)
        return self._valores.pop()

    def pop_dois(self, linha=None, coluna=None):
        if len(self._valores) <2:
            raise ErroExecucao("pilha insuficiente", linha, coluna)

        direita = self._valores.pop()
        esquerda = self._valores.pop()
        return esquerda,direita
    
    def tamanho(self):
        return len(self._valores)
