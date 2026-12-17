
import os
import streamlit as st

from core.ai_client import (
    MODELS,
    SYSTEM_PROMPT,
    stream_response
)

from core.database import (
    init_db,
    create_conversation,
    list_conversations,
    conversation_exists,
    add_message,
    get_messages,
    update_conversation_title,
    delete_conversation
)

from components.speech import render_speech


# ============================================================
# CONFIGURAÇÃO
# ============================================================

st.set_page_config(
    page_title="Assistente IA 3.0",
    page_icon="AI",
    layout="wide",
    initial_sidebar_state="expanded"
)

init_db()


# ============================================================
# ESTADO DA APLICAÇÃO
# ============================================================

if "conversation_id" not in st.session_state:
    st.session_state.conversation_id = None

if "pending_prompt" not in st.session_state:
    st.session_state.pending_prompt = None


# ============================================================
# CONFIGURAÇÃO DA API
# ============================================================

def get_api_key():

    key = os.getenv("OPENROUTER_API_KEY", "")

    try:
        key = key or st.secrets.get(
            "OPENROUTER_API_KEY", ""
        )
    except Exception:
        pass

    return key or st.session_state.get(
        "api_key_input", ""
    ).strip()


# ============================================================
# CSS
# ============================================================

st.markdown("""
<style>

.stApp {
    background: #0e1117;
}

[data-testid="stSidebar"] {
    background: #151923;
    border-right: 1px solid #293244;
}

.main-title {
    font-size: 34px;
    font-weight: 800;
    color: #f8fafc;
}

.subtitle {
    color: #94a3b8;
    font-size: 14px;
}

.metric-card {
    background: #191f2b;
    border: 1px solid #293244;
    border-radius: 12px;
    padding: 16px;
}

.metric-label {
    color: #94a3b8;
    font-size: 12px;
}

.metric-value {
    color: #f8fafc;
    font-size: 17px;
    font-weight: bold;
}

</style>
""", unsafe_allow_html=True)


# ============================================================
# GERENCIAMENTO DAS CONVERSAS
# ============================================================

conversations = list_conversations()

if not conversations:
    st.session_state.conversation_id = create_conversation()

elif (
    not st.session_state.conversation_id
    or not conversation_exists(
        st.session_state.conversation_id
    )
):
    st.session_state.conversation_id = conversations[0]["id"]


# ============================================================
# BARRA LATERAL
# ============================================================

with st.sidebar:

    st.title("Assistente IA")

    st.caption("Versão 3.0 | Ambiente local")

    st.divider()

    # API

    st.subheader("Conexão")

    api_key = get_api_key()

    if not api_key:

        st.text_input(
            "Chave API OpenRouter",
            type="password",
            key="api_key_input"
        )

        api_key = get_api_key()

    if api_key:
        st.success("Chave API configurada")
    else:
        st.warning("Configure sua chave API")

    # MODELO

    st.divider()

    st.subheader("Inteligência artificial")

    model_label = st.selectbox(
        "Modelo de IA",
        options=list(MODELS.keys()),
        index=0
    )

    selected_model = MODELS[model_label]

    st.caption(selected_model)

    st.link_button(
        "Consultar modelos gratuitos",
        "https://openrouter.ai/collections/free-models",
        use_container_width=True
    )

    temperature = st.slider(
        "Criatividade",
        min_value=0.0,
        max_value=1.5,
        value=0.7,
        step=0.1
    )

    max_tokens = st.slider(
        "Limite de resposta",
        min_value=200,
        max_value=4000,
        value=1500,
        step=100
    )

    history_limit = st.slider(
        "Mensagens de contexto",
        min_value=2,
        max_value=40,
        value=20,
        step=2
    )

    # VOZ

    st.divider()

    st.subheader("Configurações de voz")

    auto_speech = st.toggle(
        "Reproduzir respostas automaticamente",
        value=True
    )

    st.caption(
        "A seleção da voz e os controles de reprodução "
        "ficam disponíveis no painel de áudio da resposta."
    )

    # CONVERSAS

    st.divider()

    st.subheader("Minhas conversas")

    if st.button(
        "Nova conversa",
        use_container_width=True
    ):

        st.session_state.conversation_id = (
            create_conversation()
        )

        st.rerun()

    conversations = list_conversations()

    conversation_ids = [
        item["id"] for item in conversations
    ]

    conversation_titles = {
        item["id"]: item["title"]
        for item in conversations
    }

    if conversation_ids:

        current_index = conversation_ids.index(
            st.session_state.conversation_id
        )

        selected_conversation = st.selectbox(
            "Histórico",
            options=conversation_ids,
            index=current_index,
            format_func=lambda value:
                conversation_titles.get(value, "Conversa"),
            label_visibility="collapsed"
        )

        if selected_conversation != st.session_state.conversation_id:

            st.session_state.conversation_id = (
                selected_conversation
            )

            st.rerun()

    if st.button(
        "Excluir conversa atual",
        use_container_width=True
    ):

        delete_conversation(
            st.session_state.conversation_id
        )

        st.session_state.conversation_id = (
            create_conversation()
        )

        st.rerun()

    st.divider()

    st.caption(
        "Assistente IA 3.0 | Desenvolvido em Python"
    )


# ============================================================
# CABEÇALHO
# ============================================================

st.markdown(
    '<div class="main-title">Assistente Virtual</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Seu ambiente pessoal de inteligência artificial.'
    '</div>',
    unsafe_allow_html=True
)

st.write("")


# ============================================================
# INDICADORES
# ============================================================

current_messages = get_messages(
    st.session_state.conversation_id
)

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("""
    <div class="metric-card">
        <div class="metric-label">Provedor</div>
        <div class="metric-value">OpenRouter</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">Modelo selecionado</div>
        <div class="metric-value">IA gratuita</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">Mensagens na conversa</div>
        <div class="metric-value">{len(current_messages)}</div>
    </div>
    """, unsafe_allow_html=True)


st.divider()


# ============================================================
# EXIBIÇÃO DO HISTÓRICO
# ============================================================

current_messages = get_messages(
    st.session_state.conversation_id
)

if not current_messages:

    st.markdown("### Como posso ajudar?")

    st.write(
        "Faça uma pergunta, converse sobre tecnologia, "
        "solicite ajuda com programação ou explore "
        "qualquer assunto."
    )

    suggestions = [
        "Explique como funciona a inteligência artificial.",
        "Ajude-me a criar um projeto em Python.",
        "Quais são as principais novidades da tecnologia?"
    ]

    cols = st.columns(3)

    for col, suggestion in zip(cols, suggestions):

        with col:

            if st.button(
                suggestion,
                use_container_width=True
            ):

                st.session_state.pending_prompt = suggestion
                st.rerun()

else:

    for message in current_messages:

        role = message["role"]

        avatar = "U" if role == "user" else "AI"

        with st.chat_message(role, avatar=avatar):

            st.markdown(message["content"])


# ============================================================
# ENTRADA POR MICROFONE
# ============================================================

with st.expander(
    "Entrada por voz (opcional)",
    expanded=False
):

    st.caption(
        "Grave uma pergunta e utilize a transcrição "
        "local para transformá-la em texto."
    )

    audio_input = st.audio_input(
        "Gravar pergunta",
        key="voice_recording"
    )

    if audio_input:

        if st.button(
            "Transcrever e enviar",
            type="primary"
        ):

            try:

                from core.transcription import transcribe_audio

                with st.spinner(
                    "Transcrevendo áudio localmente..."
                ):

                    transcription = transcribe_audio(
                        audio_input.getvalue()
                    )

                if transcription:

                    st.session_state.pending_prompt = (
                        transcription
                    )

                    st.rerun()

                else:

                    st.warning(
                        "Não foi possível identificar a fala."
                    )

            except ImportError:

                st.error(
                    "O Faster-Whisper não está instalado. "
                    "Consulte as instruções de instalação."
                )

            except Exception as error:

                st.error(
                    f"Erro na transcrição: {error}"
                )


# ============================================================
# ENTRADA DE TEXTO
# ============================================================

prompt = st.chat_input(
    "Digite sua mensagem..."
)

if st.session_state.pending_prompt:

    prompt = st.session_state.pending_prompt

    st.session_state.pending_prompt = None


# ============================================================
# PROCESSAMENTO DA CONVERSA
# ============================================================

if prompt:

    if not api_key:

        st.error(
            "Configure sua chave API antes de conversar."
        )

        st.stop()

    conversation_id = st.session_state.conversation_id

    previous_messages = get_messages(conversation_id)

    # Salva pergunta

    add_message(
        conversation_id,
        "user",
        prompt
    )

    # Define título automático

    if not previous_messages:

        update_conversation_title(
            conversation_id,
            prompt[:60]
        )

    # Exibe pergunta

    if role == "user":
        avatar = "👤"
    else:
        avatar = "🤖"

    with st.chat_message(role, avatar=avatar):
        st.markdown(prompt)

    # Prepara contexto

    history = get_messages(
        conversation_id,
        limit=history_limit
    )

    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        }
    ]

    for item in history:

        messages.append({
            "role": item["role"],
            "content": item["content"]
        })

    # Solicita resposta

    with st.chat_message("assistant", avatar="AI"):

        try:

            with st.spinner(
                "A inteligência artificial está processando..."
            ):

                response = st.write_stream(
                    stream_response(
                        api_key=api_key,
                        messages=messages,
                        model=selected_model,
                        temperature=temperature,
                        max_tokens=max_tokens
                    )
                )

            if not response or not response.strip():

                raise RuntimeError(
                    "O modelo retornou uma resposta vazia."
                )

            # Persiste resposta

            add_message(
                conversation_id,
                "assistant",
                response
            )

            # Voz automática

            if auto_speech:

                st.markdown("#### Reprodução de áudio")

                render_speech(
                    response,
                    autoplay=True
                )

        except Exception as error:

            st.error(
                "Não foi possível concluir a solicitação."
            )

            with st.expander("Detalhes técnicos"):

                st.code(str(error))


# ============================================================
# RODAPÉ
# ============================================================

st.divider()

st.caption(
    "Assistente IA 3.0 | Python | Streamlit | "
    "OpenRouter | SQLite | Web Speech API"
)
