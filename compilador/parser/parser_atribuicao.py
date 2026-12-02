from ..models.models_ast import Atribuicao


def atribuicao(parser, com_ponto_e_virgula=True):
    identificador = parser.expect("IDENT")
    parser.expect("ASSIGN")
    expressao = parser.expressao()
    if com_ponto_e_virgula:
        parser.expect("SEMICOLON")
    return Atribuicao(identificador.lexeme, expressao, identificador)
