from vm.erros import ErroExecucao


def test_erro_execucao_com_posicao():
    erro = ErroExecucao("divisão por zero", 2, 9)
    assert erro.linha == 2
    assert erro.coluna == 9
    assert str(erro) == (
        "Erro de execução na linha 2, coluna 9: divisão por zero"
    )


def test_erro_execucao_sem_posicao():
    assert str(ErroExecucao("pilha insuficiente")) == (
        "Erro de execução: pilha insuficiente"
    )
