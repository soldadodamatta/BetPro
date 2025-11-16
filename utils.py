from typing import Dict, Optional
from models import Usuario, EventoEsportivo, Aposta, TipoAposta, StatusAposta
from datetime import datetime


def criar_aposta(
    usuario: Usuario,
    evento: EventoEsportivo,
    tipo_aposta: TipoAposta,
    valor: float,
    aposta_id: int
) -> Optional[Aposta]:
    if not usuario.deduzir_saldo(valor):
        return None
    
    odd_map: Dict[TipoAposta, float] = {
        TipoAposta.VITORIA_CASA: evento.odd_casa,
        TipoAposta.VITORIA_FORA: evento.odd_fora,
    }
    
    if evento.odd_empate is not None:
        odd_map[TipoAposta.EMPATE] = evento.odd_empate
    
    odd = odd_map.get(tipo_aposta, 1.0)
    
    aposta = Aposta(
        id=aposta_id,
        usuario_id=usuario.id,
        evento_id=evento.id,
        tipo_aposta=tipo_aposta,
        valor=valor,
        odd=odd,
        data_aposta=datetime.now(),
        status=StatusAposta.PENDENTE
    )
    
    usuario.apostas.append(aposta)
    return aposta


def finalizar_evento(
    evento: EventoEsportivo,
    resultado: str,
    usuarios: Dict[str, Usuario]
) -> None:
    evento.finalizado = True
    
    # Converter string para TipoAposta
    tipo_resultado_map = {
        TipoAposta.VITORIA_CASA.value: TipoAposta.VITORIA_CASA,
        TipoAposta.VITORIA_FORA.value: TipoAposta.VITORIA_FORA,
        TipoAposta.EMPATE.value: TipoAposta.EMPATE
    }
    evento.resultado = tipo_resultado_map.get(resultado)
    
    for usuario in usuarios.values():
        for aposta in usuario.apostas:
            if aposta.evento_id == evento.id and aposta.status == StatusAposta.PENDENTE:
                if aposta.tipo_aposta.value == resultado:
                    aposta.status = StatusAposta.GANHOU
                    aposta.valor_retorno = aposta.calcular_retorno()
                    usuario.adicionar_saldo(aposta.valor_retorno)
                else:
                    aposta.status = StatusAposta.PERDEU
                    aposta.valor_retorno = 0.0


def formatar_moeda(valor: float) -> str:
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def obter_cor_status(status: StatusAposta) -> str:
    cores = {
        StatusAposta.PENDENTE: "orange",
        StatusAposta.GANHOU: "green",
        StatusAposta.PERDEU: "red"
    }
    return cores.get(status, "gray")


def obter_emoji_esporte(esporte: str) -> str:
    emojis = {
        "Futebol": "⚽",
        "Basquete": "🏀",
        "Tênis": "🎾",
        "Vôlei": "🏐"
    }
    return emojis.get(esporte, "🏆")

