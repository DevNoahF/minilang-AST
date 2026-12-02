# Trabalho Final - Compilador e Máquina Virtual MiniLang

## Integrantes

| Nome | RA |
| --- | --- |
| Noah Veri de Morais Franco | 2014803 |
| Leonardo Perin Andreozi | 1995746 |
| Gustavo Rosa de Jesus | 2012734 |
| Joaquim Pedro Augusto de Oliveira | 1993926 |

## Link do Repositório
https://github.com/DevNoahF/minilang-AST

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
| `compilador/compilacao.py` | Liga as etapas de análise e geração de código. |
| `compilador/lexer/` | Faz a leitura manual do fonte e gera os tokens. |
| `compilador/lexer/caracteres.py` | Identifica letras, números e espaços usados na leitura. |
| `compilador/parser/` | Faz a análise sintática descendente recursiva e monta a AST. |
| `compilador/models/` | Define os nós da AST, os símbolos e os registros da RI. |
| `compilador/ast_nodes.py` | Formata a AST para mostrar no terminal e nas evidências. |
| `compilador/semantica.py` | Confere nomes, escopos e tipos. |
| `compilador/regras_tipos.py` | Define os tipos aceitos por cada grupo de operadores. |
| `compilador/representacao_intermediaria.py` | Gera e mostra a representação intermediária. |
| `compilador/gerador_bytecode.py` | Traduz a RI e resolve os saltos. |
| `compilador/bytecode_io.py` | Salva o JSON e formata a listagem do bytecode. |
| `vm/` | Carrega, valida e executa o bytecode. |
| `examples/` | Guarda programas MiniLang de exemplo, inclusive os casos vazios, e um `.bc`. |
| `generated_bytecodes/` | É criada ao compilar sem `-o` e guarda os bytecodes gerados por padrão. |
| `tests/` | Contém os testes automatizados. |
| `evidencias.md` | Reúne os resultados das etapas de uma mesma compilação válida. |
| `RETROSPECTIVA.md` | Registra as decisões, dificuldades e melhorias. |

Os arquivos de `models/` guardam as estruturas de dados. A análise e a geração
de código ficam nos outros módulos. No parser, as expressões ficam em
`parser_expressoes.py`, os comandos de controle em `parser_controle.py` e as
declarações, saídas e listas de comandos em `parser_programa.py`.

Para acompanhar o código, comece pelo comando escolhido no `main.py`. Ele
chama `compilacao.py`, que faz a análise do fonte e depois gera RI e bytecode.
Na VM, `maquina.py` controla a execução, `operacoes.py` calcula as operações,
`pilha.py` guarda os operandos e `memoria.py` cuida das posições tipadas.

## Como compilar e executar

### Compilar e salvar o bytecode

```text
python main.py compile examples/programa.min
```

Sem `-o`, o compilador salva o bytecode em `generated_bytecodes/` usando o nome
do fonte. Para escolher outro caminho, use `-o`. A pasta padrão é criada
automaticamente. Para executar o arquivo gerado:

```text
python -m vm generated_bytecodes/programa.bc
```

Um caminho relativo passado em `-o` parte da pasta atual do terminal. A
compilação não inicia a VM. Para atualizar também o exemplo usado pelos testes:

```text
python main.py compile examples/programa.min -o examples/programa.bc
```

### Executar o bytecode separadamente

```text
python -m vm generated_bytecodes/programa.bc
```

Esse comando usa diretamente o pacote da VM. Ela precisa do `.bc`, mas não
precisa do fonte, da AST ou do pacote `compilador/`.
Também existe o atalho pelo programa principal:

```text
python main.py run generated_bytecodes/programa.bc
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
- Maiúsculas e minúsculas são diferentes. `True` e `False` são identificadores
  e precisam ser declarados antes do uso, como qualquer variável.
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

Nos erros de operandos, a mensagem informa a operação, os tipos exigidos e os
tipos encontrados. Por exemplo, `print(1 + true);` produz:

```text
E_OPERANDOS na linha 1, coluna 9: operador '+' exige int e int, mas recebeu int e bool
```

As operações aritméticas e de ordem exigem `int e int`, as lógicas exigem
`bool e bool`, e as igualdades aceitam `int e int` ou `bool e bool`.

A VM informa erros como divisão por zero, instrução inválida, endereço
inválido, leitura antes da escrita, tipo incompatível e pilha insuficiente.
O mapa de origem permite relacionar os erros de execução ao fonte.

Cada `print` é mostrado durante a execução. Por exemplo, em
`print(1); print(1 / 0);`, o `1` aparece e depois a execução para com o erro
de divisão por zero. A saída anterior ao erro é preservada nos comandos
`exec`, `run` e `python -m vm`.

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
python main.py compile examples/programa.min -o examples/programa.bc
python -m pytest -v
```

O primeiro comando prepara o `.bc` usado pelo teste que verifica o bloqueio
da execução de um bytecode antigo quando a compilação atual falha.

Para uma saída mais curta, use `python -m pytest -q`. O `pytest.ini` configura
os imports e usa `.pytest_aula10_tmp/` para os arquivos temporários dos testes.
Na última verificação de 02/12/2026, com Python 3.14.7 no Windows, os 272 testes
passaram. Esse resultado se refere aos casos implementados na suíte.
Também rodamos os comandos e a suíte em uma cópia limpa dos arquivos de
entrega. A VM foi conferida separadamente, usando só o pacote `vm/` e o `.bc`.

Os testes verificam o parser, os símbolos e tipos, a RI, o bytecode, a VM e
a integração. Incluem os operadores, os dois ramos de `if/else`, laços,
sombreamento, reinicialização local, estruturas aninhadas, CRLF, TAB,
programas vazios e identificadores com prefixos de palavras reservadas.
Também há casos inválidos, falhas de execução, uso do `.bc` sem o fonte e
bloqueio da execução quando a compilação atual falha. Os testes dos
diagnósticos de integração comparam fase, posição e causa, incluindo os
tipos exigidos nas mensagens de operandos incompatíveis.
Os testes também conferem as maiúsculas nos booleanos e a preservação da
saída anterior a um erro nos três modos de execução.

## Evidências

O relatório formatado está em [`evidencias.md`](./evidencias.md). Ele reúne o
fonte, tokens, AST, símbolos, RI, bytecode e saída da VM da mesma compilação.
Para refazer o registro, cole o bloco abaixo no PowerShell, na pasta do
projeto. O script salva e executa o mesmo arquivo em `generated_bytecodes/`.

```powershell
$OutputEncoding = [System.Text.UTF8Encoding]::new()
@'
import json
from pathlib import Path
from compilador.compilacao import analisar_fonte, gerar_codigo
from compilador.ast_nodes import formatar_ast
from compilador.representacao_intermediaria import formatar_representacao_intermediaria
from compilador.bytecode_io import formatar_bytecode, salvar_bytecode
from vm.carregador import carregar_bytecode
from vm.maquina import executar_bytecode

fonte = Path("examples/programa.min").read_text(encoding="utf-8")
tokens, ast, analise = analisar_fonte(fonte)
if analise is None or analise.diagnosticos:
    raise SystemExit("Use um programa sem erros para gerar as evidências.")
resultado = gerar_codigo(ast)
if resultado is None:
    raise SystemExit("Não foi possível gerar o bytecode.")
ri, bytecode = resultado
bytecode_path = Path("generated_bytecodes/programa.bc")
bytecode_path.parent.mkdir(parents=True, exist_ok=True)
salvar_bytecode(bytecode, str(bytecode_path))
saida_vm = executar_bytecode(carregar_bytecode(str(bytecode_path)))

def secao(titulo, conteudo, linguagem="text"):
    return f"## {titulo}\n\n```{linguagem}\n{conteudo.rstrip()}\n```"

tokens_md = [
    "| Tipo | Lexema | Linha | Coluna |",
    "| --- | --- | ---: | ---: |",
]
for token in tokens:
    lexema = token.lexeme if token.lexeme else "—"
    tokens_md.append(
        f"| `{token.type}` | `{lexema}` | {token.line} | {token.column} |"
    )

simbolos_md = [
    "| ID | Nome | Tipo | Escopo | Declaração |",
    "| --- | --- | --- | --- | --- |",
]
for escopo in analise.escopos:
    descricao = "Global" if escopo.pai is None else f"Bloco {escopo.id}"
    for simbolo in escopo.simbolos.values():
        simbolos_md.append(
            f"| `{simbolo.id}` | `{simbolo.nome}` | `{simbolo.tipo}` | "
            f"{descricao} | {simbolo.token.line}:{simbolo.token.column} |"
        )

secoes = [
    secao("Programa-fonte", fonte, "min"),
    "## Tokens\n\n" + "\n".join(tokens_md),
    secao("AST", formatar_ast(ast)),
    secao("AST anotada", formatar_ast(ast, anotada=True)),
    "## Símbolos e tipos\n\n" + "\n".join(simbolos_md),
    "## Diagnósticos\n\n✅ Nenhum erro léxico, sintático ou semântico.",
    secao("Representação intermediária", formatar_representacao_intermediaria(ri)),
    secao("Bytecode", formatar_bytecode(bytecode)),
]
json_bytecode = json.dumps(bytecode, indent=2, ensure_ascii=False)
secoes.append(
    "<details>\n<summary>Bytecode serializado em JSON</summary>\n\n"
    f"```json\n{json_bytecode}\n```\n\n</details>"
)
secoes.append(secao("Saída da VM", "\n".join(saida_vm)))

cabecalho = [
    "# Evidências da compilação MiniLang",
    "",
    "Registros obtidos de uma única compilação válida; a VM carregou o "
    "bytecode salvo por essa compilação.",
    "",
    "| Etapa | Arquivo ou resultado |",
    "| --- | --- |",
    "| Fonte | [`examples/programa.min`](./examples/programa.min) |",
    "| Bytecode | [`generated_bytecodes/programa.bc`](./generated_bytecodes/programa.bc) |",
    "| Saída da VM | " + ", ".join(f"`{linha}`" for linha in saida_vm) + " |",
]
documento = "\n".join(cabecalho) + "\n\n" + "\n\n".join(secoes) + "\n"
Path("evidencias.md").write_text(documento, encoding="utf-8")
print("Evidências gravadas em evidencias.md")
'@ | python -X utf8 -
```

O arquivo `evidencias.md` deve ser incluído na entrega. A presença do script
acima no README não substitui o relatório. O relatório já foi gerado para
`examples/programa.min`, com resultado `14`, e o JSON registrado corresponde
ao bytecode salvo em `generated_bytecodes/programa.bc`.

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

As evidências, os arquivos de programa vazio e bloco vazio e o bytecode de
exemplo já foram preparados. A compilação e a execução do exemplo produzem `14`.

## Arquivos para a entrega

Devem acompanhar a entrega as pastas `compilador/`, `vm/`, `tests/` e `examples/`,
o `main.py`, o `pytest.ini`, o `requirements.txt`, este README, a retrospectiva,
o `evidencias.md` e o bytecode salvo em `examples/programa.bc`, também usado
pela suíte. Ele já acompanha o projeto e pode ser atualizado com o comando
da seção de testes.

A pasta `generated_bytecodes/` é criada ao compilar sem `-o`. Não é necessário
entregar outra cópia do mesmo bytecode nessa pasta quando
`examples/programa.bc` já acompanha a entrega.

Se a entrega for pelo repositório, os arquivos necessários precisam estar no
commit enviado. Se for por arquivo compactado, use os arquivos atuais da pasta
do projeto. O `.rar` antigo que estava ao lado dela não foi atualizado nesta
conferência. Pastas de ambiente virtual, cache e o histórico `.git/` não são
necessários para executar o trabalho.

## Retrospectiva

As decisões, dificuldades e sugestões de melhoria estão em
[RETROSPECTIVA.md](RETROSPECTIVA.md).
