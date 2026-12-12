"""Rate limiting por tool (baseline M2).

Cada tool tem um balde de tokens próprio: 120 chamadas por minuto por
padrão. Quando o balde esvazia, a tool devolve erro de limite (429
equivalente) em vez de executar — o servidor nunca é usado como amplificador
de rajada por um agente descontrolado.

O limitador é em memória e por processo: adequado a um servidor MCP local
(stdio) ou de demonstração (HTTP/SSE). Não há estado compartilhado nem
persistência — não há dado de usuário aqui (M6).
"""

from __future__ import annotations

import threading
import time

LIMITE_POR_MINUTO = 120
JANELA_SEGUNDOS = 60.0


class RateLimitError(Exception):
    """Levantado quando a tool estourou o limite de chamadas por minuto."""

    def __init__(self, tool: str, limite: int = LIMITE_POR_MINUTO) -> None:
        super().__init__(f"Limite de {limite} chamadas/minuto atingido para a tool '{tool}'. Aguarde e tente de novo.")
        self.tool = tool
        self.limite = limite


class RateLimiter:
    """Balde de tokens simples por tool, com relógio monotônico."""

    def __init__(self, limite: int = LIMITE_POR_MINUTO, janela: float = JANELA_SEGUNDOS) -> None:
        self.limite = limite
        self.janela = janela
        self._tokens: dict[str, list[float]] = {}
        self._lock = threading.Lock()

    def check(self, tool: str) -> None:
        """Consome um token da tool ou levanta RateLimitError."""
        agora = time.monotonic()
        with self._lock:
            # Poda chaves expiradas e teto de chaves: nome de tool arbitrário
            # não cresce o dict sem limite (auditoria 12/12).
            for chave in [k for k, v in self._tokens.items() if not v or agora - v[-1] >= self.janela]:
                del self._tokens[chave]
            if tool not in self._tokens and len(self._tokens) >= 64:
                raise RateLimitError(tool, self.limite)
            chamadas = [t for t in self._tokens.get(tool, []) if agora - t < self.janela]
            if len(chamadas) >= self.limite:
                raise RateLimitError(tool, self.limite)
            chamadas.append(agora)
            self._tokens[tool] = chamadas

    def reset(self) -> None:
        """Limpa todos os contadores (uso em testes)."""
        with self._lock:
            self._tokens.clear()


# Instância compartilhada pelo servidor.
LIMITER = RateLimiter()
