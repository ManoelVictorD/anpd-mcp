"""Validação de entrada de cada tool (baseline M1).

Nenhum argumento chega à lógica sem passar por um modelo Pydantic:
tipo, formato, faixa e tamanho máximo são validados antes de qualquer
uso. Entrada inválida vira erro 422-equivalente (mensagem clara, sem
detalhe interno — A8), nunca exceção não tratada (A10).
"""

from __future__ import annotations

from datetime import date
from typing import Literal

from pydantic import BaseModel, Field, field_validator

MAX_TEXTO = 200
MAX_LIMITE = 20

TipoRegistro = Literal["sancao", "dosimetria", "consulta_publica", "guia", "estatistica", "tema_prioritario", "norma"]
Setor = Literal["publico", "privado"]
Classificacao = Literal["leve", "media", "grave"]
FaseCessacao = Literal["antes_procedimento", "ate_instauracao", "ate_primeira_instancia", "sem_cessacao"]
StatusConsulta = Literal["em_andamento", "encerrada"]


class BuscaArgs(BaseModel):
    """anpd_buscar — busca textual no snapshot."""

    termo: str = Field(min_length=1, max_length=MAX_TEXTO, description="Termo de busca (título, resumo, agente, tema).")
    tipo: TipoRegistro | None = Field(default=None, description="Filtra por tipo de registro.")
    limite: int = Field(default=10, ge=1, le=MAX_LIMITE, description="Máximo de registros (1–20).")

    @field_validator("termo")
    @classmethod
    def termo_sem_controle(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("termo não pode ser vazio")
        if any(ord(c) < 32 and c not in ("\t",) for c in v):
            raise ValueError("termo contém caracteres de controle")
        return v


class SancoesArgs(BaseModel):
    """anpd_listar_sancoes — lista decisões sancionadoras."""

    ano: int | None = Field(default=None, ge=2020, le=2027, description="Ano da decisão.")
    setor: Setor | None = Field(default=None, description="Setor do agente sancionado.")
    com_multa: bool | None = Field(default=None, description="Só decisões com multa em dinheiro.")
    limite: int = Field(default=20, ge=1, le=MAX_LIMITE)


class DosimetriaArgs(BaseModel):
    """anpd_consultar_dosimetria — estimativa educativa da multa."""

    classificacao: Classificacao = Field(description="Classificação da infração: leve, media ou grave.")
    faturamento_anual_brl: float = Field(ge=0, le=1e12, description="Faturamento anual no Brasil (R$).")
    reincidencia_especifica: int = Field(default=0, ge=0, le=10, description="Nº de reincidências específicas.")
    reincidencia_generica: int = Field(default=0, ge=0, le=10, description="Nº de reincidências genéricas.")
    descumpriu_medida: bool = Field(default=False, description="Descumpriu medida preventiva/corretiva da ANPD.")
    cessacao: FaseCessacao = Field(default="sem_cessacao", description="Quando a infração cessou.")


class ConsultasArgs(BaseModel):
    """anpd_listar_consultas_publicas — consultas públicas da ANPD."""

    status: StatusConsulta | None = Field(default=None, description="em_andamento ou encerrada.")
    limite: int = Field(default=20, ge=1, le=MAX_LIMITE)


class GuiasArgs(BaseModel):
    """anpd_listar_guias — guias e orientações da ANPD."""

    tema: str | None = Field(
        default=None, max_length=MAX_TEXTO, description="Filtro por tema (ex.: LAI, Poder Público)."
    )
    limite: int = Field(default=20, ge=1, le=MAX_LIMITE)


class PrazoArgs(BaseModel):
    """anpd_prazo_incidente — prazo do art. 48 (Res. CD/ANPD nº 15/2024)."""

    data_confirmacao: date = Field(description="Data da confirmação do incidente (AAAA-MM-DD).")

    @field_validator("data_confirmacao")
    @classmethod
    def data_em_faixa(cls, v: date) -> date:
        if v < date(2020, 1, 1) or v > date(2030, 12, 31):
            raise ValueError("data_confirmacao fora da faixa 2020–2030")
        return v
