# Trabalho Final - Compilador e Máquina Virtual MiniLang

## Integrantes

| Nome | RA |
| --- | --- |
| Noah Veri de Morais Franco | 2014803 |
| Leonardo Perin Andreozi | 1995746 |
| Gustavo Rosa de Jesus | 2012734 |
| Joaquim Pedro Augusto de Oliveira | 1993926 |

## Sobre o trabalho

Neste trabalho, continuamos o desenvolvimento da MiniLang das atividades
anteriores. O objetivo foi juntar as etapas de um compilador e criar uma
máquina virtual capaz de executar o bytecode gerado.

O funcionamento ficou assim:

```text
Arquivo .min -> Lexer -> Parser -> AST -> Análise semântica
            -> RI -> Bytecode -> Máquina virtual -> Saída
```

O compilador verifica o programa e faz a tradução. A VM executa as instruções
do bytecode usando um contador de instruções, uma pilha e uma memória tipada.
Também é possível salvar o bytecode e executá-lo depois, sem o arquivo `.min`.

## Ambiente e dependências

A verificação do projeto foi feita no Windows, com Python 3.14.7. Não usamos
bibliotecas externas para compilar e executar os programas. Os módulos de
arquivos, argumentos e JSON fazem parte da biblioteca padrão do Python.
Para os testes, usamos `pytest`, listado em `requirements.txt`.

Abra o terminal na pasta `minilang-AST` e instale a dependência dos testes:

```text
python -m pip install -r requirements.txt
```

Os comandos abaixo usam caminhos relativos a essa pasta. Não é necessário
configurar caminhos específicos do computador dos integrantes.

## Organização dos arquivos

| Arquivo ou pasta | Para que serve |
| --- | --- |
| `main.py` | Reúne os comandos de compilação, execução e inspeção. |
| `compilador/lexer/` | Faz a leitura manual do fonte e gera os tokens. |
| `compilador/parser/` | Faz a análise sintática descendente recursiva e monta a AST. |
| `compilador/ast_nodes.py` e `compilador/models/` | Definem os nós e os registros usados nas etapas. |
| `compilador/semantica.py` | Confere nomes, escopos e tipos. |
| `compilador/representacao_intermediaria.py` | Gera e mostra a representação intermediária. |
| `compilador/gerador_bytecode.py` | Traduz a RI e resolve os saltos. |
| `compilador/bytecode_io.py` | Salva o JSON e formata a listagem do bytecode. |
| `vm/` | Carrega, valida e executa o bytecode. |
| `examples/` | Guarda programas MiniLang de exemplo, inclusive os casos vazios, e um `.bc`. |
| `generated_bytecodes/` | É criada ao compilar sem `-o` e guarda os bytecodes gerados por padrão. |
| `tests/` | Contém os testes automatizados. |
| `RETROSPECTIVA.md` | Registra as decisões, dificuldades e melhorias. |

## Como compilar e executar

### Compilar e salvar o bytecode

```text
python main.py compile examples/programa.min -o examples/programa.bc
```

Com `-o`, escolhemos onde salvar o bytecode. Sem essa opção, o compilador
usa o nome do fonte com a extensão `.bc` e salva na pasta `generated_bytecodes/`,
dentro da pasta do projeto. Por exemplo:

```text
python main.py compile examples/programa.min
python -m vm generated_bytecodes/programa.bc
```

A pasta de destino é criada automaticamente, inclusive quando usamos `-o`.
Um caminho relativo passado em `-o` parte da pasta atual do terminal.
A compilação não inicia a VM. Os comandos a seguir usam o caminho explícito
`examples/programa.bc`, escolhido no primeiro exemplo de compilação.

### Executar o bytecode separadamente

```text
python -m vm examples/programa.bc
```

Esse comando usa diretamente o pacote da VM. Ela precisa do `.bc`, mas não
precisa do fonte, da AST ou do pacote `compilador/`.
Também existe o atalho pelo programa principal:

```text
python main.py run examples/programa.bc
```

### Compilar e executar de uma vez

```text
python main.py exec examples/programa.min
```

Nesse modo, o bytecode da compilação atual é passado para a VM em memória.
O comando não salva um `.bc` e não executa um arquivo antigo que esteja na pasta.

### Inspecionar as etapas

```text
python main.py inspect examples/programa.min
```

Sem opções, são mostrados os tokens, a AST anotada, os símbolos e tipos, a RI
e o bytecode. Para escolher as etapas, use:

```text
python main.py inspect examples/programa.min --tokens --ast --symbols --ri --bc
```

Mantivemos o modo das atividades anteriores para consultar a análise semântica:

```text
python main.py examples/aula10.min
```

Esse último comando mostra tabelas, AST anotada e diagnósticos; ele não executa
o programa. Para executar, é necessário usar `exec`.

## Exemplo de funcionamento

O arquivo `examples/programa.min` contém:

```text
int x;
x = 2 + 3 * 4;
print(x);
```

Depois de compilar esse fonte com o comando acima, a execução do `.bc` deve
imprimir `14`. A multiplicação é feita antes da adição.

Os outros exemplos são `aula10.min`, com erros semânticos intencionais,
`erro_sintatico.min`, com uma expressão incompleta, e `controle_fluxo.min`,
com estruturas de controle, incluindo a extensão `for`.

Também há arquivos para os casos vazios exigidos no trabalho:

- `examples/programa_vazio.min`: arquivo sem instruções.
- `examples/bloco_vazio.min`: programa que contém somente um bloco vazio.

Ambos podem ser compilados e executados normalmente. Como não têm comandos
`print`, a saída esperada é vazia.

## Regras da linguagem

- Os tipos são `int` e `bool`, sem conversão automática entre eles.
- A declaração comum não recebe inicializador: usamos `int x;` e depois `x = 2;`.
- Cada execução de uma declaração grava `0` para `int` ou `false` para `bool`.
  Dentro de um laço, a variável local é reinicializada a cada passagem.
- As operações aritméticas são `+`, `-`, `*` e `/`. A divisão inteira trunca
  em direção a zero: `(0 - 7) / 2` resulta em `-3`.
- As comparações são `<`, `<=`, `>`, `>=`, `==` e `!=`.
  Comparações e igualdades encadeadas no mesmo nível são rejeitadas.
- `AND` e `OR` trabalham com booleanos e avaliam os dois operandos, sem
  curto-circuito. Os literais previstos no enunciado são `true` e `false`.
- A precedência, da menor para a maior, é `OR`, `AND`, igualdade, comparação,
  adição/subtração e multiplicação/divisão. Parênteses alteram o agrupamento.
- `print` escreve um valor por linha. Booleanos saem como `true` ou `false`.
- `if`, `else` e `while` usam blocos com chaves; as condições precisam ser `bool`.
- Um bloco cria um escopo. Uma variável local pode ter o mesmo nome de uma
  externa, mas a redeclaração no mesmo escopo é um erro.
- Comentários começam com `//`. Espaços, TAB e quebras de linha são descartados,
  mas continuam sendo contados para informar a posição dos tokens.

## Erros e resultado dos comandos

Erros léxicos, sintáticos e semânticos bloqueiam a geração de novo bytecode e
a execução integrada. O lexer continua procurando símbolos inválidos até o
fim do fonte. O parser pode parar no primeiro erro, e a análise semântica
reúne os erros independentes encontrados na AST.

Os diagnósticos informam a linha e a coluna. Na análise semântica, verificamos
nomes não declarados, redeclarações, operandos incompatíveis, atribuições de
tipos diferentes e condições que não são booleanas.

A VM informa erros como divisão por zero, instrução inválida, endereço
inválido, leitura antes da escrita, tipo incompatível e pilha insuficiente.
O mapa de origem permite relacionar os erros de execução ao fonte.

O código de saída é `0` em caso de sucesso, `1` para erros de compilação ou
da VM e `2` para problemas de uso, leitura do fonte ou gravação do bytecode.
No modo `exec`, a saída normal fica separada dos diagnósticos, enviados
para `stderr`.

## Formato do bytecode

Usamos JSON no arquivo `.bc`. A extensão identifica o artefato, mas seu
conteúdo continua sendo texto estruturado. Os quatro campos são:

| Campo | Conteúdo |
| --- | --- |
| `version` | Número inteiro `1`, que identifica a versão do formato. |
| `instructions` | Lista ordenada de objetos com `op` e, quando necessário, `arg`. |
| `memory_types` | Lista com `int` ou `bool` para cada posição de memória. |
| `source_map` | Objeto que liga índices de instruções a `line` e `column` do fonte. |

Por exemplo, este bytecode imprime `2`:

```json
{
  "version": 1,
  "instructions": [
    {"op": "PUSH_INT", "arg": 2},
    {"op": "PRINT"},
    {"op": "HALT"}
  ],
  "memory_types": [],
  "source_map": {
    "0": {"line": 1, "column": 7},
    "1": {"line": 1, "column": 1}
  }
}
```

Os índices das instruções e da memória começam em zero. As chaves do mapa
são strings por causa do JSON. Uma instrução sem posição de origem, como o
`HALT` acrescentado pelo gerador, pode ficar fora do mapa.

As instruções implementadas são `PUSH_INT`, `PUSH_BOOL`, `LOAD`, `STORE`,
`ADD`, `SUB`, `MUL`, `DIV`, `LT`, `LE`, `GT`, `GE`, `EQ`, `NE`, `AND`, `OR`,
`JMP`, `JMP_FALSE`, `PRINT` e `HALT`.

O gerador resolve os rótulos em duas passagens. Primeiro, monta as instruções
e registra as posições dos rótulos. Depois, substitui os destinos dos saltos
por índices absolutos. Cada símbolo e temporário recebe sua posição de memória.
A VM começa cada execução com PC igual a zero, pilha, memória e saída novas.

## Como rodar os testes

```text
python -m pytest -v
```

Para uma saída mais curta, use `python -m pytest -q`. O `pytest.ini` configura
os imports e usa `.pytest_aula10_tmp/` para os arquivos temporários dos testes.
Na verificação de 01/12/2026, com Python 3.14.7, os 253 testes passaram.
A suíte foi executada novamente após a atualização do projeto e manteve esse
resultado. Ele se refere aos casos implementados nos testes.

Os testes verificam o parser, os símbolos e tipos, a RI, o bytecode, a VM e
a integração. Incluem os operadores, os dois ramos de `if/else`, laços,
sombreamento, reinicialização local, estruturas aninhadas, CRLF, TAB,
programas vazios e identificadores com prefixos de palavras reservadas.
Também há casos inválidos, falhas de execução, uso do `.bc` sem o fonte e
bloqueio da execução quando a compilação atual falha.

## Como registrar as evidências

Para consultar as etapas no terminal, basta usar `inspect`. Para a entrega,
o enunciado pede que os registros sejam da mesma compilação válida. O bloco
abaixo pode ser colado no PowerShell, dentro da pasta do projeto. Ele compila
uma vez, salva o `.bc`, carrega esse mesmo arquivo na VM e grava os registros
em `evidencias.txt`.

```powershell
@'
import json
from contextlib import redirect_stdout
from pathlib import Path
from main import _frontend, _gerar
from compilador.ast_nodes import formatar_ast
from compilador.semantica import formatar_tabelas
from compilador.representacao_intermediaria import formatar_representacao_intermediaria
from compilador.bytecode_io import salvar_bytecode
from vm.carregador import carregar_bytecode
from vm.maquina import executar_bytecode

fonte = Path("examples/programa.min").read_text(encoding="utf-8")
tokens, ast, analise = _frontend(fonte)
if analise is None or analise.diagnosticos:
    raise SystemExit("Use um programa sem erros para gerar as evidencias.")
resultado = _gerar(ast)
if resultado is None:
    raise SystemExit("Nao foi possivel gerar o bytecode.")
ri, bytecode = resultado
salvar_bytecode(bytecode, "examples/programa.bc")

with open("evidencias.txt", "w", encoding="utf-8") as arquivo:
    with redirect_stdout(arquivo):
        print("=== FONTE ===\n" + fonte)
        print("=== TOKENS ===")
        print("\n".join(str(token) for token in tokens))
        print("=== AST ===\n" + formatar_ast(ast))
        print("=== AST ANOTADA ===\n" + formatar_ast(ast, anotada=True))
        print("=== SIMBOLOS E TIPOS ===\n" + formatar_tabelas(analise.escopos))
        print("=== RI ===\n" + formatar_representacao_intermediaria(ri))
        print("=== BYTECODE ===\n" + json.dumps(bytecode, indent=2))
        print("=== SAIDA DA VM ===")
        for linha in executar_bytecode(carregar_bytecode("examples/programa.bc")):
            print(linha)
print("Evidencias gravadas em evidencias.txt")
'@ | python -X utf8 -
```

Esse procedimento atualiza `examples/programa.bc`. O arquivo de evidências
precisa ser gerado e incluído na entrega; a presença deste comando no README
não substitui o arquivo.

## Contribuições individuais

Mantivemos a divisão de tarefas registrada no projeto:

- **Noah Veri de Morais Franco:** geração da RI a partir da AST anotada,
  incluindo atribuições, operações, rótulos, desvios e `print`, e testes da RI.
- **Gustavo Rosa de Jesus:** geração do bytecode em duas passagens, resolução
  de rótulos, serialização do `.bc` e testes do bytecode.
- **Leonardo Perin Andreozi:** VM de pilha, contador de instruções, memória
  tipada, operações, erros de execução e testes da VM.
- **Joaquim Pedro Augusto de Oliveira:** integração no `main.py`, comandos
  `compile`, `run`, `exec` e `inspect`, bloqueio após erros, testes de integração,
  documentação e organização dos entregáveis.

## Código reaproveitado

Reaproveitamos o lexer manual do trabalho anterior do grupo, o parser
descendente recursivo da Aula 09 e a análise semântica da Aula 10. Essa base
inclui código fornecido pelo professor nas atividades anteriores.
As partes foram adaptadas para trabalhar com as novas etapas.

O lexer percorre os caracteres manualmente. Não usamos geradores de lexer ou
parser, expressões regulares ou `split` para substituir essa varredura.
A execução acontece na VM, sem usar `eval`, a função `exec` do Python ou
interpretação direta da AST. O subcomando chamado `exec` é apenas o nome
escolhido para compilar e executar.

## Limitações e pontos conhecidos

Não há suporte a funções, chamadas, retorno, vetores, strings, entrada de
dados, `break`, `continue`, operadores unários, otimizações, código nativo
ou interface gráfica. Esses recursos estão fora do escopo obrigatório.
Não tratamos overflow de inteiros nem temos limite de passos para laços
infinitos. O `for` foi mantido como extensão das atividades anteriores.

Na revisão de 01/12/2026, ainda ficaram estes pontos para a entrega:

- O lexer aceita `True` e `False` como booleanos. Isso difere da especificação
  que distingue maiúsculas de minúsculas e precisa ser ajustado.
- É necessário gerar as evidências e montar o pacote final com os arquivos
  atuais. O `.rar` que estava ao lado da pasta do projeto é de uma versão antiga.

## Retrospectiva

As decisões, dificuldades e sugestões de melhoria estão em
[RETROSPECTIVA.md](RETROSPECTIVA.md).
