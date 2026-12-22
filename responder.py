"""Roda as checagens, as consultas e a bateria, e escreve as respostas em markdown.

Uso: python responder.py               (dados completos -> RESPOSTAS.md)
     python responder.py --amostra     (amostra -> RESPOSTAS_AMOSTRA.md)

O CI regera o arquivo da amostra e falha se ele mudar: é a prova de que o código
publicado é o que produz os números.
"""

import sys
from decimal import Decimal

import banco
import bateria
from titulos import titulo


def cabecalho(sql: str) -> str:
    linhas = [linha[2:].strip() for linha in sql.splitlines() if linha.startswith("--")]
    return " ".join(linhas)


def formatar(valor) -> str:
    """Número no jeito brasileiro. Milhar só a partir de 10 mil, para o ano 2026 não virar 2.026."""
    if valor is None:
        return ""
    if isinstance(valor, float | Decimal):
        inteiro, _, decimal = str(valor).partition(".")
        return f"{inteiro},{decimal or '0'}"
    if isinstance(valor, int) and abs(valor) >= 10000:
        return f"{valor:,}".replace(",", ".")
    return str(valor).replace("|", "/").strip()


def tabela(colunas: list[str], linhas: list[tuple]) -> str:
    saida = ["| " + " | ".join(titulo(c) for c in colunas) + " |", "|" + "---|" * len(colunas)]
    saida += ["| " + " | ".join(formatar(v) for v in linha) + " |" for linha in linhas]
    return "\n".join(saida)


def de_pandas(df) -> str:
    return tabela(list(df.columns), [tuple(getattr(v, "item", lambda v=v: v)() for v in linha) for linha in df.to_records(index=False)])


def gerar(amostra: bool) -> str:
    con = banco.abrir(amostra)
    origem = (
        "Amostra: todas as usinas, só no dia 15 de cada mês. **Não cite estes números**: servem ao CI."
        if amostra
        else "Série completa do ONS, com os arquivos listados em [dados/versoes.csv](dados/versoes.csv)."
    )
    opcao = " --amostra" if amostra else ""
    partes = [f"# Respostas\n\n{origem} Não edite à mão: regere com `python responder.py{opcao}`."]
    partes.append(
        "## Qualidade dos dados\n\nLinhas que cada checagem encontrou.\n\n"
        + tabela(["checagem", "linhas"], [(f"`{n}`", q) for n, q in banco.checar(con).items()])
    )
    for arquivo in sorted((banco.RAIZ / "consultas").glob("*.sql")):
        sql = arquivo.read_text(encoding="utf-8")
        r = con.execute(sql)
        colunas = [c[0] for c in r.description]
        partes.append(
            f"## {arquivo.stem.replace('_', ' ')}\n\n{cabecalho(sql)}\n\n"
            f"[SQL](consultas/{arquivo.name})\n\n{tabela(colunas, r.fetchall())}"
        )
    partes.append(
        "## 11 receita da bateria\n\nPergunta: quanto 1 MW de bateria de 4 horas no Nordeste ganharia por ano "
        "só com energia que seria cortada? Valores em R$ mil por MW, levados para 365 dias. O investimento máximo supõe juros de 10% ao ano, 15 anos de vida e operação de 4% do investimento ao ano, já com a reposição de capacidade.\n\n"
        "[Código](bateria.py)\n\n" + de_pandas(bateria.receita_por_ano(con))
        + "\n\nQuanto pagar depende dos anos que se espera repetir. Investimento máximo em R$ por kWh, com três taxas de juros:\n\n"
        + de_pandas(bateria.cenarios(con))
        + "\n\nE com outros custos? Mesma receita média, juros de 10%:\n\n"
        + de_pandas(bateria.custos(con))
        + "\n\nA receita depende de poucos dias?\n\n"
        + de_pandas(bateria.concentracao(con))
        + "\n\nE se a venda começasse em outra hora? Receita da regra fixa em R$ mil por MW:\n\n"
        + de_pandas(bateria.horario_de_venda(con))
    )
    partes.append(
        "## 12 saturação\n\nPergunta: quantos GW de bateria seriam necessários para acabar com a sobra do "
        "Nordeste em 2026?\n\n[Código](bateria.py)\n\n" + de_pandas(bateria.saturacao(con))
    )
    return "\n\n".join(partes) + "\n"


if __name__ == "__main__":
    amostra = "--amostra" in sys.argv
    destino = banco.RAIZ / ("RESPOSTAS_AMOSTRA.md" if amostra else "RESPOSTAS.md")
    destino.write_text(gerar(amostra), encoding="utf-8", newline="\n")
    print(f"{destino.name} gravado")
