import json
import os
import sys
import streamlit as st

# Garantir que o directório raiz está no path
ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from src.tools import (
    _ler_json,
    CAIXA_SAIDA_PATH,
    CALENDARIO_PATH,
    ARQUIVO_MORTO_PATH,
    FINANCEIRO_PATH,
    UPLOADS_PATH,
    WORKFLOWS_PATH,
    GERADOS_PATH,
    DOCUMENTOS_GERADOS_METADATA_PATH,
    DATA_DIR,
    registar_upload_documento,
)
from src.agent import AgenteGDG

# ---------------------------------------------------------------------------
# Configuração da Página
# ---------------------------------------------------------------------------

st.set_page_config(
    page_title="GDG Maputo · Agentic AI",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# CSS Customizado – Design Premium
# ---------------------------------------------------------------------------

st.markdown("""
<style>
    /* ---- Import Google Fonts ---- */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

    /* ---- Global ---- */
    .stApp {
        font-family: 'Inter', sans-serif;
    }

    /* ---- Sidebar ---- */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f0f23 0%, #1a1a3e 50%, #0d0d2b 100%);
    }
    section[data-testid="stSidebar"] * {
        color: #e0e0ff !important;
    }
    section[data-testid="stSidebar"] .stTextInput input {
        background-color: rgba(255,255,255,0.08) !important;
        border: 1px solid rgba(255,255,255,0.15) !important;
        border-radius: 10px !important;
        color: #ffffff !important;
    }
    section[data-testid="stSidebar"] .stTextInput input:focus {
        border-color: #7c6aff !important;
        box-shadow: 0 0 0 2px rgba(124,106,255,0.3) !important;
    }

    /* ---- Header / Title ---- */
    .hero-title {
        background: linear-gradient(135deg, #7c6aff 0%, #c06aff 50%, #ff6ab3 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 2.4rem;
        font-weight: 800;
        letter-spacing: -0.5px;
        margin-bottom: 0;
        line-height: 1.2;
    }
    .hero-subtitle {
        color: #8888aa;
        font-size: 1.05rem;
        font-weight: 400;
        margin-top: 4px;
    }
    .hero-badge {
        display: inline-block;
        background: linear-gradient(135deg, #7c6aff, #c06aff);
        color: white !important;
        padding: 4px 14px;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 600;
        letter-spacing: 0.5px;
        margin-bottom: 10px;
    }

    /* ---- Glass Cards ---- */
    .glass-card {
        background: rgba(255,255,255,0.04);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 16px;
        padding: 20px;
        margin-bottom: 16px;
        backdrop-filter: blur(12px);
        transition: all 0.3s ease;
    }
    .glass-card:hover {
        border-color: rgba(124,106,255,0.3);
        box-shadow: 0 8px 32px rgba(124,106,255,0.1);
        transform: translateY(-2px);
    }
    .glass-card h4 {
        margin: 0 0 12px 0;
        font-weight: 600;
    }

    /* ---- Action Log ---- */
    .action-item {
        background: rgba(124,106,255,0.08);
        border-left: 3px solid #7c6aff;
        padding: 10px 14px;
        border-radius: 0 10px 10px 0;
        margin-bottom: 8px;
        font-size: 0.88rem;
        animation: slideIn 0.4s ease-out;
    }
    @keyframes slideIn {
        from { opacity: 0; transform: translateX(-20px); }
        to { opacity: 1; transform: translateX(0); }
    }

    /* ---- Stat Cards ---- */
    .stat-card {
        background: linear-gradient(135deg, rgba(124,106,255,0.15), rgba(192,106,255,0.08));
        border: 1px solid rgba(124,106,255,0.2);
        border-radius: 14px;
        padding: 18px;
        text-align: center;
        transition: all 0.3s ease;
    }
    .stat-card:hover {
        transform: scale(1.03);
        box-shadow: 0 6px 24px rgba(124,106,255,0.15);
    }
    .stat-number {
        font-size: 2rem;
        font-weight: 800;
        background: linear-gradient(135deg, #7c6aff, #ff6ab3);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .stat-label {
        font-size: 0.82rem;
        color: #8888aa;
        margin-top: 4px;
        font-weight: 500;
    }

    /* ---- Data Cards (Tabs) ---- */
    .data-card {
        background: rgba(255,255,255,0.03);
        border: 1px solid rgba(255,255,255,0.07);
        border-radius: 12px;
        padding: 16px;
        margin-bottom: 10px;
        transition: all 0.2s ease;
    }
    .data-card:hover {
        background: rgba(255,255,255,0.06);
        border-color: rgba(124,106,255,0.25);
    }

    /* ---- Chat Bubbles ---- */
    .chat-user {
        background: linear-gradient(135deg, #7c6aff, #9c6aff);
        color: white;
        padding: 14px 18px;
        border-radius: 18px 18px 4px 18px;
        margin: 8px 0;
        max-width: 85%;
        margin-left: auto;
        font-size: 0.92rem;
        box-shadow: 0 4px 16px rgba(124,106,255,0.25);
    }
    .chat-agent {
        background: rgba(255,255,255,0.06);
        border: 1px solid rgba(255,255,255,0.1);
        padding: 14px 18px;
        border-radius: 18px 18px 18px 4px;
        margin: 8px 0;
        max-width: 85%;
        font-size: 0.92rem;
    }

    /* ---- Tabs ---- */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 10px 10px 0 0;
        padding: 10px 20px;
        font-weight: 600;
    }

    /* ---- Status dots ---- */
    .status-dot {
        display: inline-block;
        width: 8px;
        height: 8px;
        border-radius: 50%;
        margin-right: 6px;
    }
    .status-enviado { background: #4ade80; }
    .status-confirmado { background: #60a5fa; }
    .status-pendente { background: #fbbf24; }
    .status-vencido { background: #f87171; }
    .status-pago { background: #4ade80; }
    .status-recebido { background: #4ade80; }
    .status-processado { background: #a78bfa; }
    .status-ativo { background: #60a5fa; }

    /* ---- Pulse animation for active agent ---- */
    .pulse {
        animation: pulse 2s infinite;
    }
    @keyframes pulse {
        0% { opacity: 1; }
        50% { opacity: 0.5; }
        100% { opacity: 1; }
    }

    /* ---- Scrollbar ---- */
    ::-webkit-scrollbar { width: 6px; }
    ::-webkit-scrollbar-track { background: transparent; }
    ::-webkit-scrollbar-thumb {
        background: rgba(124,106,255,0.3);
        border-radius: 3px;
    }

    /* ---- Streamlit overrides ---- */
    .stChatMessage {
        border-radius: 16px !important;
    }
    div[data-testid="stExpander"] {
        border: 1px solid rgba(255,255,255,0.08) !important;
        border-radius: 12px !important;
    }
</style>
""", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Session State
# ---------------------------------------------------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []
if "agent" not in st.session_state:
    st.session_state.agent = None
if "actions" not in st.session_state:
    st.session_state.actions = []
if "api_key_set" not in st.session_state:
    st.session_state.api_key_set = False


# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------

with st.sidebar:
    st.markdown('<div class="hero-badge">GDG MAPUTO 2026</div>', unsafe_allow_html=True)
    st.markdown("## 🤖 Agentic AI Demo")
    st.markdown("---")

    # API Key
    st.markdown("### 🔑 Configuração")
    api_key = st.text_input(
        "Gemini API Key",
        type="password",
        placeholder="Cole a sua API key aqui...",
        help="Obtenha a sua chave em aistudio.google.com",
    )

    if api_key:
        if not st.session_state.api_key_set or st.session_state.get("_last_key") != api_key:
            try:
                st.session_state.agent = AgenteGDG(api_key=api_key)
                st.session_state.api_key_set = True
                st.session_state._last_key = api_key
                st.success("✅ Agente conectado!")
            except Exception as e:
                st.error(f"❌ Erro: {e}")
                st.session_state.api_key_set = False
    else:
        st.session_state.api_key_set = False

    st.markdown("---")

    # Configuração do Google Calendar
    st.markdown("### 📅 Google Calendar API")
    upload_cred = st.file_uploader(
        "Upload credentials.json",
        type=["json"],
        help="Carregue as credenciais de cliente OAuth 2.0 (Desktop app) geradas no Google Cloud Console.",
        key="uploader_credentials"
    )
    if upload_cred is not None:
        try:
            cred_data = json.load(upload_cred)
            with open(os.path.join(DATA_DIR, "credentials.json"), "w") as f:
                json.dump(cred_data, f)
            st.success("✅ credentials.json guardado!")
        except Exception as e:
            st.error(f"Erro ao ler credentials.json: {e}")

    token_existe = os.path.exists(os.path.join(DATA_DIR, "token.json"))
    cred_existe = os.path.exists(os.path.join(DATA_DIR, "credentials.json"))

    if token_existe:
        st.markdown("<p style='color: #4ade80; font-size: 0.85rem; font-weight: 600;'>🟢 Google Agenda Ligada</p>", unsafe_allow_html=True)
    elif cred_existe:
        st.markdown("<p style='color: #fbbf24; font-size: 0.85rem; font-weight: 600;'>🟡 Aguardando login (browser local)</p>", unsafe_allow_html=True)
    else:
        st.markdown("<p style='color: #f87171; font-size: 0.85rem; font-weight: 600;'>🔴 Modo Simulação</p>", unsafe_allow_html=True)

    if token_existe or cred_existe:
        if st.button("🔌 Desconectar Calendário", use_container_width=True, type="secondary"):
            for f_name in ["token.json", "credentials.json"]:
                p = os.path.join(DATA_DIR, f_name)
                if os.path.exists(p):
                    os.remove(p)
            st.rerun()

    st.markdown("---")

    # Stats rápidas
    st.markdown("### 📊 Painel Rápido")
    emails = _ler_json(CAIXA_SAIDA_PATH)
    eventos = _ler_json(CALENDARIO_PATH)
    docs = _ler_json(ARQUIVO_MORTO_PATH)
    uploads = _ler_json(UPLOADS_PATH)
    gerados = _ler_json(DOCUMENTOS_GERADOS_METADATA_PATH)
    workflows = _ler_json(WORKFLOWS_PATH)

    col1, col2 = st.columns(2)
    with col1:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-number">{len(emails)}</div>
            <div class="stat-label">📧 E-mails</div>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-number">{len(eventos)}</div>
            <div class="stat-label">📅 Reuniões</div>
        </div>
        """, unsafe_allow_html=True)

    col3, col4 = st.columns(2)
    with col3:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-number">{len(docs) + len(uploads) + len(gerados)}</div>
            <div class="stat-label">📄 Documentos</div>
        </div>
        """, unsafe_allow_html=True)
    with col4:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-number">{len(workflows)}</div>
            <div class="stat-label">🔄 Workflows</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    # Exemplos
    st.markdown("### 💡 Exemplos de Prompts")
    exemplos = [
        "Mande um email para dusterservice08@gmail.com avisando que a fatura de Junho foi aprovada.",
        "Agende uma reunião para amanhã às 14h sobre o projecto GovTech com a equipa.",
        "Qual é a nossa situação financeira? Temos faturas pendentes?",
        "Cria um workflow de aprovação de despesas com 4 etapas.",
        "Organiza o contrato da TechServ na categoria de fornecedores e envia um email de confirmação.",
        "Gere um documento em Markdown com a acta da reunião de hoje e guarde na pasta 'reunioes'.",
        "Quais documentos foram enviados hoje?",
        "Lista os documentos pendentes de aprovação.",
        "Cria um workflow para gestão de férias com aprovação de gestor e RH."
    ]
    for ex in exemplos:
        if st.button(f"📌 {ex[:60]}...", key=f"ex_{hash(ex)}", use_container_width=True):
            st.session_state._pending_example = ex

    st.markdown("---")

    # Limpar dados
    st.markdown("### ⚙️ Administração")
    if st.button("🗑️ Limpar Todos os Dados", use_container_width=True, type="secondary"):
        for path in [CAIXA_SAIDA_PATH, CALENDARIO_PATH, ARQUIVO_MORTO_PATH, UPLOADS_PATH, WORKFLOWS_PATH]:
            if os.path.exists(path):
                os.remove(path)
        st.session_state.messages = []
        st.session_state.actions = []
        if st.session_state.agent:
            try:
                st.session_state.agent = AgenteGDG(api_key=api_key)
            except Exception:
                pass
        st.rerun()

    if st.button("💬 Limpar Chat", use_container_width=True, type="secondary"):
        st.session_state.messages = []
        st.session_state.actions = []
        if st.session_state.agent and api_key:
            try:
                st.session_state.agent = AgenteGDG(api_key=api_key)
            except Exception:
                pass
        st.rerun()

    st.markdown("---")
    st.markdown(
        '<p style="text-align:center; font-size:0.75rem; opacity:0.5;">'
        'Construído com ❤️ para o GDG Maputo<br>'
        'Powered by Gemini + Streamlit'
        '</p>',
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Main Content
# ---------------------------------------------------------------------------

# Header
st.markdown("""
<div style="margin-bottom: 24px;">
    <div class="hero-badge">LIVE DEMO</div>
    <div class="hero-title">Agentic AI Assistant</div>
    <div class="hero-subtitle">
        Assistente inteligente com Function Calling autónomo · Powered by Gemini
    </div>
</div>
""", unsafe_allow_html=True)


# Layout principal: Chat + Actions
chat_col, action_col = st.columns([3, 1])

with action_col:
    st.markdown("#### 🎯 Ações do Agente")
    action_container = st.container(height=500)
    with action_container:
        if st.session_state.actions:
            for i, action in enumerate(st.session_state.actions):
                st.markdown(f'<div class="action-item">{action}</div>', unsafe_allow_html=True)
        else:
            st.markdown(
                '<p style="text-align:center; color:#666; padding:40px 10px; font-size:0.85rem;">'
                '🤖 As ações do agente aparecerão aqui em tempo real...</p>',
                unsafe_allow_html=True,
            )

with chat_col:
    # Chat container
    chat_container = st.container(height=500)
    with chat_container:
        if not st.session_state.messages:
            st.markdown("""
            <div style="text-align:center; padding: 60px 20px;">
                <div style="font-size: 4rem; margin-bottom: 16px;">🤖</div>
                <h3 style="margin-bottom: 8px;">Olá! Como posso ajudar?</h3>
                <p style="color: #888; max-width: 500px; margin: 0 auto;">
                    Posso enviar e-mails, agendar reuniões, organizar documentos,
                    consultar finanças e criar workflows — tudo numa só conversa!
                </p>
            </div>
            """, unsafe_allow_html=True)
        else:
            for msg in st.session_state.messages:
                with st.chat_message(msg["role"], avatar="👤" if msg["role"] == "user" else "🤖"):
                    st.markdown(msg["content"])

    # Input
    prompt = st.chat_input(
        "Digite a sua instrução aqui... (ex: 'Envie um email e agende uma reunião')",
        disabled=not st.session_state.api_key_set,
    )

    # Verificar se há exemplo pendente
    if hasattr(st.session_state, '_pending_example') and st.session_state._pending_example:
        prompt = st.session_state._pending_example
        st.session_state._pending_example = None

    if prompt:
        if not st.session_state.api_key_set:
            st.warning("⚠️ Configure a API Key na barra lateral primeiro!")
        else:
            # Adicionar mensagem do utilizador
            st.session_state.messages.append({"role": "user", "content": prompt})

            with chat_container:
                with st.chat_message("user", avatar="👤"):
                    st.markdown(prompt)

            # Processar com o agente
            with chat_container:
                with st.chat_message("assistant", avatar="🤖"):
                    with st.spinner("🧠 A pensar e a executar ferramentas..."):
                        try:
                            response = st.session_state.agent.enviar_mensagem(prompt)

                            # Registar ações
                            if st.session_state.agent.action_log:
                                for action in st.session_state.agent.action_log:
                                    st.session_state.actions.append(action)

                            st.markdown(response)
                            st.session_state.messages.append({"role": "assistant", "content": response})

                        except Exception as e:
                            error_msg = f"❌ Erro ao processar: {str(e)}"
                            st.error(error_msg)
                            st.session_state.messages.append({"role": "assistant", "content": error_msg})

            st.rerun()


# ---------------------------------------------------------------------------
# Tabs – Visualização de Dados
# ---------------------------------------------------------------------------

st.markdown("---")
st.markdown("### 📋 Estado do Sistema")

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📧 Caixa de Saída",
    "📅 Calendário",
    "📄 Arquivo",
    "💰 Finanças",
    "🔄 Workflows",
])

# ---- Tab 1: E-mails ----
with tab1:
    emails = _ler_json(CAIXA_SAIDA_PATH)
    if not emails:
        st.info("📭 Nenhum e-mail enviado ainda. Peça ao agente para enviar um!")
    else:
        for email in reversed(emails):
            with st.expander(f"📧 {email.get('assunto', 'Sem assunto')} → {email.get('destinatario', '?')}", expanded=False):
                c1, c2, c3 = st.columns(3)
                c1.metric("Destinatário", email.get("destinatario", "—"))
                c2.metric("Data", email.get("data_envio", "—"))
                c3.metric("Estado", email.get("estado", "—").upper())
                st.markdown("**Corpo:**")
                st.markdown(f"> {email.get('corpo', '—')}")
                st.caption(f"🆔 ID: {email.get('id', '—')}")

# ---- Tab 2: Calendário ----
with tab2:
    eventos = _ler_json(CALENDARIO_PATH)
    if not eventos:
        st.info("📅 Nenhuma reunião agendada. Peça ao agente para agendar uma!")
    else:
        for evento in reversed(eventos):
            with st.expander(f"📅 {evento.get('titulo', 'Sem título')} · {evento.get('data_hora', '?')}", expanded=False):
                c1, c2, c3 = st.columns(3)
                c1.metric("Data/Hora", evento.get("data_hora", "—"))
                c2.metric("Duração", f"{evento.get('duracao_minutos', 0)} min")
                c3.metric("Estado", evento.get("estado", "—").upper())
                st.markdown(f"**Participantes:** {', '.join(evento.get('participantes', []))}")
                meet = evento.get("meet_link", "")
                if meet:
                    st.markdown(f"🔗 **Google Meet:** `{meet}`")
                st.caption(f"🆔 ID: {evento.get('id', '—')} · Criado: {evento.get('criado_em', '—')}")

# ---- Tab 3: Arquivo ----
with tab3:
    docs = _ler_json(ARQUIVO_MORTO_PATH)
    uploads = _ler_json(UPLOADS_PATH)
    all_docs = docs + uploads
    if not all_docs:
        st.info("📁 Nenhum documento arquivado. Peça ao agente para organizar papelada!")
    else:
        for doc in reversed(all_docs):
            nome = doc.get("nome_documento") or doc.get("nome_ficheiro", "Documento")
            categoria = doc.get("categoria") or doc.get("tipo_ficheiro", "geral")
            with st.expander(f"📄 {nome} · 🏷️ {categoria}", expanded=False):
                c1, c2 = st.columns(2)
                c1.metric("Categoria", categoria.upper())
                data = doc.get("data_arquivo") or doc.get("data_upload", "—")
                c2.metric("Data", data)
                caminho = doc.get("caminho_simulado") or doc.get("armazenamento", "—")
                st.markdown(f"📁 **Caminho:** `{caminho}`")
                if "dados_extraidos" in doc:
                    st.json(doc["dados_extraidos"])
                if "resumo_conteudo" in doc:
                    st.markdown(f"**Resumo:** {doc['resumo_conteudo']}")
                st.caption(f"🆔 ID: {doc.get('id', '—')}")

# ---- Tab 4: Finanças ----
with tab4:
    financas = _ler_json(FINANCEIRO_PATH)
    if not financas:
        st.info("💰 Nenhum dado financeiro disponível.")
    else:
        # Resumo em cards
        total_receita = sum(f["valor"] for f in financas if f.get("tipo") in ("receita", "fatura_emitida") and f.get("estado") in ("recebido", "pago"))
        total_despesa = sum(f["valor"] for f in financas if f.get("tipo") == "despesa")
        total_pendente = sum(f["valor"] for f in financas if f.get("estado") == "pendente")
        total_vencido = sum(f["valor"] for f in financas if f.get("estado") == "vencido")

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("💰 Receitas", f"{total_receita:,.0f} MZN")
        c2.metric("💸 Despesas", f"{total_despesa:,.0f} MZN")
        c3.metric("⏳ Pendente", f"{total_pendente:,.0f} MZN")
        c4.metric("🚨 Vencido", f"{total_vencido:,.0f} MZN")

        st.markdown("---")
        for fin in financas:
            estado = fin.get("estado", "")
            status_class = f"status-{estado}"
            with st.expander(f"{'💰' if 'receita' in fin.get('tipo','') else '💸'} {fin.get('descricao', '?')} · {fin.get('valor', 0):,.0f} MZN", expanded=False):
                c1, c2, c3 = st.columns(3)
                c1.metric("Tipo", fin.get("tipo", "—").replace("_", " ").title())
                c2.metric("Valor", f"{fin.get('valor', 0):,.2f} MZN")
                c3.metric("Estado", estado.upper())
                st.caption(f"🆔 {fin.get('id', '—')} · Data: {fin.get('data', '—')}")

# ---- Tab 5: Workflows ----
with tab5:
    workflows = _ler_json(WORKFLOWS_PATH)
    if not workflows:
        st.info("🔄 Nenhum workflow criado. Peça ao agente para criar um fluxo de trabalho!")
    else:
        for wf in reversed(workflows):
            with st.expander(f"🔄 {wf.get('nome', 'Workflow')} · 👤 {wf.get('responsavel', '?')}", expanded=False):
                c1, c2, c3 = st.columns(3)
                c1.metric("Estado", wf.get("estado_geral", "—").upper())
                c2.metric("Progresso", wf.get("progresso", "0%"))
                c3.metric("Criado", wf.get("criado_em", "—"))
                st.markdown(f"**Descrição:** {wf.get('descricao', '—')}")
                st.markdown("**Etapas:**")
                for i, etapa in enumerate(wf.get("etapas", [])):
                    nome_etapa = etapa.get("etapa", etapa) if isinstance(etapa, dict) else str(etapa)
                    estado_etapa = etapa.get("estado", "pendente") if isinstance(etapa, dict) else "pendente"
                    icon = "✅" if estado_etapa == "completo" else "🔄" if estado_etapa == "em_progresso" else "⏳"
                    st.markdown(f"  {icon} **Etapa {i+1}:** {nome_etapa} `[{estado_etapa}]`")
                st.caption(f"🆔 ID: {wf.get('id', '—')}")


# ---------------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------------

st.markdown("---")
st.markdown("""
<div style="text-align:center; padding: 20px; opacity: 0.5;">
    <p style="font-size: 0.85rem;">
        🤖 <strong>GDG Maputo · Agentic AI Demo</strong> · Construído com Gemini + Streamlit<br>
        <span style="font-size: 0.75rem;">Todas as ações são simuladas para fins de demonstração</span>
    </p>
</div>
""", unsafe_allow_html=True)
