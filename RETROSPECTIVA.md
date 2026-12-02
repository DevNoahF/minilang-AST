# Retrospectiva do Trabalho Final MiniLang

## O que desenvolvemos

Neste trabalho, continuamos o compilador que já vinha sendo feito nas aulas.
A parte nova foi levar o programa até a representação intermediária e o
bytecode, além de ter uma máquina virtual para executar esse resultado.
Assim, conseguimos acompanhar o caminho do arquivo `.min` até a saída do
programa e também executar um `.bc` salvo sem precisar do fonte.

## Decisões do projeto

Reaproveitamos o lexer manual, o parser descendente recursivo e a análise
semântica das atividades anteriores. Isso manteve a ligação com o que foi
estudado nas aulas e permitiu continuar o projeto a partir da base do grupo.

Deixamos o compilador e a VM em pastas separadas, mas dentro do mesmo projeto.
O `main.py` reúne os comandos de uso, enquanto `python -m vm` permite executar
somente a máquina virtual. Essa separação ajuda a conferir se a execução
depende apenas do bytecode.

Escolhemos JSON para salvar o `.bc`, porque é simples de ler e o Python já
tem suporte a esse formato. O arquivo guarda a versão, as instruções, os
tipos da memória e as posições do fonte. A listagem textual ajuda a visualizar
o programa, mas é o JSON completo que a VM carrega.

Na atualização mais recente, a compilação sem `-o` passou a salvar os arquivos
na pasta `generated_bytecodes/`, dentro do projeto. A pasta é criada
automaticamente. A opção `-o` continua permitindo escolher outro destino,
como `examples/programa.bc`. Essa mudança separa os arquivos gerados dos
programas de exemplo e foi registrada no README.

Na RI, usamos registros para cópias, operações, rótulos, saltos e saída.
Cada variável fica ligada ao símbolo resolvido na análise semântica.
Isso permite separar duas variáveis com o mesmo nome em escopos diferentes.
Para os saltos do bytecode, usamos duas passagens: uma registra as posições
dos rótulos e a outra preenche os destinos.

No modo integrado, passamos para a VM o bytecode que acabou de ser gerado.
Com isso, um erro na compilação não faz o programa executar um arquivo antigo.
Também mantivemos os comandos de inspeção, porque eles ajudam a localizar em
qual etapa aparece um problema.

Na organização final do código, separamos as etapas da compilação em
`compilador/compilacao.py`, deixando o `main.py` com os comandos do terminal.
As estruturas continuam nos arquivos de `models/`. Também separamos as regras
de tipos e a identificação de caracteres e dividimos os métodos maiores da
semântica e da RI por tarefa. Na VM, os saltos e a formatação da saída ficaram
em funções próprias, e o avanço comum do contador ficou no fim do laço.

Depois dessa refatoração, os 261 testes continuaram passando. Também
comparamos 74 entradas antes e depois da mudança: os tokens, a AST, os
símbolos, os diagnósticos, a RI, o bytecode e os resultados permaneceram iguais.

## Dificuldades e ajustes encontrados

Um cuidado importante foi fazer todas as partes usarem o mesmo formato de
bytecode. O compilador e a VM precisam concordar sobre os nomes dos campos,
os argumentos das instruções e o mapa de origem. A versão atual do gerador
usa os campos `version`, `instructions`, `memory_types` e `source_map`.

Na revisão, encontramos regras do parser que estavam mais abertas do que a
gramática do trabalho. A declaração comum aceitava inicializador, e as
expressões aceitavam comparações e igualdades encadeadas. Esses casos foram
ajustados para serem rejeitados na análise sintática. Também foi necessário
adaptar um teste semântico que ainda usava inicializadores nas declarações.

Também completamos as mensagens de operandos incompatíveis. Além da operação
e dos tipos encontrados, elas agora mostram os tipos exigidos. Mantivemos o
código `E_OPERANDOS` e a posição do operador para seguir o formato do projeto.
Os testes foram atualizados para conferir essas informações nas operações
aritméticas, relacionais, lógicas e de igualdade.

Na conferência final, corrigimos o reconhecimento de `True` e `False`.
Essas formas agora são identificadores, e somente `true` e `false` são
literais booleanos, seguindo a distinção entre maiúsculas e minúsculas.

Também encontramos um problema na saída da VM: ela só era mostrada quando
o programa terminava sem erro. Com isso, um `print` anterior a uma divisão
por zero desaparecia. Agora os comandos do terminal mostram cada saída
durante a execução. A VM ainda devolve a lista de resultados para os testes
e as evidências.

Na VM, a ordem dos operandos precisa de atenção, principalmente em subtrações
e divisões. Como o último valor empilhado sai primeiro, a operação precisa
preservar quem é o operando esquerdo e quem é o direito. Outro cuidado foi
separar `int` de `bool`, mesmo com a relação entre esses tipos no Python.

Os laços também exigem que a condição seja calculada novamente a cada volta.
Além disso, uma declaração dentro do corpo precisa reinicializar a variável
sempre que for executada. Os testes verificam esses comportamentos e o
isolamento do estado entre duas execuções da VM.

## Divisão das tarefas

A divisão registrada foi: Noah na representação intermediária, Gustavo na
geração do bytecode, Leonardo na máquina virtual e Joaquim na integração,
nos testes do fluxo completo e na organização da entrega. As contribuições
de cada integrante estão detalhadas no README.

## O que os testes mostraram

Na primeira revisão, a suíte teve 242 testes passando e 5 falhando. Depois
dos ajustes, a verificação de 01/12/2026 teve 253 testes passando com Python
3.14.7 no Windows. Os testes ajudaram a encontrar diferenças entre a gramática
esperada e o que o parser estava aceitando.

O teste da saída padrão foi adaptado para conferir o arquivo em
`generated_bytecodes/`. Depois acrescentamos os arquivos de casos vazios e
ampliamos a conferência dos diagnósticos de integração. Eles passaram a
comparar a fase, a posição e a causa dos erros.

Na última conferência de 02/12/2026, os 272 testes passaram. O exemplo foi
recompilado e a VM imprimiu `14`. Os arquivos de programa vazio e bloco vazio
também foram conferidos: ambos terminam sem saída.

Os casos acrescentados conferem que `True` e `False` podem ser nomes de
variáveis e que o uso sem declaração gera erro semântico. Também verificam
que a saída anterior a uma falha é mantida em `exec`, `run` e na VM separada,
sem executar os comandos que aparecem depois da falha.

Repetimos a suíte em uma cópia limpa dos arquivos de entrega e o resultado
foi o mesmo. Também executamos a VM em uma pasta com apenas seu pacote e o
bytecode, para conferir o uso independente do compilador e do fonte.

Durante as revisões, o `.bc` de exemplo também precisou ser gerado novamente.
Ele é usado por um dos testes de integração. Por isso, o README agora inclui
o comando para prepará-lo antes de rodar a suíte.

## Conferência da entrega

As evidências já estão em `evidencias.md`, com as etapas de uma única
compilação válida e a saída da VM. Os exemplos vazios e o bytecode de exemplo
também foram preparados.

Os ajustes de maiúsculas nos booleanos e de saída anterior a um erro foram
concluídos e têm casos de teste para evitar que esses problemas voltem.

Para a entrega, os documentos e bytecodes preparados precisam acompanhar o
código. Se usarmos o repositório, esses arquivos devem entrar no commit
enviado. Se usarmos um arquivo compactado, precisamos montar um novo com os
arquivos atuais, porque o `.rar` antigo não foi atualizado.

## Possíveis melhorias

Uma melhoria seria ter um comando próprio para salvar todas as evidências
de uma única compilação. Isso evitaria fazer esse registro por um bloco de
Python separado e ajudaria a manter fonte, bytecode e saída correspondentes.

Outra melhoria seria acrescentar mais casos de fronteira ao lexer, incluindo
variações de maiúsculas e minúsculas. Também seria útil colocar um limite de
passos na VM para facilitar testes com laços infinitos.

Para continuar o projeto depois da entrega, seria possível melhorar a
recuperação de erros sintáticos e estudar otimizações na RI. Funções,
vetores e outros recursos maiores ficariam para uma próxima etapa.

## Aprendizado

O projeto ajudou a relacionar as etapas vistas nas aulas. A tabela de símbolos
e os tipos não servem só para mostrar erros: eles também dão as informações
necessárias para gerar a RI e reservar a memória. O bytecode faz a ligação
entre o compilador e a VM, e os testes ajudam a conferir se essa ligação
preserva o comportamento do programa.
