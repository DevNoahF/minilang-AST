class Diagnostic:
    def __init__(self, character, line, column, message):
        self.character = character
        self.line = line
        self.column = column
        self.message = message

    def __repr__(self):
        return (
            f"Diagnostic({self.character!r}, {self.line}:{self.column}, "
            f"{self.message!r})"
        )
