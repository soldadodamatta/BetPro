from typing import List
from models import EventoEsportivo, Esporte, TipoAposta
from datetime import datetime, timedelta
import random


def gerar_eventos_simulados() -> List[EventoEsportivo]:
    """Gera eventos esportivos simulados para a casa de apostas"""
    eventos: List[EventoEsportivo] = []

    # Futebol
    times_futebol = [
        ("Flamengo", "Palmeiras", "Brasileirão"),
        ("Barcelona", "Real Madrid", "La Liga"),
        ("Manchester City", "Liverpool", "Premier League"),
        ("Bayern Munich", "Borussia Dortmund", "Bundesliga"),
        ("PSG", "Marseille", "Ligue 1"),
    ]

    # Basquete
    times_basquete = [
        ("Lakers", "Warriors", "NBA"),
        ("Celtics", "Heat", "NBA"),
        ("Bucks", "Nets", "NBA"),
    ]

    # Tênis
    jogadores_tenis = [
        ("Djokovic", "Nadal", "ATP Finals"),
        ("Alcaraz", "Medvedev", "Masters 1000"),
        ("Sinner", "Rublev", "Grand Slam"),
    ]

    # Vôlei
    times_volei = [
        ("Brasil", "Itália", "Liga das Nações"),
        ("Sesi", "Sada Cruzeiro", "Superliga"),
        ("Minas", "Praia Clube", "Superliga"),
    ]

    evento_id = 1
    data_base = datetime.now()

    # Gerar eventos de futebol
    for time_casa, time_fora, campeonato in times_futebol:
        eventos.append(EventoEsportivo(
            id=evento_id,
            esporte=Esporte.FUTEBOL,
            time_casa=time_casa,
            time_fora=time_fora,
            data_evento=data_base + timedelta(days=random.randint(1, 7)),
            odd_casa=round(random.uniform(1.5, 3.5), 2),
            odd_empate=round(random.uniform(2.8, 4.0), 2),
            odd_fora=round(random.uniform(1.5, 3.5), 2),
            campeonato=campeonato
        ))
        evento_id += 1

    # Gerar eventos de basquete
    for time_casa, time_fora, campeonato in times_basquete:
        eventos.append(EventoEsportivo(
            id=evento_id,
            esporte=Esporte.BASQUETE,
            time_casa=time_casa,
            time_fora=time_fora,
            data_evento=data_base + timedelta(days=random.randint(1, 7)),
            odd_casa=round(random.uniform(1.5, 2.8), 2),
            odd_empate=None,
            odd_fora=round(random.uniform(1.5, 2.8), 2),
            campeonato=campeonato
        ))
        evento_id += 1

    # Gerar eventos de tênis
    for jogador1, jogador2, campeonato in jogadores_tenis:
        eventos.append(EventoEsportivo(
            id=evento_id,
            esporte=Esporte.TENIS,
            time_casa=jogador1,
            time_fora=jogador2,
            data_evento=data_base + timedelta(days=random.randint(1, 7)),
            odd_casa=round(random.uniform(1.4, 3.0), 2),
            odd_empate=None,
            odd_fora=round(random.uniform(1.4, 3.0), 2),
            campeonato=campeonato
        ))
        evento_id += 1

    # Gerar eventos de vôlei
    for time_casa, time_fora, campeonato in times_volei:
        eventos.append(EventoEsportivo(
            id=evento_id,
            esporte=Esporte.VOLEI,
            time_casa=time_casa,
            time_fora=time_fora,
            data_evento=data_base + timedelta(days=random.randint(1, 7)),
            odd_casa=round(random.uniform(1.5, 2.5), 2),
            odd_empate=round(random.uniform(3.0, 4.5), 2),
            odd_fora=round(random.uniform(1.5, 2.5), 2),
            campeonato=campeonato
        ))
        evento_id += 1

    return eventos


def simular_resultado_evento(evento: EventoEsportivo) -> TipoAposta:
    """Simula o resultado de um evento esportivo"""
    if evento.odd_empate is not None:
        # Esporte com possibilidade de empate
        opcoes = [TipoAposta.VITORIA_CASA, TipoAposta.EMPATE, TipoAposta.VITORIA_FORA]
        pesos = [evento.odd_fora, evento.odd_empate, evento.odd_casa]
    else:
        # Esporte sem empate
        opcoes = [TipoAposta.VITORIA_CASA, TipoAposta.VITORIA_FORA]
        pesos = [evento.odd_fora, evento.odd_casa]

    return random.choices(opcoes, weights=pesos, k=1)[0]