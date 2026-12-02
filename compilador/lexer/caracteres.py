def is_ascii_digit(caractere):
    return "0" <= caractere <= "9"


def is_ascii_letter(caractere):
    return "a" <= caractere <= "z" or "A" <= caractere <= "Z"


def is_identifier_start(caractere):
    return is_ascii_letter(caractere) or caractere == "_"


def is_identifier_part(caractere):
    return is_identifier_start(caractere) or is_ascii_digit(caractere)


def is_whitespace(caractere):
    return caractere in (" ", "\t", "\r", "\n")
