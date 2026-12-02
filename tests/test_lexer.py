from compilador.lexer import Lexer


def test_booleanos_distinguem_maiusculas_de_minusculas():
    tokens, diagnosticos = Lexer(
        "true false True False TRUE FALSE trueValue falseValue"
    ).scan_tokens()

    assert diagnosticos == []
    assert [(token.lexeme, token.type) for token in tokens] == [
        ("true", "KW_TRUE"),
        ("false", "KW_FALSE"),
        ("True", "IDENT"),
        ("False", "IDENT"),
        ("TRUE", "IDENT"),
        ("FALSE", "IDENT"),
        ("trueValue", "IDENT"),
        ("falseValue", "IDENT"),
        ("", "EOF"),
    ]
