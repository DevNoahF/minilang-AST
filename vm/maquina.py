from .erros import ErroExecucao
from .bytecode import validar_bytecode
from .memoria import MemoriaTipada
from .pilha import PilhaOperandos
from .operacoes import OPERACOES_BINARIAS, aplicar_operacao


def _validar_salto(destino, quantidade_instrucoes, linha, coluna):
    if type(destino) is not int or not 0 <= destino < quantidade_instrucoes:
        raise ErroExecucao("destino de salto inválido", linha, coluna)


def _formatar_saida(valor, linha, coluna):
    if type(valor) is bool:
        return "true" if valor else "false"
    if type(valor) is int:
        return str(valor)
    raise ErroExecucao("PRINT exige int ou bool", linha, coluna)


def executar_bytecode(bytecode, emitir_saida=None):
    """Executa o bytecode e permite mostrar cada saída durante a execução."""
    bytecode = validar_bytecode(bytecode, permitir_opcode_desconhecido=True)
    instrucoes = bytecode["instructions"]

    pc = 0
    pilha = PilhaOperandos()
    memoria = MemoriaTipada(bytecode["memory_types"])
    saida = []

    while True:
        if pc < 0 or pc >= len(instrucoes):
            raise ErroExecucao("contador de instruções fora do bytecode")

        instrucao = instrucoes[pc]
        opcode = instrucao["op"]
        argumento = instrucao.get("arg")

        origem = bytecode["source_map"].get(str(pc), {})

        if not isinstance(origem, dict):
            origem = {}
        linha = origem.get("line")
        coluna = origem.get("column")

        if opcode in ("PUSH_INT", "PUSH_BOOL"):
            pilha.push(argumento)

        elif opcode == "PRINT":
            valor = pilha.pop(linha, coluna)
            texto = _formatar_saida(valor, linha, coluna)
            saida.append(texto)
            if emitir_saida is not None:
                emitir_saida(texto)

        elif opcode == "HALT":
            return saida

        elif opcode in OPERACOES_BINARIAS:
            esquerda, direita = pilha.pop_dois(linha, coluna)
            resultado = aplicar_operacao(opcode, esquerda, direita, linha, coluna)
            pilha.push(resultado)

        elif opcode == "LOAD":
            valor = memoria.load(argumento, linha, coluna)
            pilha.push(valor)

        elif opcode == "STORE":
            valor = pilha.pop(linha, coluna)
            memoria.store(argumento, valor, linha, coluna)

        elif opcode == "JMP":
            _validar_salto(argumento, len(instrucoes), linha, coluna)
            pc = argumento
            continue

        elif opcode == "JMP_FALSE":
            condicao = pilha.pop(linha, coluna)

            if type(condicao) is not bool:
                raise ErroExecucao("JMP_FALSE exige bool", linha, coluna)

            _validar_salto(argumento, len(instrucoes), linha, coluna)
            if not condicao:
                pc = argumento
                continue

        else:
            raise ErroExecucao(f"instrução inválida: {opcode}", linha, coluna)

        pc += 1
