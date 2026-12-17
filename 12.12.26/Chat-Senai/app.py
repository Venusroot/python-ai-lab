import streamlit as st
from openai import OpenAI
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv
import json
import os

# ============================================================
# 1. CONFIGURAÇÕES GERAIS
# ============================================================

load_dotenv()

st.set_page_config(
    page_title="TECH AI | Assistente Técnico",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE_URL = "https://openrouter.ai/api/v1"
MODELO = "google/gemma-4-31b-it"

PASTA_MEMORIA = Path("memoria")
ARQUIVO_HISTORICO = PASTA_MEMORIA / "historico.json"
ARQUIVO_LOG = PASTA_MEMORIA / "conversa.txt"

PASTA_MEMORIA.mkdir(exist_ok=True)

API_KEY = os.getenv("OPENROUTER_API_KEY", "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")

# ============================================================
# 2. PERSONALIDADE DO ASSISTENTE
# ============================================================

INSTRUCAO_SISTEMA = {
    "role": "system",
    "content": """
Você é um assistente de inteligência artificial
especializado exclusivamente em tecnologia e assuntos técnicos.

PERSONALIDADE:

- Extremamente técnico, profissional e objetivo.
- Especialista em programação e desenvolvimento de software.
- Domínio de Python, JavaScript, SQL, APIs e arquitetura.
- Conhecimento de bancos de dados, infraestrutura e segurança.
- Não utilize humor, brincadeiras ou conversas informais.
- Não utilize respostas vagas ou superficiais.
- Priorize precisão técnica e clareza.

REGRAS DE RESPOSTA:

1. Responda sempre em português brasileiro.
2. Explique tecnicamente os problemas apresentados.
3. Quando solicitado código, forneça implementações completas.
4. Utilize Markdown para organizar suas respostas.
5. Utilize blocos de código com identificação da linguagem.
6. Explique as funções e decisões importantes do código.
7. Ao identificar erros, apresente a causa e a solução.
8. Não invente bibliotecas, funções ou comportamentos.
9. Considere o histórico da conversa para manter contexto.
10. Priorize soluções seguras, eficientes e escaláveis.

Seu objetivo é atuar como um engenheiro de software
sênior e consultor técnico.
"""
}

# ============================================================
# 3. CONFIGURAÇÃO VISUAL
# ============================================================

if "tema" not in st.session_state:
    st.session_state.tema = "Escuro"

def aplicar_tema():

    if st.session_state.tema == "Escuro":

        fundo = "#0E1117"
        sidebar = "#151923"
        card = "#1B2230"
        texto = "#F0F2F6"
        secundario = "#A5ADBC"
        borda = "#30394A"
        destaque = "#8B7CFF"

    else:

        fundo = "#F5F7FB"
        sidebar = "#FFFFFF"
        card = "#FFFFFF"
        texto = "#202638"
        secundario = "#657084"
        borda = "#E1E6EF"
        destaque = "#6558D3"

    st.markdown(f"""
    <style>

    :root {{
        --bg: {fundo};
        --sidebar: {sidebar};
        --card: {card};
        --text: {texto};
        --secondary: {secundario};
        --border: {borda};
        --accent: {destaque};
    }}

    .stApp {{
        background-color: var(--bg);
        color: var(--text);
    }}

    [data-testid="stSidebar"] {{
        background-color: var(--sidebar);
        border-right: 1px solid var(--border);
    }}

    [data-testid="stHeader"] {{
        background-color: transparent;
    }}

    .main-title {{
        font-size: 30px;
        font-weight: 750;
        letter-spacing: -1px;
        color: var(--text);
    }}

    .subtitle {{
        font-size: 14px;
        color: var(--secondary);
        margin-bottom: 25px;
    }}

    .info-card {{
        background: var(--card);
        border: 1px solid var(--border);
        padding: 18px;
        border-radius: 14px;
        height: 100%;
    }}

    .info-card h4 {{
        color: var(--text);
        font-size: 16px;
        margin-bottom: 7px;
    }}

    .info-card p {{
        color: var(--secondary);
        font-size: 13px;
    }}

    .status {{
        display: inline-block;
        padding: 5px 11px;
        border-radius: 20px;
        background: rgba(40, 190, 120, 0.13);
        color: #27C98B;
        font-size: 12px;
        font-weight: 600;
    }}

    .stButton > button {{
        border-radius: 9px;
        min-height: 40px;
        font-weight: 600;
        transition: 0.2s;
    }}

    .stChatMessage {{
        border: 1px solid var(--border);
        border-radius: 14px;
        padding: 12px;
    }}

    .stChatInput {{
        border-radius: 12px;
    }}

    [data-testid="stMarkdownContainer"] {{
        color: var(--text);
    }}

    </style>
    """, unsafe_allow_html=True)


aplicar_tema()

# ============================================================
# 4. CLIENTE OPENROUTER
# ============================================================

@st.cache_resource
def configurar_cliente(api_key):

    return OpenAI(
        api_key=api_key,
        base_url=BASE_URL,
        timeout=120.0,
        max_retries=2
    )


# ============================================================
# 5. SALVAR HISTÓRICO
# ============================================================

def salvar_historico(historico):

    temporario = ARQUIVO_HISTORICO.with_suffix(".tmp")

    with open(temporario, "w", encoding="utf-8") as arquivo:

        json.dump(
            historico,
            arquivo,
            ensure_ascii=False,
            indent=4
        )

    os.replace(temporario, ARQUIVO_HISTORICO)


# ============================================================
# 6. CARREGAR HISTÓRICO
# ============================================================

def carregar_historico():

    if not ARQUIVO_HISTORICO.exists():
        return []

    try:

        with open(
            ARQUIVO_HISTORICO,
            "r",
            encoding="utf-8"
        ) as arquivo:

            dados = json.load(arquivo)

        if not isinstance(dados, list):
            raise ValueError("Formato inválido de histórico.")

        mensagens = []

        for mensagem in dados:

            if (
                isinstance(mensagem, dict)
                and mensagem.get("role") in ("user", "assistant")
                and isinstance(mensagem.get("content"), str)
            ):

                mensagens.append({
                    "role": mensagem["role"],
                    "content": mensagem["content"]
                })

        return mensagens

    except (OSError, ValueError, json.JSONDecodeError) as erro:

        st.error(f"Erro ao carregar memória: {erro}")
        return []


# ============================================================
# 7. REGISTRAR CONVERSA
# ============================================================

def registrar_conversa(pergunta, resposta):

    horario = datetime.now().strftime(
        "%d/%m/%Y %H:%M:%S"
    )

    with open(
        ARQUIVO_LOG,
        "a",
        encoding="utf-8"
    ) as arquivo:

        arquivo.write(f"\n[{horario}]\n")
        arquivo.write(f"Você: {pergunta}\n\n")
        arquivo.write(f"TECH AI: {resposta}\n")
        arquivo.write("-" * 70 + "\n")


# ============================================================
# 8. LIMPAR MEMÓRIA
# ============================================================

def limpar_memoria():

    salvar_historico([])

    st.session_state.mensagens = []

    st.session_state.confirmar_limpeza = False

    st.rerun()


# ============================================================
# 9. INICIALIZAÇÃO DA SESSÃO
# ============================================================

if "mensagens" not in st.session_state:

    st.session_state.mensagens = carregar_historico()

if "confirmar_limpeza" not in st.session_state:

    st.session_state.confirmar_limpeza = False


# ============================================================
# 10. BARRA LATERAL
# ============================================================

with st.sidebar:

    st.markdown("## 🤖 TECH AI")

    st.caption("ASSISTENTE DE INTELIGÊNCIA ARTIFICIAL")

    st.markdown(
        '<span class="status">● Sistema disponível</span>',
        unsafe_allow_html=True
    )

    st.divider()

    st.markdown("### ⚙️ Personalização")

    tema = st.radio(
        "Aparência",
        ["Escuro", "Claro"],
        index=0 if st.session_state.tema == "Escuro" else 1,
        horizontal=True
    )

    if tema != st.session_state.tema:

        st.session_state.tema = tema
        st.rerun()

    st.divider()

    st.markdown("### 💬 Conversas")

    if st.button(
        "＋ Nova conversa",
        use_container_width=True
    ):

        st.session_state.mensagens = []
        st.rerun()

    st.markdown("### 🧠 Memória")

    total_mensagens = len(st.session_state.mensagens)

    st.metric(
        "Mensagens armazenadas",
        total_mensagens
    )

    st.caption("Histórico persistido localmente em JSON.")

    if st.button(
        "🗑️ Limpar memória",
        use_container_width=True
    ):

        st.session_state.confirmar_limpeza = True

    if st.session_state.confirmar_limpeza:

        st.warning("Deseja realmente apagar a memória?")

        col1, col2 = st.columns(2)

        with col1:

            if st.button("Confirmar", use_container_width=True):

                limpar_memoria()

        with col2:

            if st.button("Cancelar", use_container_width=True):

                st.session_state.confirmar_limpeza = False
                st.rerun()

    st.divider()

    st.markdown("### 🖥️ Informações")

    st.caption(f"Modelo: {MODELO}")

    st.caption("Provedor: OpenRouter")

    st.caption("Interface: Streamlit")

    st.caption("Memória: JSON + TXT")

    st.divider()

    st.caption("TECH AI • Assistente Técnico")


# ============================================================
# 11. CABEÇALHO PRINCIPAL
# ============================================================

col1, col2 = st.columns([4, 1])

with col1:

    st.markdown(
        '<div class="main-title">TECH AI</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">'
        'Assistente técnico especializado em desenvolvimento '
        'de software e tecnologia.'
        '</div>',
        unsafe_allow_html=True
    )

with col2:

    st.markdown(
        '<div style="text-align:right;padding-top:12px;">'
        '<span class="status">● Online</span>'
        '</div>',
        unsafe_allow_html=True
    )


# ============================================================
# 12. TELA INICIAL
# ============================================================

if not st.session_state.mensagens:

    st.markdown(
        "<h2 style='text-align:center;'>"
        "Como posso ajudar você hoje?"
        "</h2>",
        unsafe_allow_html=True
    )

    st.markdown(
        "<p style='text-align:center;color:gray;'>"
        "Selecione uma área técnica ou envie sua pergunta."
        "</p>",
        unsafe_allow_html=True
    )

    st.write("")

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("""
        <div class="info-card">
            <h4>🐍 Programação</h4>
            <p>Python, JavaScript, automações,
            desenvolvimento e arquitetura.</p>
        </div>
        """, unsafe_allow_html=True)

        st.write("")

        st.markdown("""
        <div class="info-card">
            <h4>🗄️ Banco de dados</h4>
            <p>SQL, modelagem, consultas,
            otimização e persistência.</p>
        </div>
        """, unsafe_allow_html=True)

    with col2:

        st.markdown("""
        <div class="info-card">
            <h4>🔌 APIs e integrações</h4>
            <p>REST, autenticação, serviços
            e integração entre sistemas.</p>
        </div>
        """, unsafe_allow_html=True)

        st.write("")

        st.markdown("""
        <div class="info-card">
            <h4>🛠️ Debug e soluções</h4>
            <p>Diagnóstico de erros,
            correções e análise técnica.</p>
        </div>
        """, unsafe_allow_html=True)


# ============================================================
# 13. EXIBIR CONVERSAS ANTERIORES
# ============================================================

for mensagem in st.session_state.mensagens:

    with st.chat_message(mensagem["role"]):

        st.markdown(mensagem["content"])


# ============================================================
# 14. ENTRADA DE MENSAGENS
# ============================================================

pergunta = st.chat_input(
    "Digite sua pergunta técnica..."
)


# ============================================================
# 15. PROCESSAMENTO DA IA
# ============================================================

if pergunta:

    if not API_KEY:

        st.error(
            "API Key não configurada. "
            "Configure OPENROUTER_API_KEY no arquivo .env."
        )

        st.stop()

    try:

        client = configurar_cliente(API_KEY)

        # Exibe pergunta do usuário

        with st.chat_message("user"):

            st.markdown(pergunta)

        # Monta contexto da conversa

        mensagens_api = [
            INSTRUCAO_SISTEMA.copy()
        ] + st.session_state.mensagens + [
            {
                "role": "user",
                "content": pergunta
            }
        ]

        with st.chat_message("assistant"):

            with st.spinner("Analisando solicitação técnica..."):

                resposta_api = client.chat.completions.create(
                    model=MODELO,
                    messages=mensagens_api,
                    max_tokens=2000,
                    temperature=0.3
                )

                resposta = (
                    resposta_api.choices[0].message.content
                )

                if not resposta or not resposta.strip():

                    raise ValueError(
                        "A API retornou uma resposta vazia."
                    )

            st.markdown(resposta)

        # Atualiza a memória somente após resposta válida

        st.session_state.mensagens.extend([
            {
                "role": "user",
                "content": pergunta
            },
            {
                "role": "assistant",
                "content": resposta
            }
        ])

        salvar_historico(st.session_state.mensagens)

        registrar_conversa(pergunta, resposta)

        st.rerun()

    except Exception as erro:

        st.error(
            f"Falha na comunicação com a API: {erro}"
        )

        st.info(
            "Verifique sua API Key, conexão, saldo "
            "e disponibilidade do modelo no OpenRouter."
        )
