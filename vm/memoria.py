from .erros import ErroExecucao

class MemoriaTipada:
    def __init__(self, tipos):
        self._tipos = list(tipos)
        self._valores = [None] * len(self._tipos)


    def _validar_endereco(self,endereco, linha= None, coluna = None):
        if(type(endereco) is not int or endereco < 0 or endereco >= len(self._tipos)):
            raise ErroExecucao(f"endereço de memória inválido: {endereco}", linha, coluna)
        

    def load(self, endereco, linha=None, coluna=None):
        self._validar_endereco(endereco,linha,coluna)

        valor = self._valores[endereco]
        if valor is None:
            raise ErroExecucao(f"leitura da posição {endereco} antes da escrita", linha, coluna)
        
        return valor

    def store(self, endereco, valor, linha = None, coluna = None):
        self._validar_endereco(endereco, linha, coluna)
        tipo = self._tipos[endereco]

        compativel = ((tipo == "int" and type(valor) is int) or (tipo == "bool" and type(valor) is bool))
        if not compativel:
            raise ErroExecucao(f"tipo incompatível na posição {endereco}: esperado {tipo}", linha, coluna)

        self._valores[endereco] = valor