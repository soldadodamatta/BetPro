
import streamlit as st
from typing import Dict, List, Optional
from models import Usuario, EventoEsportivo, Aposta, StatusAposta, TipoAposta, Esporte, EstatisticasUsuario, TipoJogoCassino, JogoCassino, ApostaCassino
from data import gerar_eventos_simulados, simular_resultado_evento
from utils import criar_aposta, finalizar_evento, formatar_moeda, obter_cor_status, obter_emoji_esporte
from cassino import criar_aposta_cassino, jogar_roleta, calcular_resultado_roleta, jogar_tigrinho, jogar_aviãozinho, finalizar_aposta_cassino
from datetime import datetime
import random
import time


st.set_page_config(
    page_title="BetPro - Casa de Apostas",
    page_icon="🎰",
    layout="wide",
    initial_sidebar_state="expanded"
)


st.markdown("""
<style>
    .main {
        background: linear-gradient(135deg, #0a0e27 0%, #1a1f3a 100%);
    }
    .stButton>button {
        background: linear-gradient(90deg, #FFD700 0%, #FFA500 100%);
        color: black;
        font-weight: bold;
        border-radius: 10px;
        border: none;
        padding: 10px 24px;
        font-size: 16px;
    }
    .stButton>button:hover {
        background: linear-gradient(90deg, #FFA500 0%, #FFD700 100%);
        transform: scale(1.05);
    }
    h1, h2, h3 {
        color: #FFD700;
    }
    .metric-card {
        background: rgba(255, 215, 0, 0.1);
        padding: 20px;
        border-radius: 10px;
        border: 2px solid #FFD700;
    }
    .evento-card {
        background: rgba(26, 31, 58, 0.8);
        padding: 15px;
        border-radius: 10px;
        border: 1px solid #FFD700;
        margin: 10px 0;
    }
    .sidebar .sidebar-content {
        background: linear-gradient(180deg, #1a1f3a 0%, #0a0e27 100%);
    }
    
    /* Animações de Roleta */
    @keyframes spin {
        0% { transform: rotate(0deg); }
        100% { transform: rotate(1800deg); }
    }
    
    .roleta-girando {
        animation: spin 3s ease-out;
        font-size: 80px;
        text-align: center;
        margin: 20px 0;
    }
    
    /* Slot do Tigrinho */
    @keyframes slot-spin {
        0%, 100% { transform: translateY(0); }
        25% { transform: translateY(-50px); }
        50% { transform: translateY(-100px); }
        75% { transform: translateY(-50px); }
    }
    
    .slot-container {
        display: flex;
        justify-content: center;
        gap: 20px;
        margin: 30px 0;
    }
    
    .slot {
        background: linear-gradient(145deg, #2a2f4a, #1a1f3a);
        border: 3px solid #FFD700;
        border-radius: 15px;
        padding: 30px 40px;
        font-size: 60px;
        box-shadow: 0 5px 15px rgba(0,0,0,0.3);
        animation: slot-spin 2s ease-in-out;
    }
    
    /* Aviãozinho */
    @keyframes fly {
        0% { transform: translateX(-100px) translateY(50px) rotate(-10deg); opacity: 0; }
        50% { transform: translateX(0) translateY(0) rotate(0deg); opacity: 1; }
        100% { transform: translateX(100px) translateY(-50px) rotate(10deg); opacity: 0; }
    }
    
    .aviao-voando {
        animation: fly 3s ease-in-out;
        font-size: 80px;
        text-align: center;
        margin: 40px 0;
    }
    
    /* Resultado com destaque */
    .resultado-destaque {
        background: linear-gradient(135deg, #FFD700 0%, #FFA500 100%);
        color: black;
        padding: 30px;
        border-radius: 20px;
        text-align: center;
        font-size: 32px;
        font-weight: bold;
        margin: 20px 0;
        box-shadow: 0 10px 30px rgba(255, 215, 0, 0.3);
        animation: pulse 1s ease-in-out;
    }
    
    @keyframes pulse {
        0%, 100% { transform: scale(1); }
        50% { transform: scale(1.05); }
    }
    
    /* Mesa de Roleta Visual */
    .roleta-mesa {
        background: linear-gradient(145deg, #1a472a, #0d2818);
        border: 5px solid #FFD700;
        border-radius: 50%;
        width: 300px;
        height: 300px;
        margin: 20px auto;
        display: flex;
        align-items: center;
        justify-content: center;
        position: relative;
        box-shadow: 0 10px 40px rgba(0,0,0,0.5);
    }
    
    .roleta-centro {
        background: #FFD700;
        border-radius: 50%;
        width: 100px;
        height: 100px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 40px;
        font-weight: bold;
        color: black;
    }
</style>
""", unsafe_allow_html=True)


def inicializar_sessao() -> None:
    if 'usuarios' not in st.session_state:
        st.session_state.usuarios = {}

    if 'usuario_atual' not in st.session_state:
        st.session_state.usuario_atual = None

    if 'eventos' not in st.session_state:
        st.session_state.eventos = gerar_eventos_simulados()

    if 'proximo_aposta_id' not in st.session_state:
        st.session_state.proximo_aposta_id = 1

    if 'apostas_cassino' not in st.session_state:
        st.session_state.apostas_cassino = []

    if 'proximo_cassino_id' not in st.session_state:
        st.session_state.proximo_cassino_id = 1
    
    if 'animacao_ativa' not in st.session_state:
        st.session_state.animacao_ativa = False


def pagina_login() -> None:
    st.title("🎰 BetPro - Casa de Apostas")
    st.subheader("Bem-vindo à melhor plataforma de apostas esportivas!")

    col1, col2, col3 = st.columns([1, 2, 1])

    with col2:
        st.markdown("### 🔐 Login / Cadastro")

        nome_usuario = st.text_input("Digite seu nome de usuário:", key="login_input")

        col_btn1, col_btn2 = st.columns(2)

        with col_btn1:
            if st.button("🚀 Entrar", use_container_width=True):
                if nome_usuario:
                    if nome_usuario in st.session_state.usuarios:
                        st.session_state.usuario_atual = nome_usuario
                        st.success(f"Bem-vindo de volta, {nome_usuario}!")
                        st.rerun()
                    else:
                        st.error("Usuário não encontrado. Por favor, cadastre-se.")
                else:
                    st.warning("Por favor, digite um nome de usuário.")

        with col_btn2:
            if st.button("📝 Cadastrar", use_container_width=True):
                if nome_usuario:
                    if nome_usuario not in st.session_state.usuarios:
                        novo_usuario = Usuario(id=nome_usuario, nome=nome_usuario, saldo=1000.0)
                        st.session_state.usuarios[nome_usuario] = novo_usuario
                        st.session_state.usuario_atual = nome_usuario
                        st.success(f"Conta criada! Bônus de boas-vindas: R$ 1.000,00")
                        st.rerun()
                    else:
                        st.error("Usuário já existe. Faça login.")
                else:
                    st.warning("Por favor, digite um nome de usuário.")

        st.markdown("---")
        st.info("💰 Novo usuário recebe R$ 1.000,00 de bônus!")


def pagina_dashboard(usuario: Usuario) -> None:
    st.title(f"🎯 Dashboard - {usuario.nome}")

    stats = EstatisticasUsuario.calcular(usuario)

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <h3>💰 Saldo</h3>
            <h2 style="color: #00FF00;">{formatar_moeda(usuario.saldo)}</h2>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <h3>📊 Total Apostas</h3>
            <h2>{stats.total_apostas}</h2>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <h3>✅ Taxa Sucesso</h3>
            <h2 style="color: #FFD700;">{stats.taxa_sucesso:.1f}%</h2>
        </div>
        """, unsafe_allow_html=True)

    with col4:
        lucro = stats.total_ganho - stats.total_investido
        cor_lucro = "#00FF00" if lucro >= 0 else "#FF0000"
        st.markdown(f"""
        <div class="metric-card">
            <h3>💵 Lucro/Perda</h3>
            <h2 style="color: {cor_lucro};">{formatar_moeda(lucro)}</h2>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    col_stats1, col_stats2, col_stats3 = st.columns(3)

    with col_stats1:
        st.metric("🏆 Apostas Ganhas", stats.apostas_ganhas)

    with col_stats2:
        st.metric("⏳ Apostas Pendentes", stats.apostas_pendentes)

    with col_stats3:
        st.metric("❌ Apostas Perdidas", stats.apostas_perdidas)

    st.markdown("---")

    if st.button("💳 Adicionar Saldo (R$ 500,00)"):
        usuario.adicionar_saldo(500.0)
        st.success("Saldo adicionado com sucesso!")
        st.rerun()


def pagina_eventos() -> None:
    st.title("🏆 Eventos Esportivos Disponíveis")

    usuario = st.session_state.usuarios[st.session_state.usuario_atual]

    esporte_filtro = st.selectbox(
        "Filtrar por esporte:",
        ["Todos"] + [e.value for e in Esporte],
        key="filtro_esporte"
    )

    eventos_filtrados = st.session_state.eventos
    if esporte_filtro != "Todos":
        eventos_filtrados = [e for e in eventos_filtrados if e.esporte.value == esporte_filtro]

    eventos_ativos = [e for e in eventos_filtrados if not e.finalizado]

    st.markdown(f"### {len(eventos_ativos)} eventos disponíveis")

    for evento in eventos_ativos:
        with st.container():
            st.markdown(f"""
            <div class="evento-card">
                <h3>{obter_emoji_esporte(evento.esporte.value)} {evento.campeonato}</h3>
                <p style="color: #FFD700; font-size: 18px; font-weight: bold;">
                    {evento.time_casa} vs {evento.time_fora}
                </p>
                <p>📅 {evento.data_evento.strftime('%d/%m/%Y %H:%M')}</p>
            </div>
            """, unsafe_allow_html=True)

            col1, col2, col3, col4 = st.columns([2, 1, 1, 1])

            with col1:
                st.write("")

            with col2:
                st.markdown(f"**🏠 Casa: {evento.odd_casa}x**")

            if evento.odd_empate:
                with col3:
                    st.markdown(f"**🤝 Empate: {evento.odd_empate}x**")

            ultima_col = col4 if evento.odd_empate else col3
            with ultima_col:
                st.markdown(f"**✈️ Fora: {evento.odd_fora}x**")

            with st.expander(f"💰 Fazer Aposta - Evento #{evento.id}"):
                col_aposta1, col_aposta2 = st.columns(2)

                with col_aposta1:
                    opcoes_aposta = [
                        f"Vitória {evento.time_casa} ({evento.odd_casa}x)",
                        f"Vitória {evento.time_fora} ({evento.odd_fora}x)"
                    ]

                    if evento.odd_empate:
                        opcoes_aposta.insert(1, f"Empate ({evento.odd_empate}x)")

                    tipo_escolhido = st.selectbox(
                        "Escolha sua aposta:",
                        opcoes_aposta,
                        key=f"tipo_{evento.id}"
                    )

                with col_aposta2:
                    valor_aposta = st.number_input(
                        "Valor da aposta (R$):",
                        min_value=10.0,
                        max_value=float(usuario.saldo),
                        value=50.0,
                        step=10.0,
                        key=f"valor_{evento.id}"
                    )

                if "Vitória" in tipo_escolhido and evento.time_casa in tipo_escolhido:
                    tipo_aposta = TipoAposta.VITORIA_CASA
                    odd_selecionada = evento.odd_casa
                elif "Empate" in tipo_escolhido:
                    tipo_aposta = TipoAposta.EMPATE
                    odd_selecionada = evento.odd_empate or 1.0
                else:
                    tipo_aposta = TipoAposta.VITORIA_FORA
                    odd_selecionada = evento.odd_fora

                retorno_potencial = valor_aposta * odd_selecionada

                st.info(f"💵 Retorno Potencial: {formatar_moeda(retorno_potencial)}")

                if st.button(f"✅ Confirmar Aposta", key=f"btn_{evento.id}"):
                    if valor_aposta > usuario.saldo:
                        st.error("Saldo insuficiente!")
                    else:
                        aposta = criar_aposta(
                            usuario,
                            evento,
                            tipo_aposta,
                            valor_aposta,
                            st.session_state.proximo_aposta_id
                        )

                        if aposta:
                            st.session_state.proximo_aposta_id += 1
                            st.success(f"🎉 Aposta realizada com sucesso! Boa sorte!")
                            st.rerun()
                        else:
                            st.error("Erro ao realizar a aposta.")

            st.markdown("---")


def pagina_historico() -> None:
    st.title("📋 Histórico de Apostas")

    usuario = st.session_state.usuarios[st.session_state.usuario_atual]

    apostas_cassino_usuario = [a for a in st.session_state.apostas_cassino if a.usuario_id == usuario.id]

    if not usuario.apostas and not apostas_cassino_usuario:
        st.info("Você ainda não fez nenhuma aposta. Vá para 'Eventos' ou 'Cassino' para começar!")
        return

    tab1, tab2 = st.tabs(["⚽ Apostas Esportivas", "🎰 Apostas Cassino"])

    with tab1:
        if not usuario.apostas:
            st.info("Nenhuma aposta esportiva ainda.")
        else:
            _mostrar_historico_esportivo(usuario)

    with tab2:
        if not apostas_cassino_usuario:
            st.info("Nenhuma aposta de cassino ainda.")
        else:
            _mostrar_historico_cassino(apostas_cassino_usuario)


def _mostrar_historico_esportivo(usuario: Usuario) -> None:

    filtro_status = st.selectbox(
        "Filtrar por status:",
        ["Todas", "Pendentes", "Ganhas", "Perdidas"],
        key="filtro_historico_esportivo"
    )

    apostas_filtradas = usuario.apostas
    if filtro_status == "Pendentes":
        apostas_filtradas = [a for a in apostas_filtradas if a.status == StatusAposta.PENDENTE]
    elif filtro_status == "Ganhas":
        apostas_filtradas = [a for a in apostas_filtradas if a.status == StatusAposta.GANHOU]
    elif filtro_status == "Perdidas":
        apostas_filtradas = [a for a in apostas_filtradas if a.status == StatusAposta.PERDEU]

    apostas_ordenadas = sorted(apostas_filtradas, key=lambda x: x.data_aposta, reverse=True)

    for aposta in apostas_ordenadas:
        evento = next((e for e in st.session_state.eventos if e.id == aposta.evento_id), None)

        if evento:
            cor_status = obter_cor_status(aposta.status)

            with st.container():
                st.markdown(f"""
                <div style="background: rgba(26, 31, 58, 0.6); padding: 15px; border-radius: 10px;
                            border-left: 5px solid {cor_status}; margin: 10px 0;">
                    <h4>{obter_emoji_esporte(evento.esporte.value)} {evento.time_casa} vs {evento.time_fora}</h4>
                    <p><strong>Campeonato:</strong> {evento.campeonato}</p>
                    <p><strong>Aposta:</strong> {aposta.tipo_aposta.value.replace('_', ' ').title()}</p>
                    <p><strong>Valor:</strong> {formatar_moeda(aposta.valor)} | <strong>Odd:</strong> {aposta.odd}x</p>
                    <p><strong>Data:</strong> {aposta.data_aposta.strftime('%d/%m/%Y %H:%M')}</p>
                    <p><strong>Status:</strong> <span style="color: {cor_status}; font-weight: bold;">
                        {aposta.status.value.upper()}
                    </span></p>
                    {f'<p><strong>Retorno:</strong> <span style="color: green; font-size: 18px; font-weight: bold;">{formatar_moeda(aposta.valor_retorno)}</span></p>' if aposta.status == StatusAposta.GANHOU else ''}
                </div>
                """, unsafe_allow_html=True)


def pagina_simular() -> None:
    st.title("🎲 Simulador de Resultados (Admin)")

    st.warning("⚠️ Esta página é apenas para demonstração. Simula resultados de eventos.")

    eventos_pendentes = [e for e in st.session_state.eventos if not e.finalizado]

    if not eventos_pendentes:
        st.info("Não há eventos pendentes para finalizar.")
        return

    evento_selecionado_id = st.selectbox(
        "Selecione um evento para finalizar:",
        [e.id for e in eventos_pendentes],
        format_func=lambda x: f"#{x} - {next(e.time_casa for e in eventos_pendentes if e.id == x)} vs {next(e.time_fora for e in eventos_pendentes if e.id == x)}"
    )

    evento_idx = next(i for i, e in enumerate(st.session_state.eventos) if e.id == evento_selecionado_id)
    evento = st.session_state.eventos[evento_idx]

    st.markdown(f"### {evento.time_casa} vs {evento.time_fora}")
    st.write(f"**Campeonato:** {evento.campeonato}")

    col1, col2 = st.columns([2, 1])

    with col1:
        opcoes_resultado = []
        if evento.odd_empate is not None:
            opcoes_resultado.extend([
                TipoAposta.VITORIA_CASA.value,
                TipoAposta.EMPATE.value,
                TipoAposta.VITORIA_FORA.value
            ])
        else:
            opcoes_resultado.extend([
                TipoAposta.VITORIA_CASA.value,
                TipoAposta.VITORIA_FORA.value
            ])

        resultado_escolhido_display = st.radio(
            "Escolha o resultado:",
            opcoes_resultado,
            key=f"resultado_display_{evento.id}"
        )

    with col2:
        if st.button("🎲 Simular Resultado", use_container_width=True):
            evento_selecionado = st.session_state.eventos[evento_idx]

            if evento_selecionado.odd_empate is not None:
                opcoes_resultado_evento = [
                    TipoAposta.VITORIA_CASA.value,
                    TipoAposta.EMPATE.value,
                    TipoAposta.VITORIA_FORA.value
                ]
            else:
                opcoes_resultado_evento = [
                    TipoAposta.VITORIA_CASA.value,
                    TipoAposta.VITORIA_FORA.value
                ]

            resultado_escolhido = st.selectbox(
                "Selecione o resultado:",
                opcoes_resultado_evento,
                key=f"resultado_{evento_selecionado.id}"
            )

            if st.button(f"✅ Confirmar resultado: {resultado_escolhido}", key=f"confirmar_{evento_selecionado.id}"):
                finalizar_evento(evento_selecionado, resultado_escolhido, st.session_state.usuarios)
                st.success(f"Evento finalizado! Resultado: {resultado_escolhido}")
                st.balloons()
                st.rerun()


def _mostrar_historico_cassino(apostas_cassino: List[ApostaCassino]) -> None:
    filtro_cassino = st.selectbox(
        "Filtrar por jogo:",
        ["Todos", "Roleta", "Tigrinho", "Aviãozinho"],
        key="filtro_cassino"
    )

    apostas_filtradas = apostas_cassino
    if filtro_cassino != "Todos":
        apostas_filtradas = [a for a in apostas_cassino if a.tipo_jogo.value == filtro_cassino]

    apostas_ordenadas = sorted(apostas_filtradas, key=lambda x: x.data_aposta, reverse=True)

    for aposta in apostas_ordenadas:
        emoji_jogo = "🎡" if aposta.tipo_jogo == TipoJogoCassino.ROLETA else "🐯" if aposta.tipo_jogo == TipoJogoCassino.TIGRINHO else "✈️"
        cor_status = "green" if aposta.ganhou else "red"

        with st.container():
            st.markdown(f"""
            <div style="background: rgba(26, 31, 58, 0.6); padding: 15px; border-radius: 10px;
                        border-left: 5px solid {cor_status}; margin: 10px 0;">
                <h4>{emoji_jogo} {aposta.tipo_jogo.value}</h4>
                <p><strong>Previsão:</strong> {aposta.previsao}</p>
                <p><strong>Valor:</strong> {formatar_moeda(aposta.valor)} | <strong>Multiplicador:</strong> {aposta.multiplicador}x</p>
                <p><strong>Data:</strong> {aposta.data_aposta.strftime('%d/%m/%Y %H:%M')}</p>
                <p><strong>Resultado:</strong> <span style="color: {cor_status}; font-weight: bold;">
                    {"GANHOU ✅" if aposta.ganhou else "PERDEU ❌"}
                </span></p>
                {f'<p><strong>Retorno:</strong> <span style="color: green; font-size: 18px; font-weight: bold;">{formatar_moeda(aposta.valor_retorno)}</span></p>' if aposta.ganhou else ''}
            </div>
            """, unsafe_allow_html=True)


def pagina_cassino() -> None:
    st.title("🎰 Cassino BetPro")

    usuario = st.session_state.usuarios[st.session_state.usuario_atual]

    tab1, tab2, tab3 = st.tabs(["🎡 Roleta", "🐯 Tigrinho", "✈️ Aviãozinho"])

    # ROLETA
    with tab1:
        st.markdown("### 🎡 Roleta Europeia")
        st.write("Aposte em números, cores ou paridade!")

        col1, col2 = st.columns([2, 1])

        with col1:
            tipo_aposta_roleta = st.selectbox(
                "Tipo de aposta:",
                ["Número (0-36)", "Cor (Vermelho/Preto)", "Paridade (Par/Ímpar)"],
                key="tipo_roleta"
            )

            if "Número" in tipo_aposta_roleta:
                numero_escolhido = st.number_input("Escolha um número (0-36):", min_value=0, max_value=36, value=7, key="numero_roleta")
                multiplicador = 35.0
                previsao = str(numero_escolhido)
                tipo_interno = "numero"
            elif "Cor" in tipo_aposta_roleta:
                cor_escolhida = st.radio("Escolha a cor:", ["vermelho", "preto"], key="cor_roleta")
                multiplicador = 2.0
                previsao = cor_escolhida
                tipo_interno = "cor"
            else:
                paridade_escolhida = st.radio("Escolha:", ["par", "impar"], key="paridade_roleta")
                multiplicador = 2.0
                previsao = paridade_escolhida
                tipo_interno = "paridade"

        with col2:
            valor_aposta = st.number_input(
                "Valor da aposta:",
                min_value=10.0,
                max_value=float(usuario.saldo),
                value=50.0,
                step=10.0,
                key="valor_roleta"
            )

            st.metric("Multiplicador", f"{multiplicador}x")
            st.metric("Retorno potencial", formatar_moeda(valor_aposta * multiplicador))

        if st.button("🎲 Girar Roleta", key="btn_roleta", use_container_width=True):
            if valor_aposta > usuario.saldo:
                st.error("Saldo insuficiente!")
            else:
                # Criar jogo
                jogo = JogoCassino(
                    id=st.session_state.proximo_cassino_id,
                    tipo=TipoJogoCassino.ROLETA,
                    data_jogo=datetime.now()
                )

                # Deduzir saldo
                usuario.deduzir_saldo(valor_aposta)

                # Mostrar animação de giro
                st.markdown("### 🎡 Girando a roleta...")
                placeholder_animacao = st.empty()
                
                # Simular giro com números aleatórios
                with placeholder_animacao.container():
                    st.markdown('<div class="roleta-mesa"><div class="roleta-centro roleta-girando">🎰</div></div>', unsafe_allow_html=True)
                
                time.sleep(3)
                
                # Jogar
                numero_resultado, cor_resultado, e_par = jogar_roleta()

                # Verificar vitória
                ganhou = calcular_resultado_roleta(numero_resultado, cor_resultado, e_par, tipo_interno, previsao)

                # Criar aposta
                aposta = ApostaCassino(
                    id=st.session_state.proximo_cassino_id,
                    usuario_id=usuario.id,
                    jogo_id=jogo.id,
                    tipo_jogo=TipoJogoCassino.ROLETA,
                    valor=valor_aposta,
                    multiplicador=multiplicador,
                    previsao=previsao,
                    data_aposta=datetime.now(),
                    finalizada=True,
                    ganhou=ganhou
                )

                # Finalizar aposta
                finalizar_aposta_cassino(aposta, ganhou, usuario)

                st.session_state.apostas_cassino.append(aposta)
                st.session_state.proximo_cassino_id += 1

                # Mostrar resultado
                placeholder_animacao.empty()
                
                if cor_resultado == "verde":
                    cor_display = "🟢"
                    cor_hex = "#00FF00"
                elif cor_resultado == "vermelho":
                    cor_display = "🔴"
                    cor_hex = "#FF0000"
                else:
                    cor_display = "⚫"
                    cor_hex = "#000000"

                st.markdown(f"""
                <div class="resultado-destaque" style="background: linear-gradient(135deg, {cor_hex}40 0%, {cor_hex}20 100%);">
                    {cor_display} NÚMERO {numero_resultado} ({cor_resultado.upper()})
                </div>
                """, unsafe_allow_html=True)

                if ganhou:
                    st.success(f"🎉 VOCÊ GANHOU {formatar_moeda(aposta.valor_retorno)}!")
                    st.balloons()
                else:
                    st.error(f"😢 Você perdeu {formatar_moeda(valor_aposta)}")

                time.sleep(2)

    # TIGRINHO
    with tab2:
        st.markdown("### 🐯 Fortune Tiger")
        st.write("Aposte no Tigre, Dragão ou Empate!")

        col1, col2 = st.columns([2, 1])

        with col1:
            escolha_tigrinho = st.radio(
                "Faça sua escolha:",
                ["🐯 Tigre (2x)", "🐉 Dragão (2x)", "🤝 Empate (8x)"],
                key="escolha_tigrinho"
            )

            if "Tigre" in escolha_tigrinho:
                previsao_tiger = "tigre"
                mult_tiger = 2.0
            elif "Dragão" in escolha_tigrinho:
                previsao_tiger = "dragao"
                mult_tiger = 2.0
            else:
                previsao_tiger = "empate"
                mult_tiger = 8.0

        with col2:
            valor_aposta_tiger = st.number_input(
                "Valor da aposta:",
                min_value=10.0,
                max_value=float(usuario.saldo),
                value=50.0,
                step=10.0,
                key="valor_tiger"
            )

            st.metric("Retorno potencial", formatar_moeda(valor_aposta_tiger * mult_tiger))

        if st.button("🎮 Jogar", key="btn_tiger", use_container_width=True):
            if valor_aposta_tiger > usuario.saldo:
                st.error("Saldo insuficiente!")
            else:
                # Criar jogo
                jogo = JogoCassino(
                    id=st.session_state.proximo_cassino_id,
                    tipo=TipoJogoCassino.TIGRINHO,
                    data_jogo=datetime.now()
                )

                # Deduzir saldo
                usuario.deduzir_saldo(valor_aposta_tiger)

                # Mostrar animação de slots
                st.markdown("### 🎰 Girando os slots...")
                placeholder_slots = st.empty()
                
                opcoes_slots = ["🐯", "🐉", "🤝"]
                
                # Animação de giro (5 voltas)
                for i in range(15):
                    slot1 = random.choice(opcoes_slots)
                    slot2 = random.choice(opcoes_slots)
                    slot3 = random.choice(opcoes_slots)
                    
                    with placeholder_slots.container():
                        st.markdown(f"""
                        <div class="slot-container">
                            <div class="slot">{slot1}</div>
                            <div class="slot">{slot2}</div>
                            <div class="slot">{slot3}</div>
                        </div>
                        """, unsafe_allow_html=True)
                    
                    time.sleep(0.15)
                
                # Jogar
                resultado_tiger = jogar_tigrinho()
                ganhou_tiger = resultado_tiger == previsao_tiger

                # Criar aposta
                aposta = ApostaCassino(
                    id=st.session_state.proximo_cassino_id,
                    usuario_id=usuario.id,
                    jogo_id=jogo.id,
                    tipo_jogo=TipoJogoCassino.TIGRINHO,
                    valor=valor_aposta_tiger,
                    multiplicador=mult_tiger,
                    previsao=previsao_tiger,
                    data_aposta=datetime.now(),
                    finalizada=True,
                    ganhou=ganhou_tiger
                )

                # Finalizar aposta
                finalizar_aposta_cassino(aposta, ganhou_tiger, usuario)

                st.session_state.apostas_cassino.append(aposta)
                st.session_state.proximo_cassino_id += 1

                # Mostrar resultado final
                placeholder_slots.empty()
                
                emoji_resultado = "🐯" if resultado_tiger == "tigre" else "🐉" if resultado_tiger == "dragao" else "🤝"
                st.markdown(f"""
                <div class="resultado-destaque">
                    {emoji_resultado} {emoji_resultado} {emoji_resultado}<br>
                    {resultado_tiger.upper()}
                </div>
                """, unsafe_allow_html=True)

                if ganhou_tiger:
                    st.success(f"🎉 VOCÊ GANHOU {formatar_moeda(aposta.valor_retorno)}!")
                    st.balloons()
                else:
                    st.error(f"😢 Você perdeu {formatar_moeda(valor_aposta_tiger)}")

                time.sleep(2)

    # AVIÃOZINHO
    with tab3:
        st.markdown("### ✈️ Aviãozinho (Crash)")
        st.write("Retire seu dinheiro antes do avião cair!")

        col1, col2 = st.columns([2, 1])

        with col1:
            multiplicador_alvo = st.slider(
                "Multiplicador alvo:",
                min_value=1.1,
                max_value=10.0,
                value=2.0,
                step=0.1,
                key="mult_aviao"
            )

            st.info(f"O avião precisa atingir **{multiplicador_alvo}x** para você ganhar!")

        with col2:
            valor_aposta_aviao = st.number_input(
                "Valor da aposta:",
                min_value=10.0,
                max_value=float(usuario.saldo),
                value=50.0,
                step=10.0,
                key="valor_aviao"
            )

            st.metric("Retorno potencial", formatar_moeda(valor_aposta_aviao * multiplicador_alvo))

        if st.button("✈️ Decolar", key="btn_aviao", use_container_width=True):
            if valor_aposta_aviao > usuario.saldo:
                st.error("Saldo insuficiente!")
            else:
                # Criar jogo
                jogo = JogoCassino(
                    id=st.session_state.proximo_cassino_id,
                    tipo=TipoJogoCassino.AVIÃOZINHO,
                    data_jogo=datetime.now()
                )

                # Deduzir saldo
                usuario.deduzir_saldo(valor_aposta_aviao)

                # Animação do avião decolando
                st.markdown("### ✈️ Avião decolando...")
                placeholder_aviao = st.empty()
                
                # Simular voo com multiplicador crescente
                multiplicador_atual = 1.0
                intervalo = 0.1
                
                for _ in range(30):
                    multiplicador_atual += random.uniform(0.05, 0.15)
                    
                    with placeholder_aviao.container():
                        st.markdown(f"""
                        <div class="aviao-voando">✈️</div>
                        <div class="resultado-destaque" style="font-size: 48px;">
                            {multiplicador_atual:.2f}x
                        </div>
                        """, unsafe_allow_html=True)
                    
                    time.sleep(intervalo)
                    
                    # Chance aleatória de cair a cada iteração
                    if random.random() < 0.08:
                        break
                
                # Jogar (resultado final)
                multiplicador_crash = jogar_aviãozinho()
                ganhou_aviao = multiplicador_crash >= multiplicador_alvo

                # Criar aposta
                aposta = ApostaCassino(
                    id=st.session_state.proximo_cassino_id,
                    usuario_id=usuario.id,
                    jogo_id=jogo.id,
                    tipo_jogo=TipoJogoCassino.AVIÃOZINHO,
                    valor=valor_aposta_aviao,
                    multiplicador=multiplicador_alvo if ganhou_aviao else 0.0,
                    previsao=f"{multiplicador_alvo}x",
                    data_aposta=datetime.now(),
                    finalizada=True,
                    ganhou=ganhou_aviao
                )

                # Finalizar aposta
                finalizar_aposta_cassino(aposta, ganhou_aviao, usuario)

                st.session_state.apostas_cassino.append(aposta)
                st.session_state.proximo_cassino_id += 1

                # Mostrar resultado
                placeholder_aviao.empty()
                
                st.markdown(f"""
                <div class="resultado-destaque" style="background: linear-gradient(135deg, #FF0000 0%, #8B0000 100%);">
                    💥 CRASH EM {multiplicador_crash:.2f}x
                </div>
                """, unsafe_allow_html=True)

                if ganhou_aviao:
                    st.success(f"🎉 Você retirou a tempo! Ganhou {formatar_moeda(aposta.valor_retorno)}!")
                    st.balloons()
                else:
                    st.error(f"💥 O avião caiu antes! Você perdeu {formatar_moeda(valor_aposta_aviao)}")

                time.sleep(2)


def main() -> None:
    inicializar_sessao()

    if st.session_state.usuario_atual is None:
        pagina_login()
    else:
        usuario = st.session_state.usuarios[st.session_state.usuario_atual]

        with st.sidebar:
            st.markdown(f"### 👤 {usuario.nome}")
            st.markdown(f"### 💰 {formatar_moeda(usuario.saldo)}")

            st.markdown("---")

            pagina = st.radio(
                "Menu:",
                ["🎯 Dashboard", "🏆 Eventos", "🎰 Cassino", "📋 Histórico", "🎲 Simular Resultados"],
                key="menu_navegacao"
            )

            st.markdown("---")

            if st.button("🚪 Sair", use_container_width=True):
                st.session_state.usuario_atual = None
                st.rerun()

        if pagina == "🎯 Dashboard":
            pagina_dashboard(usuario)
        elif pagina == "🏆 Eventos":
            pagina_eventos()
        elif pagina == "🎰 Cassino":
            pagina_cassino()
        elif pagina == "📋 Histórico":
            pagina_historico()
        elif pagina == "🎲 Simular Resultados":
            pagina_simular()


if __name__ == "__main__":
    main()
