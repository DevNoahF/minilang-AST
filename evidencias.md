# Evidências da compilação MiniLang

Registros obtidos de uma única compilação válida; a VM carregou o bytecode salvo por essa compilação.

| Etapa | Arquivo ou resultado |
| --- | --- |
| Fonte | [`examples/programa.min`](./examples/programa.min) |
| Bytecode | [`generated_bytecodes/programa.bc`](./generated_bytecodes/programa.bc) |
| Saída da VM | `14` |

## Programa-fonte

```min
int x;
x = 2 + 3 * 4;
print(x);
```

## Tokens

| Tipo | Lexema | Linha | Coluna |
| --- | --- | ---: | ---: |
| `KW_INT` | `int` | 1 | 1 |
| `IDENT` | `x` | 1 | 5 |
| `SEMICOLON` | `;` | 1 | 6 |
| `IDENT` | `x` | 2 | 1 |
| `ASSIGN` | `=` | 2 | 3 |
| `INT_LITERAL` | `2` | 2 | 5 |
| `PLUS` | `+` | 2 | 7 |
| `INT_LITERAL` | `3` | 2 | 9 |
| `STAR` | `*` | 2 | 11 |
| `INT_LITERAL` | `4` | 2 | 13 |
| `SEMICOLON` | `;` | 2 | 14 |
| `KW_PRINT` | `print` | 3 | 1 |
| `LPAREN` | `(` | 3 | 6 |
| `IDENT` | `x` | 3 | 7 |
| `RPAREN` | `)` | 3 | 8 |
| `SEMICOLON` | `;` | 3 | 9 |
| `EOF` | `—` | 4 | 1 |

## AST

```text
Programa
  Declaracao(x)
  Atribuicao(x)
    Binaria(+)
      E: Inteiro(2)
      D: Binaria(*)
        E: Inteiro(3)
        D: Inteiro(4)
  Saida
    VariavelAST(x)
```

## AST anotada

```text
Programa
  Declaracao(x): int -> s0
  Atribuicao(x) -> s0
    Binaria(+): int
      E: Inteiro(2): int
      D: Binaria(*): int
        E: Inteiro(3): int
        D: Inteiro(4): int
  Saida
    VariavelAST(x) -> s0: int
```

## Símbolos e tipos

| ID | Nome | Tipo | Escopo | Declaração |
| --- | --- | --- | --- | --- |
| `s0` | `x` | `int` | Global | 1:5 |

## Diagnósticos

✅ Nenhum erro léxico, sintático ou semântico.

## Representação intermediária

```text
s0 = 0
t1 = 3 * 4
t2 = 2 + t1
s0 = t2
PRINT s0
```

## Bytecode

```text
0000  PUSH_INT 0
0001  STORE 0
0002  PUSH_INT 3
0003  PUSH_INT 4
0004  MUL
0005  STORE 1
0006  PUSH_INT 2
0007  LOAD 1
0008  ADD
0009  STORE 2
0010  LOAD 2
0011  STORE 0
0012  LOAD 0
0013  PRINT
0014  HALT
```

<details>
<summary>Bytecode serializado em JSON</summary>

```json
{
  "version": 1,
  "instructions": [
    {
      "op": "PUSH_INT",
      "arg": 0
    },
    {
      "op": "STORE",
      "arg": 0
    },
    {
      "op": "PUSH_INT",
      "arg": 3
    },
    {
      "op": "PUSH_INT",
      "arg": 4
    },
    {
      "op": "MUL"
    },
    {
      "op": "STORE",
      "arg": 1
    },
    {
      "op": "PUSH_INT",
      "arg": 2
    },
    {
      "op": "LOAD",
      "arg": 1
    },
    {
      "op": "ADD"
    },
    {
      "op": "STORE",
      "arg": 2
    },
    {
      "op": "LOAD",
      "arg": 2
    },
    {
      "op": "STORE",
      "arg": 0
    },
    {
      "op": "LOAD",
      "arg": 0
    },
    {
      "op": "PRINT"
    },
    {
      "op": "HALT"
    }
  ],
  "memory_types": [
    "int",
    "int",
    "int"
  ],
  "source_map": {
    "0": {
      "line": 1,
      "column": 5
    },
    "1": {
      "line": 1,
      "column": 5
    },
    "2": {
      "line": 2,
      "column": 11
    },
    "3": {
      "line": 2,
      "column": 11
    },
    "4": {
      "line": 2,
      "column": 11
    },
    "5": {
      "line": 2,
      "column": 11
    },
    "6": {
      "line": 2,
      "column": 7
    },
    "7": {
      "line": 2,
      "column": 7
    },
    "8": {
      "line": 2,
      "column": 7
    },
    "9": {
      "line": 2,
      "column": 7
    },
    "10": {
      "line": 2,
      "column": 1
    },
    "11": {
      "line": 2,
      "column": 1
    },
    "12": {
      "line": 3,
      "column": 1
    },
    "13": {
      "line": 3,
      "column": 1
    }
  }
}
```

</details>

## Saída da VM

```text
14
```
