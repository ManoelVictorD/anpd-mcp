"""Ponto de entrada do servidor MCP anpd-mcp.

Uso:
    python -m anpd_mcp                          # stdio (padrão)
    python -m anpd_mcp --transport sse --port 8000
    python -m anpd_mcp --transport streamable-http --port 8000

Configuração de cliente MCP (ex.: Claude Desktop, stdio):
    {
      "mcpServers": {
        "anpd-mcp": {
          "command": "python",
          "args": ["-m", "anpd_mcp"],
          "cwd": "<caminho do repositório>"
        }
      }
    }
"""

from __future__ import annotations

import argparse
import sys


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="anpd-mcp", description="Servidor MCP com dados vivos e versionados da ANPD.")
    parser.add_argument(
        "--transport",
        choices=["stdio", "sse", "streamable-http"],
        default="stdio",
        help="Transporte MCP (padrão: stdio).",
    )
    parser.add_argument("--host", default="127.0.0.1", help="Host para sse/streamable-http (padrão: 127.0.0.1).")
    parser.add_argument("--port", type=int, default=8000, help="Porta para sse/streamable-http (padrão: 8000).")
    parser.add_argument("--version", action="store_true", help="Mostra a versão e sai.")
    args = parser.parse_args(argv)

    if args.version:
        from . import __version__

        print(f"anpd-mcp {__version__}")
        return 0

    if args.transport != "stdio" and args.host not in ("127.0.0.1", "localhost", "::1"):
        print(
            "ERRO: o transporte HTTP/SSE só escuta em localhost por padrão. "
            "Expor na rede exige proxy com autenticação (ver README.md).",
            file=sys.stderr,
        )
        return 2

    from .server import run

    run(transport=args.transport, host=args.host, port=args.port)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
