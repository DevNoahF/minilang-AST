class ErroExecucao(Exception):
    def __init__(self, mensagem, linha=None, coluna=None):
        self.mensagem = mensagem
        self.linha = linha
        self.coluna = coluna
        super().__init__(mensagem)

    def __str__(self):
        if self.linha is not None and self.coluna is not None:
            return (
                f"Erro de execução na linha {self.linha}, "
                f"coluna {self.coluna}: {self.mensagem}"
            )

        return f"Erro de execução: {self.mensagem}"


class ErroBytecode(Exception):
    """Bytecode ausente, malformado ou incompatível com a versão suportada."""
