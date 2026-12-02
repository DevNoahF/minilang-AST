import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from main import main

try:
    import compilador.representacao_intermediaria
    import compilador.gerador_bytecode
    RI_OK = True
except ImportError:
    RI_OK = False

precisa_ri = pytest.mark.skipif(not RI_OK, reason="RI ainda nao importa")

RAIZ = Path(__file__).resolve().parent.parent


def rodar(capsys, *args):
    codigo = main(["main.py", *args])
    cap = capsys.readouterr()
    return codigo, cap.out, cap.err


def salvar(tmp_path, fonte, nome="programa.min"):
    arq = tmp_path / nome
    arq.write_bytes(fonte.encode("utf-8"))
    return arq


def executar(tmp_path, capsys, fonte):
    return rodar(capsys, "exec", str(salvar(tmp_path, fonte)))


def linha_diagnostico(fase, linha, coluna, causa, codigo=None):
    prefixo = codigo if codigo is not None else f"Erro {fase}"
    return f"{prefixo} na linha {linha}, coluna {coluna}: {causa}"


def assert_diagnosticos(erro, fase, esperados):
    if fase == "semantica":
        linhas_esperadas = [
            linha_diagnostico(fase, linha, coluna, causa, codigo)
            for linha, coluna, codigo, causa in esperados
        ]
    else:
        linhas_esperadas = [
            linha_diagnostico(fase, linha, coluna, causa)
            for linha, coluna, causa in esperados
        ]
    assert erro.splitlines() == linhas_esperadas


CASOS = [
    ("print(2 + 3 * 4);", ["14"]),
    ("print((2 + 3) * 4);", ["20"]),
    ("print(10 - 3 - 2);", ["5"]),
    ("print((0 - 7) / 2);", ["-3"]),
    ("print(7 / 2);", ["3"]),
    ("print(2 - 10);", ["-8"]),
    ("print(2 / 10);", ["0"]),
    ("print(true OR false AND false);", ["true"]),
    ("print((true OR false) AND false);", ["false"]),
    ("print((1 < 2) == true);", ["true"]),
    ("print(1 < 2 == true);", ["true"]),
    ("print(1 < 2);", ["true"]),
    ("print(2 <= 2);", ["true"]),
    ("print(3 > 4);", ["false"]),
    ("print(3 >= 4);", ["false"]),
    ("print(1 == 1);", ["true"]),
    ("print(1 != 1);", ["false"]),
    ("print(true == false);", ["false"]),
    ("print(true != false);", ["true"]),
    ("print(true AND true);", ["true"]),
    ("print(false OR false);", ["false"]),
    ("int x; bool b; print(x); print(b);", ["0", "false"]),
    (
        "bool True; bool False; True = false; False = true; print(True); print(False);",
        ["false", "true"],
    ),
    ("", []),
    ("// so comentario\n", []),
    ("{}", []),
    ("{ { } }", []),
    ("if (true) { } else { }", []),
    ("while (false) { }", []),
    ("int x;\r\nx = 4;\r\nprint(x);\r\n", ["4"]),
    ("int x;\n\tx\t=\t5;\n\tprint(x);\n", ["5"]),
    ("int ANDx; ANDx = 3; bool trueValue; trueValue = true; print(ANDx); print(trueValue);", ["3", "true"]),
    ("int a; a = 1; int b; b = a + 1; print(b);", ["2"]),
    ("if (false) { print(1 / 0); }", []),
    (
        """
        bool c;
        c = true;
        if (c) { print(1); } else { print(2); }
        """,
        ["1"],
    ),
    (
        """
        bool c;
        if (c) { print(1); } else { print(2); }
        """,
        ["2"],
    ),
    (
        """
        if (false) { print(1); }
        print(9);
        """,
        ["9"],
    ),
    (
        """
        int n;
        n = 2;
        if (n == 1) { print(10); } else {
            if (n == 2) { print(20); } else { print(30); }
        }
        """,
        ["20"],
    ),
    (
        """
        int i;
        i = 5;
        while (i < 3) { print(i); i = i + 1; }
        print(i);
        """,
        ["5"],
    ),
    (
        """
        int i;
        while (i < 1) { print(i); i = i + 1; }
        """,
        ["0"],
    ),
    (
        """
        int i;
        int soma;
        i = 1;
        while (i <= 5) { soma = soma + i; i = i + 1; }
        print(soma);
        """,
        ["15"],
    ),
    (
        """
        int total;
        int i;
        i = 1;
        while (i <= 10) {
            if (i == 5) { print(i); } else { total = total + i; }
            i = i + 1;
        }
        print(total);
        """,
        ["5", "50"],
    ),
    (
        """
        int n;
        bool ativo;
        n = 2;
        ativo = true;
        while (ativo AND (n > 0)) {
            print(n);
            n = n - 1;
        }
        print(n == 0);
        """,
        ["2", "1", "true"],
    ),
    (
        """
        int n;
        bool ativo;
        n = 1;
        ativo = true;
        while (ativo AND (n > 0)) {
            print(n);
            n = n - 1;
        }
        print(n == 0);
        """,
        ["1", "true"],
    ),
    (
        """
        int x;
        x = 7;
        {
            print(x);
            bool x;
            x = true;
            print(x);
        }
        print(x);
        """,
        ["7", "true", "7"],
    ),
    (
        """
        int i;
        i = 0;
        while (i < 2) {
            int k;
            k = k + 1;
            print(k);
            i = i + 1;
        }
        """,
        ["1", "1"],
    ),
    (
        """
        { int a; a = 1; print(a); }
        { int a; print(a); }
        """,
        ["1", "0"],
    ),
    (
        """
        int x;
        x = 1;
        {
            int y;
            y = x + 1;
            {
                int z;
                z = y + 1;
                print(z);
            }
            print(y);
        }
        print(x);
        """,
        ["3", "2", "1"],
    ),
]


@precisa_ri
@pytest.mark.parametrize("fonte, esperado", CASOS)
def test_programa_valido(tmp_path, capsys, fonte, esperado):
    codigo, saida, _ = executar(tmp_path, capsys, fonte)
    assert codigo == 0
    assert saida.splitlines() == esperado


@precisa_ri
@pytest.mark.parametrize(
    "nome_arquivo",
    ["programa_vazio.min", "bloco_vazio.min"],
)
def test_arquivos_vazios_entregues_compilam_e_executam(
    tmp_path, capsys, nome_arquivo
):
    fonte = RAIZ / "examples" / nome_arquivo
    bytecode = tmp_path / f"{fonte.stem}.bc"

    codigo, _, erro = rodar(
        capsys, "compile", str(fonte), "-o", str(bytecode)
    )
    assert codigo == 0
    assert erro == ""

    codigo, saida, erro = rodar(capsys, "run", str(bytecode))
    assert codigo == 0
    assert saida == ""
    assert erro == ""


SINTATICOS = [
    (
        "print(2 + );", 1, 11,
        "encontrado RPAREN (')'); esperado: INT_LITERAL, IDENT, LPAREN, KW_TRUE, KW_FALSE",
    ),
    ("if (true) print(1);", 1, 11, "encontrado KW_PRINT ('print'); esperado: LBRACE"),
    ("int x = 2;", 1, 7, "encontrado ASSIGN ('='); esperado: SEMICOLON"),
    (
        "print(-7);", 1, 7,
        "encontrado MINUS ('-'); esperado: INT_LITERAL, IDENT, LPAREN, KW_TRUE, KW_FALSE",
    ),
    ("print(1 < 2 < 3);", 1, 13, "encontrado LESS ('<'); esperado: RPAREN"),
    (
        "print(true == false == false);", 1, 21,
        "encontrado EQUAL_EQUAL ('=='); esperado: RPAREN",
    ),
]

SEMANTICOS = [
    ("print(y);", [(1, 7, "E_NOME", "'y' não declarado neste ponto")]),
    ("print(True);", [(1, 7, "E_NOME", "'True' não declarado neste ponto")]),
    ("print(False);", [(1, 7, "E_NOME", "'False' não declarado neste ponto")]),
    (
        "int x; bool x;",
        [(1, 13, "E_REDECLARACAO", "'x' já declarado em 1:5")],
    ),
    (
        "int x; x = true;",
        [(1, 8, "E_ATRIBUICAO", "'x' é int, mas a expressão é bool")],
    ),
    (
        "print(1 == true);",
        [(1, 9, "E_OPERANDOS", "operador '==' exige int e int ou bool e bool, mas recebeu int e bool")],
    ),
    (
        "print(1 + true);",
        [(1, 9, "E_OPERANDOS", "operador '+' exige int e int, mas recebeu int e bool")],
    ),
    (
        "print(false < 2);",
        [(1, 13, "E_OPERANDOS", "operador '<' exige int e int, mas recebeu bool e int")],
    ),
    (
        "print(1 AND false);",
        [(1, 9, "E_OPERANDOS", "operador 'AND' exige bool e bool, mas recebeu int e bool")],
    ),
    (
        "if (1) { print(7); }",
        [(1, 1, "E_CONDICAO", "condição deve ser bool, mas é int")],
    ),
    (
        "if (false) { print(y); }",
        [(1, 20, "E_NOME", "'y' não declarado neste ponto")],
    ),
    (
        "z = y + 1;",
        [
            (1, 1, "E_NOME", "'z' não declarado neste ponto"),
            (1, 5, "E_NOME", "'y' não declarado neste ponto"),
        ],
    ),
]


def test_erro_lexico(tmp_path, capsys):
    codigo, saida, erro = executar(tmp_path, capsys, "@x")
    assert codigo == 1
    assert saida == ""
    assert_diagnosticos(
        erro, "lexico", [(1, 1, "simbolo invalido: '@'")]
    )


@pytest.mark.parametrize("fonte,linha,coluna,causa", SINTATICOS)
def test_erro_sintatico(tmp_path, capsys, fonte, linha, coluna, causa):
    codigo, saida, erro = executar(tmp_path, capsys, fonte)
    assert codigo == 1
    assert saida == ""
    assert_diagnosticos(erro, "sintatico", [(linha, coluna, causa)])


@pytest.mark.parametrize("fonte,esperados", SEMANTICOS)
def test_erro_semantico(tmp_path, capsys, fonte, esperados):
    codigo, saida, erro = executar(tmp_path, capsys, fonte)
    assert codigo == 1
    assert saida == ""
    assert_diagnosticos(erro, "semantica", esperados)


FONTES_COM_ERRO = (
    ["@x"]
    + [caso[0] for caso in SINTATICOS]
    + [caso[0] for caso in SEMANTICOS]
)


@pytest.mark.parametrize("fonte", FONTES_COM_ERRO)
def test_compile_com_erro_nao_gera_bc(tmp_path, capsys, fonte):
    arq = salvar(tmp_path, fonte)
    bc = tmp_path / "saida.bc"
    codigo, _, _ = rodar(capsys, "compile", str(arq), "-o", str(bc))
    assert codigo == 1
    assert not bc.exists()


def test_bc_antigo_nao_e_executado(tmp_path, capsys):
    shutil.copy(RAIZ / "examples" / "programa.bc", tmp_path / "programa.bc")
    arq = salvar(tmp_path, "print(y);")
    codigo, saida, _ = rodar(capsys, "exec", str(arq))
    assert codigo == 1
    assert saida == ""


def test_modo_antigo(tmp_path, capsys):
    ok = salvar(tmp_path, "int x; x = 1; print(x);", "ok.min")
    erro = salvar(tmp_path, "print(y);", "erro.min")
    assert rodar(capsys, str(ok))[0] == 0
    assert rodar(capsys, str(erro))[0] == 1


def test_sem_argumentos(capsys):
    codigo, _, erro = rodar(capsys)
    assert codigo == 2
    assert "Uso" in erro


def test_fonte_inexistente(tmp_path, capsys):
    codigo, _, erro = rodar(capsys, "exec", str(tmp_path / "nada.min"))
    assert codigo == 2
    assert "Erro ao ler arquivo" in erro


def test_bc_inexistente(tmp_path, capsys):
    codigo, _, erro = rodar(capsys, "run", str(tmp_path / "nada.bc"))
    assert codigo == 1
    assert erro.strip() != ""


def test_inspect_tokens_e_simbolos(tmp_path, capsys):
    arq = salvar(tmp_path, "int x;\nx = 2 + 3 * 4;\nprint(x);\n")
    codigo, saida, _ = rodar(capsys, "inspect", str(arq), "--tokens", "--symbols")
    assert codigo == 0
    assert "KW_INT" in saida and "EOF" in saida


def test_inspect_com_erro(tmp_path, capsys):
    arq = salvar(tmp_path, "int x = 2;")
    codigo, _, erro = rodar(capsys, "inspect", str(arq))
    assert codigo == 1
    assert_diagnosticos(
        erro,
        "sintatico",
        [(1, 7, "encontrado ASSIGN ('='); esperado: SEMICOLON")],
    )


@precisa_ri
def test_inspect_completo(tmp_path, capsys):
    arq = salvar(tmp_path, "int x;\nx = 2 + 3 * 4;\nprint(x);\n")
    codigo, saida, _ = rodar(capsys, "inspect", str(arq))
    assert codigo == 0
    for titulo in ("TOKENS", "AST ANOTADA", "SÍMBOLOS E TIPOS", "REPRESENTAÇÃO INTERMEDIÁRIA", "BYTECODE"):
        assert titulo in saida


@precisa_ri
@pytest.mark.parametrize(
    "fonte,coluna",
    [("print(1 / 0);", 9), ("print(false AND (1 / 0 > 0));", 20)],
)
def test_divisao_por_zero(tmp_path, capsys, fonte, coluna):
    codigo, saida, erro = executar(tmp_path, capsys, fonte)
    assert codigo == 1
    assert saida == ""
    assert_diagnosticos(
        erro, "de execução", [(1, coluna, "divisão por zero")]
    )


@pytest.mark.parametrize("modo", ["exec", "run", "vm"])
def test_saida_anterior_a_erro_e_preservada(tmp_path, capsys, modo):
    fonte = salvar(
        tmp_path,
        "print(1);\nprint(true);\nprint(1 / 0);\nprint(9);\n",
    )
    if modo == "exec":
        argumentos = ["main.py", "exec", str(fonte)]
    else:
        bytecode = tmp_path / "programa.bc"
        codigo, _, erro = rodar(
            capsys, "compile", str(fonte), "-o", str(bytecode)
        )
        assert codigo == 0
        assert erro == ""
        if modo == "run":
            argumentos = ["main.py", "run", str(bytecode)]
        else:
            argumentos = ["-m", "vm", str(bytecode)]

    resultado = subprocess.run(
        [sys.executable, "-X", "utf8", *argumentos],
        cwd=RAIZ,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=10,
    )
    assert resultado.returncode == 1
    assert resultado.stdout.splitlines() == ["1", "true"]
    assert_diagnosticos(
        resultado.stderr,
        "de execução",
        [(3, 9, "divisão por zero")],
    )


@precisa_ri
def test_compile_e_run_sem_o_fonte(tmp_path, capsys):
    fonte = salvar(tmp_path, "int x;\nx = 2 + 3 * 4;\nprint(x);\n")
    bc = tmp_path / "programa.bc"
    codigo, _, _ = rodar(capsys, "compile", str(fonte), "-o", str(bc))
    assert codigo == 0
    assert bc.stat().st_size > 0
    fonte.unlink()
    codigo, saida, _ = rodar(capsys, "run", str(bc))
    assert codigo == 0
    assert saida.splitlines() == ["14"]


@precisa_ri
def test_exec_entrega_bytecode_diretamente_a_vm(tmp_path, capsys, monkeypatch):
    import vm.carregador
    import vm.maquina

    bytecodes = []

    def executar(bytecode, emitir_saida=None):
        bytecodes.append(bytecode)
        emitir_saida("direto")
        return ["direto"]

    monkeypatch.setattr(vm.maquina, "executar_bytecode", executar)
    monkeypatch.setattr(
        vm.carregador,
        "carregar_bytecode",
        lambda *_: pytest.fail("exec não deve carregar um arquivo temporário"),
    )

    codigo, saida, erro = rodar(
        capsys, "exec", str(salvar(tmp_path, "print(1);"))
    )

    assert codigo == 0
    assert saida.splitlines() == ["direto"]
    assert erro == ""
    assert len(bytecodes) == 1
    assert bytecodes[0]["version"] == 1


@precisa_ri
def test_execucoes_isoladas(tmp_path, capsys):
    fonte = salvar(tmp_path, "int x; print(x); x = 5;")
    bc = tmp_path / "programa.bc"
    rodar(capsys, "compile", str(fonte), "-o", str(bc))
    for _ in range(2):
        codigo, saida, _ = rodar(capsys, "run", str(bc))
        assert codigo == 0
        assert saida.splitlines() == ["0"]


@precisa_ri
def test_compile_sem_saida_usa_pasta_generated_bytecodes(tmp_path, capsys, monkeypatch):
    import main as modulo_main

    pasta_bytecodes = tmp_path / "generated_bytecodes"
    monkeypatch.setattr(modulo_main, "DIRETORIO_BYTECODE", pasta_bytecodes)
    fonte = salvar(tmp_path, "print(1);")
    codigo, _, _ = rodar(capsys, "compile", str(fonte))
    assert codigo == 0
    assert (pasta_bytecodes / "programa.bc").exists()
