
import random
from typing import Optional, Tuple
from models import TipoJogoCassino, ApostaCassino, Usuario, JogoCassino
from datetime import datetime


def criar_aposta_cassino(
    usuario: Usuario,
    jogo: JogoCassino,
    valor: float,
    multiplicador: float,
    previsao: str,
    aposta_id: int
) -> Optional[ApostaCassino]:
    if not usuario.deduzir_saldo(valor):
        return None
    
    aposta = ApostaCassino(
        id=aposta_id,
        usuario_id=usuario.id,
        jogo_id=jogo.id,
        tipo_jogo=jogo.tipo,
        valor=valor,
        multiplicador=multiplicador,
        previsao=previsao,
        data_aposta=datetime.now()
    )
    
    return aposta


def jogar_roleta(numero_escolhido: Optional[int] = None, cor_escolhida: Optional[str] = None) -> Tuple[int, str, bool]:
    """Retorna (número, cor, é_par)"""
    numero = random.randint(0, 36)
    
    if numero == 0:
        cor = "verde"
        e_par = False
    else:
        # Números vermelhos na roleta europeia
        vermelhos = [1, 3, 5, 7, 9, 12, 14, 16, 18, 19, 21, 23, 25, 27, 30, 32, 34, 36]
        cor = "vermelho" if numero in vermelhos else "preto"
        e_par = numero % 2 == 0
    
    return numero, cor, e_par


def calcular_resultado_roleta(numero: int, cor: str, e_par: bool, aposta_tipo: str, aposta_valor: str) -> bool:
    if aposta_tipo == "numero":
        return int(aposta_valor) == numero
    elif aposta_tipo == "cor":
        return aposta_valor == cor
    elif aposta_tipo == "paridade":
        if aposta_valor == "par":
            return e_par and numero != 0
        else:
            return not e_par and numero != 0
    return False


def jogar_tigrinho() -> str:
    """Retorna tigre, dragao ou empate"""
    return random.choice(["tigre", "dragao", "empate"])


def jogar_aviãozinho() -> float:
    """Retorna um multiplicador aleatório entre 1.0 e 50.0"""
    # 70% de chance de multiplicador baixo (1.0 a 2.0)
    # 25% de chance de multiplicador médio (2.0 a 5.0)
    # 5% de chance de multiplicador alto (5.0 a 50.0)
    rand = random.random()
    
    if rand < 0.70:
        return round(random.uniform(1.0, 2.0), 2)
    elif rand < 0.95:
        return round(random.uniform(2.0, 5.0), 2)
    else:
        return round(random.uniform(5.0, 50.0), 2)


def finalizar_aposta_cassino(aposta: ApostaCassino, ganhou: bool, usuario: Usuario) -> None:
    aposta.finalizada = True
    aposta.ganhou = ganhou
    
    if ganhou:
        aposta.valor_retorno = aposta.calcular_retorno()
        usuario.adicionar_saldo(aposta.valor_retorno)
    else:
        aposta.valor_retorno = 0.0
