"""Implementações das tools MCP (lógica pura, sem acoplamento ao protocolo).

Cada função recebe argumentos já validados (Pydantic, M1), respeita o
rate limit da tool (M2), aplica o teto de resposta (M3) e devolve a saída
marcada como dado e sanitizada (M4). O servidor (`server.py`) só faz a
ponte entre o protocolo MCP e estas funções — o que permite testar tudo
sem subir o servidor.
"""

from __future__ import annotations

import json

from .rate_limit import LIMITER, RateLimitError
from .sanitize import sanitize_text, wrap_dados
from .snapshot import (
    SnapshotStore,
    calcular_dosimetria,
    cortar_resposta,
    resumir_registro,
    somar_dias_uteis,
)
from .validation import (
    BuscaArgs,
    ConsultasArgs,
    DosimetriaArgs,
    GuiasArgs,
    PrazoArgs,
    SancoesArgs,
)

_STORE: SnapshotStore | None = None


def get_store() -> SnapshotStore:
    """Store compartilhada (carregada uma vez por processo)."""
    global _STORE
    if _STORE is None:
        _STORE = SnapshotStore()
    return _STORE


def _erro(tool: str, mensagem: str) -> str:
    return cortar_resposta(
        wrap_dados(json.dumps({"tool": tool, "erro": sanitize_text(mensagem)}, ensure_ascii=False, indent=2))
    )


def _ok(tool: str, payload: dict) -> str:
    texto = json.dumps({"tool": tool, **payload}, ensure_ascii=False, indent=2)
    # O teto M3 vale para a resposta FINAL, cabeçalho [DADOS] incluído.
    return cortar_resposta(wrap_dados(texto))


def anpd_buscar(args: BuscaArgs) -> str:
    """Busca textual no snapshot (título, resumo, agente, temas)."""
    try:
        LIMITER.check("anpd_buscar")
    except RateLimitError as e:
        return _erro("anpd_buscar", str(e))
    store = get_store()
    achados = store.buscar(args.termo, tipo=args.tipo, limite=args.limite)
    return _ok(
        "anpd_buscar",
        {
            "termo": sanitize_text(args.termo),
            "tipo": args.tipo,
            "encontrados": len(achados),
            "versao_snapshot": store.dados.get("versao"),
            "registros": [resumir_registro(r) for r in achados],
        },
    )


def anpd_listar_sancoes(args: SancoesArgs) -> str:
    """Lista as decisões sancionadoras da ANPD, com filtros."""
    try:
        LIMITER.check("anpd_listar_sancoes")
    except RateLimitError as e:
        return _erro("anpd_listar_sancoes", str(e))
    store = get_store()
    lista = store.sancoes(ano=args.ano, setor=args.setor, com_multa=args.com_multa)[: args.limite]
    total_multas = sum(
        r["valor_multa_brl"]
        for r in store.sancoes()
        if isinstance(r.get("valor_multa_brl"), (int, float)) and not isinstance(r.get("valor_multa_brl"), bool)
    )
    return _ok(
        "anpd_listar_sancoes",
        {
            "filtros": {"ano": args.ano, "setor": args.setor, "com_multa": args.com_multa},
            "encontradas": len(lista),
            "total_multas_brl": round(total_multas, 2),
            "versao_snapshot": store.dados.get("versao"),
            "registros": [resumir_registro(r) for r in lista],
        },
    )


def anpd_consultar_dosimetria(args: DosimetriaArgs) -> str:
    """Estima a multa pela dosimetria vigente (Res. CD/ANPD nº 4/2023)."""
    try:
        LIMITER.check("anpd_consultar_dosimetria")
    except RateLimitError as e:
        return _erro("anpd_consultar_dosimetria", str(e))
    resultado = calcular_dosimetria(
        classificacao=args.classificacao,
        faturamento_anual_brl=args.faturamento_anual_brl,
        reincidencia_especifica=args.reincidencia_especifica,
        reincidencia_generica=args.reincidencia_generica,
        descumpriu_medida=args.descumpriu_medida,
        cessacao=args.cessacao,
    )
    return _ok(
        "anpd_consultar_dosimetria",
        {
            "regulamento": "Resolução CD/ANPD nº 4/2023 (vigente); em revisão pela Consulta Pública 03/2026",
            "versao_snapshot": get_store().dados.get("versao"),
            **resultado,
        },
    )


def anpd_listar_consultas_publicas(args: ConsultasArgs) -> str:
    """Lista as consultas públicas da ANPD."""
    try:
        LIMITER.check("anpd_listar_consultas_publicas")
    except RateLimitError as e:
        return _erro("anpd_listar_consultas_publicas", str(e))
    store = get_store()
    lista = store.por_tipo("consulta_publica")
    if args.status:
        lista = [r for r in lista if r.get("status") == args.status]
    return _ok(
        "anpd_listar_consultas_publicas",
        {
            "status": args.status,
            "encontradas": len(lista[: args.limite]),
            "versao_snapshot": store.dados.get("versao"),
            "registros": [resumir_registro(r) for r in lista[: args.limite]],
        },
    )


def anpd_listar_guias(args: GuiasArgs) -> str:
    """Lista guias e orientações publicadas pela ANPD."""
    try:
        LIMITER.check("anpd_listar_guias")
    except RateLimitError as e:
        return _erro("anpd_listar_guias", str(e))
    store = get_store()
    lista = store.por_tipo("guia")
    if args.tema:
        tema_norm = args.tema.strip().lower()

        def _casa(r: dict) -> bool:
            temas = r.get("temas")
            temas_txt = " ".join(temas).lower() if isinstance(temas, list) else ""
            return tema_norm in temas_txt or tema_norm in str(r.get("titulo", "")).lower()

        lista = [r for r in lista if _casa(r)]
    return _ok(
        "anpd_listar_guias",
        {
            "tema": sanitize_text(args.tema) if args.tema else None,
            "encontrados": len(lista[: args.limite]),
            "versao_snapshot": store.dados.get("versao"),
            "registros": [resumir_registro(r) for r in lista[: args.limite]],
        },
    )


def anpd_estatisticas_incidentes() -> str:
    """Estatísticas de incidentes de segurança comunicados à ANPD."""
    try:
        LIMITER.check("anpd_estatisticas_incidentes")
    except RateLimitError as e:
        return _erro("anpd_estatisticas_incidentes", str(e))
    store = get_store()
    registro = store.estatisticas_incidentes()
    if registro is None:
        return _erro("anpd_estatisticas_incidentes", "Estatísticas de incidentes indisponíveis no snapshot atual.")
    return _ok(
        "anpd_estatisticas_incidentes",
        {
            "versao_snapshot": store.dados.get("versao"),
            **resumir_registro(registro),
        },
    )


def anpd_prazo_incidente(args: PrazoArgs) -> str:
    """Calcula o prazo do art. 48 (3 dias úteis) e do relatório completo (20 dias úteis)."""
    try:
        LIMITER.check("anpd_prazo_incidente")
    except RateLimitError as e:
        return _erro("anpd_prazo_incidente", str(e))
    data = args.data_confirmacao
    prazo_comunicacao = somar_dias_uteis(data, 3)
    prazo_relatorio = somar_dias_uteis(prazo_comunicacao, 20)
    return _ok(
        "anpd_prazo_incidente",
        {
            "base_legal": "Art. 48 da LGPD + Resolução CD/ANPD nº 15/2024",
            "data_confirmacao": data.isoformat(),
            "prazo_comunicacao_anpd": prazo_comunicacao.isoformat(),
            "prazo_relatorio_completo": prazo_relatorio.isoformat(),
            "observacao": (
                "Prazos em dias úteis, contados a partir da confirmação do incidente "
                "(não da ocorrência). Considera fins de semana e feriados NACIONAIS "
                "calculados para o ano da data (fixos + móveis pela Páscoa); feriados estaduais/municipais não entram. "
                "A comunicação pode ser preliminar e complementada em 20 dias úteis. "
                "O cadastro no SEI da ANPD leva até 3 dias úteis — faça antes do incidente."
            ),
            "versao_snapshot": get_store().dados.get("versao"),
        },
    )


def anpd_temas_prioritarios() -> str:
    """Mapa de Temas Prioritários 2026–2027 da ANPD (Res. CD/ANPD nº 30/2025)."""
    try:
        LIMITER.check("anpd_temas_prioritarios")
    except RateLimitError as e:
        return _erro("anpd_temas_prioritarios", str(e))
    store = get_store()
    temas = sorted(store.por_tipo("tema_prioritario"), key=lambda r: r.get("eixo", 99))
    return _ok(
        "anpd_temas_prioritarios",
        {
            "mapa": "Mapa de Temas Prioritários 2026–2027 — Resolução CD/ANPD nº 30, de 23/12/2025",
            "versao_snapshot": store.dados.get("versao"),
            "registros": [resumir_registro(r) for r in temas],
        },
    )


def anpd_snapshot_info() -> str:
    """Versão, fontes e diff do snapshot de dados da ANPD."""
    try:
        LIMITER.check("anpd_snapshot_info")
    except RateLimitError as e:
        return _erro("anpd_snapshot_info", str(e))
    store = get_store()
    return _ok("anpd_snapshot_info", store.info())
