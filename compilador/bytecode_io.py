import json


def salvar_bytecode(bytecode, caminho):
    with open(caminho, "w", encoding="utf-8") as arquivo:
        json.dump(bytecode, arquivo, indent=2)


def formatar_bytecode(bytecode):
    linhas = []
    for indice, instrucao in enumerate(bytecode["instructions"]):
        texto = instrucao["op"]
        if "arg" in instrucao:
            argumento = instrucao["arg"]
            if isinstance(argumento, bool):
                argumento = "true" if argumento else "false"
            texto += f" {argumento}"
        linhas.append(f"{indice:04d}  {texto}")
    return "\n".join(linhas)
