from typing import List, Dict, Literal, Optional
from datetime import datetime
from pydantic import BaseModel, Field, field_validator
from enum import Enum


class StatusAposta(str, Enum):
    PENDENTE = "pendente"
    GANHOU = "ganhou"
    PERDEU = "perdeu"


class TipoAposta(str, Enum):
    VITORIA_CASA = "vitoria_casa"
    EMPATE = "empate"
    VITORIA_FORA = "vitoria_fora"


class Esporte(str, Enum):
    FUTEBOL = "Futebol"
    BASQUETE = "Basquete"
    TENIS = "Tênis"
    VOLEI = "Vôlei"


class TipoJogoCassino(str, Enum):
    ROLETA = "Roleta"
    TIGRINHO = "Tigrinho"
    AVIÃOZINHO = "Aviãozinho"


class ResultadoRoleta(str, Enum):
    NUMERO_0 = "0"
    VERMELHO = "vermelho"
    PRETO = "preto"
    PAR = "par"
    IMPAR = "impar"


class ResultadoTigrinho(str, Enum):
    TIGRE = "tigre"
    DRAGAO = "dragao"
    EMPATE = "empate"


class JogoCassino(BaseModel):
    id: int
    tipo: TipoJogoCassino
    data_jogo: datetime
    ativo: bool = True
    
    class Config:
        use_enum_values = False


class ApostaCassino(BaseModel):
    id: int
    usuario_id: str
    jogo_id: int
    tipo_jogo: TipoJogoCassino
    valor: float = Field(gt=0)
    multiplicador: float = Field(gt=0)
    previsao: str
    data_aposta: datetime
    finalizada: bool = False
    ganhou: Optional[bool] = None
    valor_retorno: Optional[float] = None
    
    def calcular_retorno(self) -> float:
        return self.valor * self.multiplicador
    
    class Config:
        use_enum_values = False


class EventoEsportivo(BaseModel):
    id: int
    esporte: Esporte
    time_casa: str
    time_fora: str
    data_evento: datetime
    odd_casa: float = Field(gt=1.0)
    odd_empate: Optional[float] = Field(default=None, gt=1.0)
    odd_fora: float = Field(gt=1.0)
    campeonato: str
    finalizado: bool = False
    resultado: Optional[TipoAposta] = None

    @field_validator('odd_empate')
    @classmethod
    def validar_odd_empate(cls, v: Optional[float], info) -> Optional[float]:
        esporte = info.data.get('esporte')
        if esporte in [Esporte.FUTEBOL, Esporte.VOLEI]:
            if v is None or v < 1.0:
                return 3.5
        elif esporte in [Esporte.BASQUETE, Esporte.TENIS]:
            return None
        return v

    class Config:
        use_enum_values = False


class Aposta(BaseModel):
    id: int
    usuario_id: str
    evento_id: int
    tipo_aposta: TipoAposta
    valor: float = Field(gt=0)
    odd: float = Field(gt=1.0)
    data_aposta: datetime
    status: StatusAposta = StatusAposta.PENDENTE
    valor_retorno: Optional[float] = None

    def calcular_retorno(self) -> float:
        return self.valor * self.odd

    class Config:
        use_enum_values = False


class Usuario(BaseModel):
    id: str
    nome: str
    saldo: float = Field(default=1000.0, ge=0)
    apostas: List[Aposta] = Field(default_factory=list)

    def adicionar_saldo(self, valor: float) -> None:
        if valor > 0:
            self.saldo += valor

    def deduzir_saldo(self, valor: float) -> bool:
        if self.saldo >= valor:
            self.saldo -= valor
            return True
        return False

    def obter_apostas_por_status(self, status: StatusAposta) -> List[Aposta]:
        return [aposta for aposta in self.apostas if aposta.status == status]

    class Config:
        use_enum_values = False


class EstatisticasUsuario(BaseModel):
    total_apostas: int
    apostas_ganhas: int
    apostas_perdidas: int
    apostas_pendentes: int
    total_investido: float
    total_ganho: float
    taxa_sucesso: float

    @staticmethod
    def calcular(usuario: Usuario) -> 'EstatisticasUsuario':
        apostas = usuario.apostas
        ganhas = [a for a in apostas if a.status == StatusAposta.GANHOU]
        perdidas = [a for a in apostas if a.status == StatusAposta.PERDEU]
        pendentes = [a for a in apostas if a.status == StatusAposta.PENDENTE]
        
        total_investido = sum(a.valor for a in apostas)
        total_ganho = sum(a.valor_retorno or 0 for a in ganhas)
        
        taxa_sucesso = (len(ganhas) / len(apostas) * 100) if apostas else 0
        
        return EstatisticasUsuario(
            total_apostas=len(apostas),
            apostas_ganhas=len(ganhas),
            apostas_perdidas=len(perdidas),
            apostas_pendentes=len(pendentes),
            total_investido=total_investido,
            total_ganho=total_ganho,
            taxa_sucesso=taxa_sucesso
        )
