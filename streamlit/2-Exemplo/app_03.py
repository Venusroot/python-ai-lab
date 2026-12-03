import streamlit as st
import pandas as pd


# ============================================================
# CONFIGURAÇÃO DA PÁGINA
# ============================================================

def configurar_pagina():
    """Configura o layout, título e informações iniciais."""

    st.set_page_config(
        page_title="App do Instrutor",
        page_icon="🚀",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    st.title("🚀 Demonstração Profissional")
    st.subheader("Mídias, Interatividade e Tabelas")
    st.markdown("---")


# ============================================================
# SEÇÃO DE MÍDIAS
# ============================================================

def secao_midia():
    """Exibe imagens, áudio e vídeos organizados em abas."""

    st.header("📺 Galeria de Mídia")

    tab_img, tab_audio, tab_video = st.tabs(
        [
            "🖼️ Imagens",
            "🎧 Áudio",
            "🎥 Vídeos"
        ]
    )

    # --------------------------------------------------------
    # IMAGENS
    # --------------------------------------------------------

    with tab_img:

        st.subheader("🖼️ Controle de Imagens")

        col1, col2 = st.columns(2)

        with col1:

            st.write("### Largura fixa")

            st.image(
                "01.jpg",
                width=250
            )

        with col2:

            st.write("### Imagem responsiva")

            st.image(
                "01.jpg",
                use_container_width=True
            )

        st.divider()

        st.write("### Imagem centralizada")

        esquerda, centro, direita = st.columns([1, 2, 1])

        with centro:

            st.image(
                "01.jpg",
                use_container_width=True
            )


    # --------------------------------------------------------
    # ÁUDIO
    # --------------------------------------------------------

    with tab_audio:

        st.subheader("🎧 Player de Áudio")

        col1, col2, col3 = st.columns([1, 2, 1])

        with col2:

            st.audio(
                "house_lo.mp3"
            )

        st.info(
            "O áudio está centralizado utilizando colunas."
        )


    # --------------------------------------------------------
    # VÍDEOS
    # --------------------------------------------------------

    with tab_video:

        st.subheader("🎥 Galeria de Vídeos")

        # Vídeo grande
        st.write("### Vídeo grande")

        col1, col2, col3 = st.columns([1, 8, 1])

        with col2:

            st.video(
                "trailer.mp4"
            )

        st.divider()

        # Vídeo pequeno
        st.write("### Vídeo menor")

        col1, col2, col3 = st.columns([2, 4, 2])

        with col2:

            st.video(
                "trailer.mp4"
            )


# ============================================================
# SEÇÃO DE CONTROLES
# ============================================================

def secao_controles():
    """Exibe componentes interativos do Streamlit."""

    st.header("🎮 Controles e Interatividade")

    col_esq, col_dir = st.columns(2)


    # --------------------------------------------------------
    # COLUNA ESQUERDA
    # --------------------------------------------------------

    with col_esq:

        st.subheader("Seleções Simples")

        aceito = st.checkbox(
            "Eu aceito os termos"
        )

        planeta = st.radio(
            "Escolha seu planeta destino:",
            [
                "Marte",
                "Vênus",
                "Terra"
            ]
        )

        if st.button(
            "🚀 Processar",
            use_container_width=True
        ):

            if aceito:

                st.success(
                    f"✅ Processado! "
                    f"Destino escolhido: {planeta}"
                )

            else:

                st.warning(
                    "⚠️ Você precisa aceitar os termos."
                )


    # --------------------------------------------------------
    # COLUNA DIREITA
    # --------------------------------------------------------

    with col_dir:

        st.subheader("Seleções Avançadas")

        observacao = st.selectbox(
            "Selecione para observação:",
            [
                "Júpiter",
                "Netuno",
                "Marte"
            ]
        )

        visita = st.multiselect(
            "Planetas para visitação:",
            [
                "Terra",
                "Saturno",
                "Netuno",
                "Marte"
            ]
        )

        nivel = st.select_slider(
            "Nível de exploração:",
            options=[
                "Iniciante",
                "Intermediário",
                "Avançado"
            ]
        )

        st.info(
            f"""
            🪐 **Observação:** {observacao}

            🚀 **Nível:** {nivel}

            🌎 **Planetas selecionados:** {len(visita)}
            """
        )


# ============================================================
# SEÇÃO DE TABELAS
# ============================================================

def secao_tabelas():
    """Exibe tabelas e dados utilizando Pandas."""

    st.header("📊 Tabelas e Dados")

    dados = {
        "Planeta": [
            "Mercúrio",
            "Vênus",
            "Terra",
            "Marte",
            "Júpiter"
        ],

        "Tipo": [
            "Rochoso",
            "Rochoso",
            "Rochoso",
            "Rochoso",
            "Gasoso"
        ],

        "Explorado": [
            "Sim",
            "Sim",
            "Sim",
            "Sim",
            "Parcialmente"
        ]
    }


    df = pd.DataFrame(dados)


    st.subheader("Tabela de Planetas")

    st.dataframe(
        df,
        use_container_width=True
    )


    st.subheader("Tabela Estática")

    st.table(df)


    st.divider()


    # Métricas

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "Total de Planetas",
            len(df)
        )

    with col2:

        st.metric(
            "Planetas Rochosos",
            4
        )

    with col3:

        st.metric(
            "Planetas Gasosos",
            1
        )


# ============================================================
# PERFIL DO USUÁRIO
# ============================================================

def secao_perfil():
    """Exibe opções de perfil na barra lateral."""

    st.sidebar.header("👤 Perfil do Usuário")

    genero = st.sidebar.radio(
        "Escolha o gênero:",
        [
            "Masculino",
            "Feminino",
            "Outro"
        ]
    )

    st.sidebar.success(
        f"Selecionado: {genero}"
    )


# ============================================================
# MENU LATERAL
# ============================================================

def menu_lateral():
    """Cria o menu principal da aplicação."""

    st.sidebar.divider()

    st.sidebar.header("🧭 Navegação")

    escolha = st.sidebar.radio(
        "Escolha uma seção:",
        [
            "📺 Mídias",
            "🎮 Interatividade",
            "📊 Tabelas"
        ]
    )

    return escolha


# ============================================================
# FUNÇÃO PRINCIPAL
# ============================================================

def main():
    """Coordena todas as seções da aplicação."""

    configurar_pagina()

    secao_perfil()

    escolha = menu_lateral()


    # --------------------------------------------------------
    # NAVEGAÇÃO
    # --------------------------------------------------------

    if escolha == "📺 Mídias":

        secao_midia()

    elif escolha == "🎮 Interatividade":

        secao_controles()

    elif escolha == "📊 Tabelas":

        secao_tabelas()


    # --------------------------------------------------------
    # RODAPÉ
    # --------------------------------------------------------

    st.markdown("---")

    st.caption(
        "Aplicação desenvolvida com Python e Streamlit 🚀"
    )


# ============================================================
# EXECUÇÃO
# ============================================================

if __name__ == "__main__":
    main()