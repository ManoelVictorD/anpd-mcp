"""E2E MCP real — handshake de verdade com cliente MCP.

Usa o cliente oficial do SDK (`mcp` 2.x) contra o servidor real, via
stdio (processo separado) e via Streamable HTTP (servidor local). Não é
mock do protocolo: é initialize + list_tools + call_tool de verdade.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

import pytest
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.client.streamable_http import streamable_http_client

REPO = Path(__file__).resolve().parent.parent
SRC = str(REPO / "src")
ENV = {**os.environ, "PYTHONPATH": SRC}

FERRAMENTAS_ESPERADAS = {
    "anpd_buscar",
    "anpd_listar_sancoes",
    "anpd_consultar_dosimetria",
    "anpd_listar_consultas_publicas",
    "anpd_listar_guias",
    "anpd_estatisticas_incidentes",
    "anpd_prazo_incidente",
    "anpd_temas_prioritarios",
    "anpd_snapshot_info",
}


def _texto(result) -> str:
    partes = []
    for bloco in result.content:
        if bloco.type == "text":
            partes.append(bloco.text)
    return "\n".join(partes)


@pytest.mark.asyncio
async def test_e2e_stdio_handshake_list_e_call():
    """stdio: initialize + list_tools + call_tool com o servidor real."""
    params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "anpd_mcp", "--transport", "stdio"],
        env=ENV,
    )
    async with stdio_client(params) as (leitura, escrita):
        async with ClientSession(leitura, escrita) as sessao:
            await sessao.initialize()
            lista = await sessao.list_tools()
            nomes = {t.name for t in lista.tools}
            assert nomes == FERRAMENTAS_ESPERADAS

            # call_tool real: snapshot info
            resultado = await sessao.call_tool("anpd_snapshot_info", {})
            texto = _texto(resultado)
            assert texto.startswith("[DADOS DA ANPD")
            dados = json.loads(texto.split("\n", 1)[1])
            assert dados["versao"] == "2026.12.11"
            assert dados["total_registros"] == 24

            # call_tool real: busca
            resultado = await sessao.call_tool("anpd_buscar", {"termo": "TikTok"})
            dados = json.loads(_texto(resultado).split("\n", 1)[1])
            assert dados["encontrados"] >= 1

            # call_tool real: prazo
            resultado = await sessao.call_tool("anpd_prazo_incidente", {"data_confirmacao": "2026-12-10"})
            dados = json.loads(_texto(resultado).split("\n", 1)[1])
            assert dados["prazo_comunicacao_anpd"] == "2026-12-15"

            # call_tool com argumento inválido: erro tratado, sem crash
            resultado = await sessao.call_tool(
                "anpd_consultar_dosimetria",
                {"classificacao": "gravissima", "faturamento_anual_brl": 1000},
            )
            assert "Argumentos inválidos" in _texto(resultado)


@pytest.mark.asyncio
async def test_e2e_streamable_http():
    """Streamable HTTP: servidor real na porta local + cliente real."""
    porta = 18765
    env = dict(ENV)
    proc = subprocess.Popen(  # noqa: S603 — comando fixo, sem entrada externa
        [sys.executable, "-m", "anpd_mcp", "--transport", "streamable-http", "--port", str(porta)],
        cwd=REPO,
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        url = f"http://127.0.0.1:{porta}/mcp"
        # Sonda de prontidão por TCP: GET /mcp abre um stream SSE e fica
        # pendurado — não serve como sonda de saúde.
        import socket

        for _ in range(50):
            try:
                with socket.create_connection(("127.0.0.1", porta), timeout=1):
                    break
            except OSError:
                time.sleep(0.2)
        else:
            pytest.fail("servidor streamable-http não subiu")

        async with streamable_http_client(url) as (leitura, escrita):
            async with ClientSession(leitura, escrita) as sessao:
                await sessao.initialize()
                lista = await sessao.list_tools()
                assert {t.name for t in lista.tools} == FERRAMENTAS_ESPERADAS
                resultado = await sessao.call_tool("anpd_temas_prioritarios", {})
                dados = json.loads(_texto(resultado).split("\n", 1)[1])
                assert len(dados["registros"]) == 4
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()
