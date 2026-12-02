import sys

from .diagnosticos import (
    ExceptionBytecode,
    ExceptionRepresentacaoIntermediaria,
    ExceptionSyntax,
)
from .gerador_bytecode import gerar_bytecode
from .lexer import Lexer
from .parser import Parser
from .representacao_intermediaria import gerar_representacao_intermediaria
from .semantica import AnalisadorSemantico


def analisar_fonte(fonte):
    """Devolve os tokens, a AST e o resultado da análise semântica."""
    tokens, diagnosticos = Lexer(fonte).scan_tokens()
    if diagnosticos:
        for diagnostico in diagnosticos:
            print(
                f"Erro lexico na linha {diagnostico.line}, "
                f"coluna {diagnostico.column}: {diagnostico.message}",
                file=sys.stderr,
            )
        return tokens, None, None

    try:
        ast = Parser(tokens).programa()
    except ExceptionSyntax as erro:
        print(erro, file=sys.stderr)
        return tokens, None, None

    analise = AnalisadorSemantico().analisar(ast)
    return tokens, ast, analise


def gerar_codigo(ast):
    """Traduz a AST anotada para RI e bytecode."""
    try:
        ri = gerar_representacao_intermediaria(ast)
        bytecode = gerar_bytecode(ri)
    except (ExceptionRepresentacaoIntermediaria, ExceptionBytecode) as erro:
        print(erro, file=sys.stderr)
        return None
    return ri, bytecode


def compilar(fonte):
    _, ast, analise = analisar_fonte(fonte)
    if analise is None:
        return None

    if analise.diagnosticos:
        for diagnostico in analise.diagnosticos:
            print(diagnostico, file=sys.stderr)
        return None

    return gerar_codigo(ast)
