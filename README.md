# MiniLang: compilador para bytecode e máquina virtual

- Noah Veri de Morais Franco - 2014803
- Leonardo Perin Andreozi - 1995746
- Gustavo Rosa de Jesus - 2012734
- Joaquim Pedro Augusto de Oliveira - 1993926

O compilador lê um programa MiniLang (`.min`), faz as análises léxica, sintática
e semântica, gera uma representação intermediária (RI) e a traduz para bytecode
(`.bc`). A máquina virtual de pilha lê o `.bc` e executa o programa. O lexer e o
parser foram reaproveitados dos trabalhos anteriores do grupo (parser da Aula 09
e análise semântica da Aula 10) e estendidos.

## Organização

- `compilador/`: lexer, parser, AST, análise semântica, diagnósticos, RI e
  gerador de bytecode.
- `vm/`: máquina virtual de pilha.
- `tests/`: testes automatizados.
- `examples/`: exemplos, incluindo `aula10.min` (slide 41) e `programa.min`
  com seu `programa.bc`.
- `main.py`: ponto de entrada (compilar, executar, inspecionar).

## Executar

Com Python 3 instalado, abra o terminal na pasta `minilang-AST`.

Compilar e gerar o `.bc`:

```text
python main.py compile examples/programa.min -o examples/programa.bc
```

Sem `-o`, o `.bc` recebe o nome do `.min`.

Executar um `.bc` sozinho. Só a VM é usada, sem o fonte, a AST ou o compilador:

```text
python main.py run examples/programa.bc
```

Compilar e executar:

```text
python main.py exec examples/programa.min
```

Inspecionar as etapas. Sem opções mostra todas:

```text
python main.py inspect examples/programa.min
python main.py inspect examples/programa.min --tokens --ast --symbols --ri --bc
```

Qualquer erro léxico, sintático ou semântico impede a geração do bytecode e a
execução. O código de saída é `1` nesse caso e também quando a VM encontra um
erro de execução (divisão por zero, por exemplo). Sem erros, é `0`.

## Análise sintática e semântica

Para ver só as tabelas de símbolos, a AST anotada e os diagnósticos:

```text
python main.py examples/aula10.min
```

No exemplo da Aula 10, as tabelas contêm:

```text
Escopo 0 (global)
  s0  total  int  1:5
Escopo 1 (bloco, pai: 0)
  s1  limite  int  4:9
  s2  acima  bool  5:10
```

Cada `s` identifica uma declaração. Por exemplo, na AST anotada,
`VariavelAST(total) -> s0: int` quer dizer que aquele uso de `total` aponta para
a declaração da linha 1. `Binaria(>): bool` indica o tipo da comparação.
Nos filhos de uma operação binária, `E` é o operando à esquerda e `D` à direita.

Os quatro erros do exemplo são:

```text
E_OPERANDOS na linha 8, coluna 20: operador '+' não aceita int e bool
E_ATRIBUICAO na linha 9, coluna 5: 'total' é int, mas a expressão é bool
E_NOME na linha 11, coluna 7: 'acima' não declarado neste ponto
E_REDECLARACAO na linha 12, coluna 5: 'total' já declarado em 1:5
```

Um erro semântico não interrompe a busca pelos próximos erros.

### Regras principais

- Cada declaração entra somente no escopo atual. Declarar de novo no mesmo
  escopo é erro; a primeira declaração continua valendo.
- Para usar uma variável, a busca começa no escopo atual e segue para os pais.
  Ao sair de um bloco, a tabela dele continua na saída, mas deixa de participar
  da busca. Assim, uma declaração interna pode ocultar uma externa.
- `int` e `bool` são tipos distintos. `+`, `-`, `*` e `/` exigem dois `int` e
  retornam `int`. `<`, `<=`, `>` e `>=` exigem dois `int` e retornam `bool`.
  `==` e `!=` exigem operandos do mesmo tipo. `AND` e `OR` exigem dois `bool`.
- `print` aceita `int` ou `bool`. Condições de `if`, `while` e `for` devem ser
  `bool`. São aceitos `true` e `false` (também `True` e `False`).
- Uma expressão com erro recebe tipo `ERRO`. Isso evita repetir o mesmo
  diagnóstico numa atribuição, sem esconder outros erros independentes.

O parser também reconhece blocos, `if`/`else`, `while` e `for`:

```text
python main.py examples/controle_fluxo.min
```

### Exemplo de erro sintático

```text
python main.py examples/erro_sintatico.min
```

A entrada `print(2 + );` interrompe a análise no primeiro erro e informa:

```text
Erro sintatico na linha 1, coluna 11: encontrado RPAREN (')'); esperado: INT_LITERAL, IDENT, LPAREN, KW_TRUE, KW_FALSE
```

## Bytecode

O `.bc` é o arquivo serializado com os quatro campos da Seção F do enunciado:
versão do formato, lista de instruções, tipos da memória e mapa de origem
(instrução para linha e coluna do fonte). A VM lê somente esse arquivo, começa
cada execução com PC, pilha e memória novos e não depende do compilador.

## Evidências

Para gerar as evidências de uma mesma compilação válida (tokens, AST, símbolos
e tipos, RI, bytecode e saída da VM):

```text
python main.py inspect examples/programa.min > evidencias.txt
python main.py exec examples/programa.min >> evidencias.txt
```

## Testes

```text
python -m pip install -r requirements.txt
python -m pytest -v
```

Também é possível executar `pytest -v`; o `pytest.ini` configura os imports.
A pasta `.pytest_aula10_tmp/` é exclusiva dos testes e recriada a cada execução.

Há testes para cada componente (lexer, parser, semântica, RI, bytecode e VM) e
`tests/test_integracao.py`, que roda o fluxo completo pelo `main.py` e cobre os
casos da Seção G do enunciado: programas válidos, erros léxicos, sintáticos e
semânticos, falhas de execução, `compile` seguido de `run` sem o fonte e
bloqueio da execução quando a compilação falha.

## Contribuições individuais

- **Noah Veri de Morais Franco:** geração da representação intermediária a
  partir da AST anotada (atribuições, operações, rótulos, desvios e `print`) e
  testes da RI.
- **Gustavo Rosa de Jesus:** geração do bytecode em duas passagens, resolução
  de rótulos, serialização do `.bc` e testes do bytecode.
- **Leonardo Perin Andreozi:** máquina virtual de pilha (PC, pilha e memória
  tipada), instruções da Seção F, erros de execução e testes da VM.
- **Joaquim Pedro Augusto de Oliveira:** `main.py` com `compile`, `run`, `exec`
  e `inspect`, bloqueio da execução quando há erro de compilação, testes de
  integração, arquivo `.bc` de exemplo, este README e a organização dos
  entregáveis.

## Código reaproveitado

- Lexer: trabalho anterior do grupo (lexer da MiniLang), estendido.
- Parser: Aula 09 (parser descendente recursivo), estendido.
- Análise semântica: Aula 10.
- Código base fornecido pelo professor nas aulas anteriores.

## Limitações

Seguindo o enunciado, não há suporte a funções, vetores, strings, entrada de
dados, `break`, `continue`, operadores unários nem otimizações. Overflow de
inteiros não é tratado.

## Retrospectiva

Está no arquivo `RETROSPECTIVA.md`.