from .erros import ErroExecucao
from .bytecode import validar_bytecode
from .memoria import MemoriaTipada
from .pilha import PilhaOperandos
from .operacoes import aplicar_operacao


def executar_bytecode(bytecode):
    bytecode = validar_bytecode(bytecode,permitir_opcode_desconhecido=True,)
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

        if opcode == "PUSH_INT":
            pilha.push(argumento)
            pc += 1

        elif opcode == "PRINT":
            valor = pilha.pop(linha, coluna)
            if type(valor) is bool:
                saida.append("true" if valor else "false")
            elif type(valor) is int:
                saida.append(str(valor))
            else:
                raise ErroExecucao("PRINT exige int ou bool", linha, coluna)
            pc += 1

        elif opcode == "HALT":
            return saida

        elif opcode == "PUSH_BOOL":
            pilha.push(argumento)
            pc += 1

        elif opcode in {
            "ADD",
            "SUB", 
            "MUL",
            "DIV",
            "LT", 
            "LE",
            "GT", 
            "GE", 
            "EQ", 
            "NE",
            "AND", 
            "OR",
        }:
            esquerda, direita = pilha.pop_dois(linha, coluna)
            resultado = aplicar_operacao(opcode, esquerda, direita, linha, coluna)
            pilha.push(resultado)
            pc += 1

        elif opcode == "LOAD":
            valor = memoria.load(argumento, linha, coluna)
            pilha.push(valor)
            pc += 1

        elif opcode == "STORE":
            valor = pilha.pop(linha, coluna)
            memoria.store(argumento, valor, linha, coluna)
            pc += 1

        elif opcode == "JMP":
            destino = argumento

            if type(destino) is not int or not 0 <= destino < len(instrucoes):
                raise ErroExecucao("destino de salto inválido", linha, coluna)
            pc = destino

        elif opcode == "JMP_FALSE":
            condicao = pilha.pop(linha, coluna)

            if type(condicao) is not bool:
                raise ErroExecucao("JMP_FALSE exige bool", linha, coluna)

            destino = argumento

            if type(destino) is not int or not 0 <= destino < len(instrucoes):
                raise ErroExecucao("destino de salto inválido", linha, coluna)

            pc = destino if not condicao else pc + 1

        else:
            raise ErroExecucao(
                f"instrução inválida: {opcode}",linha,coluna,)
