"""anpd-mcp — servidor MCP com dados vivos e versionados da ANPD.

O agente de IA que aconselha sobre LGPD não tem os dados vivos da ANPD e
responde com regra velha. Este servidor entrega os dados (decisões
sancionadoras, dosimetria, consultas públicas, guias, estatísticas de
incidentes) com fonte, data e versão em cada registro.
"""

__version__ = "1.0.0"
__all__ = ["__version__"]
