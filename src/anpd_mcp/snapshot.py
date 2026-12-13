"""Store do snapshot versionado da ANPD.

Carrega `data/snapshot.json` + `data/snapshot.meta.json`, valida o esquema
de cada registro (fonte, data e versão obrigatórios) e expõe as consultas
que as tools usam. O snapshot é só leitura: o servidor nunca escreve nele
em tempo de execução — a atualização é versionada e offline (ver
`data/README.md` e `scripts/update_snapshot.py`).

Teto de resposta (baseline M3): nenhuma resposta passa de 1 MB — as listas
são cortadas no limite pedido e o total é informado.
"""

from __future__ import annotations

import json
import math
import re
from datetime import date, timedelta
from pathlib import Path

from .sanitize import sanitize_value

MAX_RESPONSE_BYTES = 1_000_000
TIPOS_VALIDOS = {"sancao", "dosimetria", "consulta_publica", "guia", "estatistica", "tema_prioritario", "norma"}


# Feriados nacionais por ano (auditoria 12/12): antes a tabela só tinha
# 2026–2027 e o prazo do art. 48 saía errado fora dessa faixa (ex.: Natal
# de 2028 contava como dia útil). Agora os fixos são por regra e os móveis
# derivam da Páscoa (Computus gregoriano): Carnaval seg/ter = Páscoa-48/-47,
# Sexta-feira Santa = Páscoa-2, Corpus Christi = Páscoa+60. Só feriados
# NACIONAIS: estaduais/municipais não entram — a tool avisa.
def _pascoa(ano: int) -> date:
    a, b, c = ano % 19, ano // 100, ano % 100
    d, e = b // 4, b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    el = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * el) // 451
    mes = (h + el - 7 * m + 114) // 31
    dia = ((h + el - 7 * m + 114) % 31) + 1
    return date(ano, mes, dia)


def feriados_nacionais(ano: int) -> set[date]:
    pascoa = _pascoa(ano)
    fixos = {(1, 1), (4, 21), (5, 1), (9, 7), (10, 12), (11, 2), (11, 15), (11, 20), (12, 25)}
    moveis = {
        pascoa - timedelta(days=48),
        pascoa - timedelta(days=47),
        pascoa - timedelta(days=2),
        pascoa + timedelta(days=60),
    }
    return {date(ano, mes, dia) for mes, dia in fixos} | moveis


FERIADOS_NACIONAIS = feriados_nacionais(2026) | feriados_nacionais(2027)

# Percentual-base de referência desta ferramenta (estimativa EDUCATIVA).
# Não é a tabela oficial: a tabela oficial de valor-base está no Anexo da
# Resolução CD/ANPD nº 4/2023. O percentual é declarado na resposta.
PERCENTUAL_BASE = {"leve": 0.001, "media": 0.005, "grave": 0.01}
DESCONTO_CESSACAO = {
    "antes_procedimento": 0.75,
    "ate_instauracao": 0.50,
    "ate_primeira_instancia": 0.30,
    "sem_cessacao": 0.0,
}
TETO_POR_INFRACAO_BRL = 50_000_000.0
TETO_PERCENTUAL_FATURAMENTO = 0.02


def _data_dir() -> Path:
    return Path(__file__).resolve().parent.parent.parent / "data"


def validar_registro(registro: dict) -> list[str]:
    """Valida um registro do snapshot. Devolve a lista de problemas (vazia = OK)."""
    problemas: list[str] = []
    for campo in ("id", "tipo", "titulo", "resumo", "fonte_nome", "fonte_url", "versao"):
        if not registro.get(campo) or not isinstance(registro.get(campo), str):
            problemas.append(f"registro {registro.get('id', '?')}: campo obrigatório ausente ou inválido: {campo}")
    if registro.get("tipo") not in TIPOS_VALIDOS:
        problemas.append(f"registro {registro.get('id', '?')}: tipo inválido: {registro.get('tipo')}")
    url = str(registro.get("fonte_url", ""))
    if url and not url.startswith("https://"):
        problemas.append(f"registro {registro.get('id', '?')}: fonte_url deve ser HTTPS: {url}")
    for campo_data in ("data", "data_inicio", "data_fim"):
        data = registro.get(campo_data)
        if data in (None, ""):
            continue
        if not isinstance(data, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", data):
            problemas.append(f"registro {registro.get('id', '?')}: {campo_data} fora do formato AAAA-MM-DD: {data}")
            continue
        try:
            date.fromisoformat(data)  # 2026-99-99 tem formato, mas não existe
        except ValueError:
            problemas.append(f"registro {registro.get('id', '?')}: {campo_data} inexistente: {data}")
    for campo_lista in ("temas", "infracoes", "sancoes", "autores"):
        valor = registro.get(campo_lista)
        if valor is not None and (not isinstance(valor, list) or not all(isinstance(v, str) for v in valor)):
            problemas.append(f"registro {registro.get('id', '?')}: {campo_lista} tem que ser lista de strings")
    if registro.get("metricas") is not None and not isinstance(registro.get("metricas"), dict):
        problemas.append(f"registro {registro.get('id', '?')}: metricas tem que ser objeto")
    multa = registro.get("valor_multa_brl")
    if multa is not None and (
        isinstance(multa, bool) or not isinstance(multa, (int, float)) or not math.isfinite(multa) or multa < 0
    ):
        problemas.append(f"registro {registro.get('id', '?')}: valor_multa_brl inválido: {multa!r}")
    return problemas


def validar_snapshot(dados: dict) -> list[str]:
    """Valida o snapshot inteiro. Devolve a lista de problemas (vazia = OK)."""
    problemas: list[str] = []
    if dados.get("formato") != "anpd-mcp-snapshot/1":
        problemas.append(f"formato desconhecido: {dados.get('formato')}")
    if not dados.get("versao"):
        problemas.append("snapshot sem versao")
    registros = dados.get("registros")
    if not isinstance(registros, list) or not registros:
        return problemas + ["snapshot sem registros"]
    # Registro não-dict é problema reportado, nunca AttributeError
    # (auditoria 12/12: a coleta de ids rodava antes da checagem de tipo).
    ids = [r.get("id") for r in registros if isinstance(r, dict)]
    if len(ids) != len(set(ids)):
        problemas.append("ids duplicados no snapshot")
    for registro in registros:
        if not isinstance(registro, dict):
            problemas.append("registro não é um objeto JSON")
            continue
        problemas.extend(validar_registro(registro))
    return problemas


class SnapshotStore:
    """Acesso de leitura ao snapshot versionado."""

    def __init__(self, data_dir: Path | None = None) -> None:
        self.data_dir = data_dir or _data_dir()
        with open(self.data_dir / "snapshot.json", encoding="utf-8") as f:
            self.dados: dict = json.load(f)
        with open(self.data_dir / "snapshot.meta.json", encoding="utf-8") as f:
            self.meta: dict = json.load(f)
        problemas = validar_snapshot(self.dados)
        if problemas:
            raise ValueError("snapshot inválido: " + "; ".join(problemas))
        self.registros: list[dict] = self.dados["registros"]

    # -- consultas ------------------------------------------------------
    def buscar(self, termo: str, tipo: str | None = None, limite: int = 10) -> list[dict]:
        termo_norm = termo.strip().lower()
        achados = []
        for registro in self.registros:
            if tipo and registro.get("tipo") != tipo:
                continue
            hay = " ".join(str(registro.get(k, "")) for k in ("titulo", "resumo", "agente", "fonte_nome")).lower()
            temas_lista = registro.get("temas")
            temas = " ".join(temas_lista).lower() if isinstance(temas_lista, list) else ""
            if termo_norm in hay or termo_norm in temas:
                achados.append(registro)
        return achados[:limite]

    def sancoes(self, ano: int | None = None, setor: str | None = None, com_multa: bool | None = None) -> list[dict]:
        out = []
        for registro in self.registros:
            if registro.get("tipo") != "sancao":
                continue
            if ano and not str(registro.get("data", "")).startswith(str(ano)):
                continue
            if setor and registro.get("setor") != setor:
                continue
            multa = registro.get("valor_multa_brl")
            multa_num = multa if isinstance(multa, (int, float)) and not isinstance(multa, bool) else 0
            if com_multa is True and not multa_num > 0:
                continue
            if com_multa is False and multa_num > 0:
                continue
            out.append(registro)
        return out

    def por_tipo(self, tipo: str) -> list[dict]:
        return [r for r in self.registros if r.get("tipo") == tipo]

    def estatisticas_incidentes(self) -> dict | None:
        for registro in self.registros:
            if registro.get("id") == "estatistica-incidentes-2026":
                return registro
        return None

    def info(self) -> dict:
        # diff/fontes/aviso vêm do meta: sanitizados recursivamente (M4),
        # como qualquer outro dado devolvido (auditoria 12/12).
        return sanitize_value(
            {
                "versao": self.dados.get("versao"),
                "gerado_em": self.dados.get("gerado_em"),
                "formato": self.dados.get("formato"),
                "total_registros": len(self.registros),
                "por_tipo": self.meta.get("por_tipo", {}),
                "diff": self.meta.get("diff", {}),
                "fontes": self.meta.get("fontes", []),
                "aviso": self.dados.get("aviso"),
            }
        )


def somar_dias_uteis(inicio: date, dias: int) -> date:
    """Soma N dias úteis a partir de `inicio` (exclusive), pulando fins de semana e feriados nacionais."""
    atual = inicio
    restantes = dias
    while restantes > 0:
        atual += timedelta(days=1)
        if atual.weekday() >= 5:  # sábado/domingo
            continue
        if atual in feriados_nacionais(atual.year):
            continue
        restantes -= 1
    return atual


def calcular_dosimetria(
    classificacao: str,
    faturamento_anual_brl: float,
    reincidencia_especifica: int = 0,
    reincidencia_generica: int = 0,
    descumpriu_medida: bool = False,
    cessacao: str = "sem_cessacao",
) -> dict:
    """Estimativa EDUCATIVA da multa pelo Regulamento de Dosimetria (Res. CD/ANPD nº 4/2023).

    Fórmula declarada na resposta: valor-base = faturamento × percentual-base
    de referência; agravantes somam percentuais; atenuante de cessação
    desconta; teto = menor entre 2% do faturamento e R$ 50 milhões por
    infração. Não é parecer jurídico nem substitui a tabela oficial.
    """
    percentual = PERCENTUAL_BASE[classificacao]
    valor_base = faturamento_anual_brl * percentual
    agravante_pct = (
        min(reincidencia_especifica * 0.10, 0.40)
        + min(reincidencia_generica * 0.05, 0.20)
        + (0.20 if descumpriu_medida else 0.0)
    )
    valor_com_agravantes = valor_base * (1 + agravante_pct)
    desconto = DESCONTO_CESSACAO[cessacao]
    valor_estimado = valor_com_agravantes * (1 - desconto)
    teto = min(faturamento_anual_brl * TETO_PERCENTUAL_FATURAMENTO, TETO_POR_INFRACAO_BRL)
    valor_estimado = min(valor_estimado, teto)
    return {
        "classificacao": classificacao,
        "faturamento_anual_brl": faturamento_anual_brl,
        "valor_base_brl": round(valor_base, 2),
        "percentual_base_referencia": percentual,
        "agravante_percentual": round(agravante_pct, 4),
        "valor_com_agravantes_brl": round(valor_com_agravantes, 2),
        "desconto_cessacao_percentual": desconto,
        "valor_estimado_brl": round(valor_estimado, 2),
        "teto_legal_brl": round(teto, 2),
        "formula": (
            "valor-base = faturamento × percentual-base de referência "
            f"({percentual * 100:.1f}% para infração {classificacao}); "
            "+ agravantes (reincidência específica 10% até 40%; genérica 5% até 20%; "
            "descumprimento de medida 20%); − desconto por cessação "
            f"({desconto * 100:.0f}%); teto = min(2% do faturamento, R$ 50 milhões)."
        ),
        "aviso": (
            "ESTIMATIVA EDUCATIVA — não é parecer jurídico e não substitui a "
            "tabela oficial de valor-base do Anexo da Resolução CD/ANPD nº 4/2023. "
            "A dosimetria está em revisão pela Consulta Pública 03/2026 (encerrada em "
            "30/11/2026); a régua pode mudar. Consulte um advogado ou o encarregado "
            "de dados antes de decidir."
        ),
    }


def resumir_registro(registro: dict) -> dict:
    """Versão enxuta e sanitizada de um registro para a resposta da tool."""
    campos = [
        "id",
        "tipo",
        "titulo",
        "resumo",
        "agente",
        "setor",
        "data",
        "data_aproximada",
        "valor_multa_brl",
        "infracoes",
        "sancoes",
        "data_inicio",
        "data_fim",
        "status",
        "audiencia",
        "autores",
        "temas",
        "metricas",
        "eixo",
        "fonte_nome",
        "fonte_url",
        "versao",
    ]
    out = {}
    for campo in campos:
        if campo in registro and registro[campo] not in (None, "", [], {}):
            valor = registro[campo]
            out[campo] = sanitize_value(valor)
    return out


def cortar_resposta(texto: str) -> str:
    """Aplica o teto de resposta (M3): o TOTAL (com o sufixo) nunca passa de 1 MB."""
    encoded = texto.encode("utf-8")
    if len(encoded) <= MAX_RESPONSE_BYTES:
        return texto
    sufixo = "\n\n[resposta cortada no teto de 1 MB (M3)]"
    limite = MAX_RESPONSE_BYTES - len(sufixo.encode("utf-8"))
    return encoded[:limite].decode("utf-8", errors="ignore") + sufixo
