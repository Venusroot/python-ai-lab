from __future__ import annotations

import csv
import random
import sqlite3
from contextlib import contextmanager
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any, Iterator

import pandas as pd
import streamlit as st


# -----------------------------------------------------------------------------
# Configurações gerais
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="Cadastro de Clientes",
    page_icon="👥",
    layout="wide",
)

PASTA_PROJETO = Path(__file__).resolve().parent
CAMINHO_BANCO = PASTA_PROJETO / "clientes.db"
CAMINHO_CSV_LEGADO = PASTA_PROJETO / "clientes.csv"
TIPOS_CLIENTE = ["Pessoa Física", "Pessoa Jurídica"]
DATA_MINIMA = date(1900, 1, 1)
DATA_MAXIMA = date.today()


# -----------------------------------------------------------------------------
# Banco de dados e inicialização
# -----------------------------------------------------------------------------
@contextmanager
def conectar_banco() -> Iterator[sqlite3.Connection]:
    """Abre e fecha uma conexão SQLite, com transação e linhas por nome."""
    conexao = sqlite3.connect(CAMINHO_BANCO, timeout=30)
    conexao.row_factory = sqlite3.Row
    conexao.execute("PRAGMA foreign_keys = ON")
    try:
        with conexao:
            yield conexao
    finally:
        conexao.close()


def obter_metadado(conexao: sqlite3.Connection, chave: str) -> str | None:
    linha = conexao.execute(
        "SELECT valor FROM configuracoes WHERE chave = ?", (chave,)
    ).fetchone()
    return linha["valor"] if linha else None


def salvar_metadado(conexao: sqlite3.Connection, chave: str, valor: str) -> None:
    conexao.execute(
        """
        INSERT INTO configuracoes (chave, valor)
        VALUES (?, ?)
        ON CONFLICT(chave) DO UPDATE SET valor = excluded.valor
        """,
        (chave, valor),
    )


def normalizar_tipo_cliente(valor: str) -> str:
    texto = (valor or "").strip().casefold()
    if "jur" in texto:
        return "Pessoa Jurídica"
    return "Pessoa Física"


def normalizar_data(valor: str) -> str | None:
    """Converte datas comuns do CSV para o padrão ISO (AAAA-MM-DD)."""
    texto = (valor or "").strip()
    if not texto:
        return None

    formatos = ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y")
    for formato in formatos:
        try:
            return datetime.strptime(texto, formato).date().isoformat()
        except ValueError:
            continue
    return None


def importar_csv_antigo(conexao: sqlite3.Connection) -> int:
    """Importa o clientes.csv uma única vez, corrigindo linhas com coluna vazia inicial."""
    if not CAMINHO_CSV_LEGADO.exists():
        return 0
    if obter_metadado(conexao, "csv_legado_importado") == "sim":
        return 0

    importados = 0
    try:
        with CAMINHO_CSV_LEGADO.open(
            "r", encoding="utf-8-sig", newline=""
        ) as arquivo:
            leitor = csv.reader(arquivo)
            cabecalho = next(leitor, None)
            if not cabecalho:
                salvar_metadado(conexao, "csv_legado_importado", "sim")
                return 0

            for linha in leitor:
                # O arquivo original tinha uma vírgula extra no início das linhas.
                if len(linha) >= 5 and not linha[0].strip():
                    linha = linha[1:]
                if len(linha) < 4:
                    continue

                nome, endereco, nascimento, tipo = [campo.strip() for campo in linha[:4]]
                data_iso = normalizar_data(nascimento)
                if not nome or not endereco or not data_iso:
                    continue

                conexao.execute(
                    """
                    INSERT INTO clientes
                        (nome, endereco, data_nascimento, tipo_cliente, origem)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        nome,
                        endereco,
                        data_iso,
                        normalizar_tipo_cliente(tipo),
                        "Importado do CSV",
                    ),
                )
                importados += 1

        salvar_metadado(conexao, "csv_legado_importado", "sim")
    except (OSError, csv.Error, UnicodeError) as erro:
        # O restante da aplicação continua disponível mesmo se o CSV estiver inválido.
        st.warning(f"Não foi possível importar o CSV antigo: {erro}")

    return importados


def gerar_dados_aleatorios(quantidade: int = 50) -> list[tuple[str, str, str, str, str]]:
    """Cria registros fictícios sem depender de bibliotecas externas."""
    gerador = random.Random(20261128)

    nomes = [
        "Ana", "Bruno", "Carla", "Daniel", "Eduarda", "Felipe", "Gabriela",
        "Henrique", "Isabela", "João", "Karen", "Lucas", "Mariana", "Nicolas",
        "Olivia", "Pedro", "Rafaela", "Samuel", "Tatiane", "Vinícius", "Aline",
        "Caio", "Débora", "Eduardo", "Fernanda", "Gustavo", "Helena", "Igor",
        "Juliana", "Leandro", "Patrícia", "Renato", "Sofia", "Thiago",
    ]
    sobrenomes = [
        "Almeida", "Barbosa", "Carvalho", "Dias", "Ferreira", "Gomes", "Lima",
        "Martins", "Melo", "Moreira", "Nascimento", "Oliveira", "Pereira",
        "Ribeiro", "Rocha", "Santos", "Silva", "Souza", "Teixeira", "Costa",
        "Araujo", "Cardoso", "Correia", "Freitas", "Monteiro", "Nunes", "Rezende",
    ]
    logradouros = [
        "Rua das Flores", "Avenida Central", "Rua São João", "Alameda dos Ipês",
        "Rua das Palmeiras", "Avenida Brasil", "Rua Sete de Setembro",
        "Rua do Comércio", "Avenida Independência", "Rua das Acácias",
        "Travessa Primavera", "Rua XV de Novembro", "Avenida Paulista",
    ]
    bairros = [
        "Centro", "Jardim América", "Vila Nova", "Parque das Nações", "Jardim Europa",
        "Vila Industrial", "Jardim Primavera", "Santa Maria", "Boa Vista", "Planalto",
    ]
    cidades = ["São Paulo", "Mauá", "Santo André", "São Bernardo do Campo", "Ribeirão Pires"]

    registros = []
    for _ in range(quantidade):
        nome = f"{gerador.choice(nomes)} {gerador.choice(sobrenomes)} {gerador.choice(sobrenomes)}"
        endereco = (
            f"{gerador.choice(logradouros)}, {gerador.randint(10, 1800)} - "
            f"{gerador.choice(bairros)}, {gerador.choice(cidades)}"
        )
        inicio = date(1950, 1, 1)
        fim = date(2005, 12, 31)
        dias = (fim - inicio).days
        nascimento = (inicio + timedelta(days=gerador.randint(0, dias))).isoformat()
        tipo = gerador.choices(TIPOS_CLIENTE, weights=(80, 20), k=1)[0]
        registros.append((nome, endereco, nascimento, tipo, "Registro de demonstração"))

    return registros


def inicializar_banco() -> None:
    with conectar_banco() as conexao:
        conexao.execute(
            """
            CREATE TABLE IF NOT EXISTS clientes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                endereco TEXT NOT NULL,
                data_nascimento TEXT NOT NULL,
                tipo_cliente TEXT NOT NULL
                    CHECK (tipo_cliente IN ('Pessoa Física', 'Pessoa Jurídica')),
                origem TEXT NOT NULL DEFAULT 'Cadastro manual',
                criado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                atualizado_em TEXT
            )
            """
        )
        conexao.execute(
            """
            CREATE TABLE IF NOT EXISTS configuracoes (
                chave TEXT PRIMARY KEY,
                valor TEXT NOT NULL
            )
            """
        )
        conexao.execute(
            "CREATE INDEX IF NOT EXISTS idx_clientes_nome ON clientes(nome)"
        )
        conexao.execute(
            "CREATE INDEX IF NOT EXISTS idx_clientes_tipo ON clientes(tipo_cliente)"
        )

        importar_csv_antigo(conexao)

        if obter_metadado(conexao, "amostra_50_gerada") != "sim":
            dados = gerar_dados_aleatorios(50)
            conexao.executemany(
                """
                INSERT INTO clientes
                    (nome, endereco, data_nascimento, tipo_cliente, origem)
                VALUES (?, ?, ?, ?, ?)
                """,
                dados,
            )
            salvar_metadado(conexao, "amostra_50_gerada", "sim")


# -----------------------------------------------------------------------------
# Operações CRUD
# -----------------------------------------------------------------------------
def cadastrar_cliente(
    nome: str, endereco: str, nascimento: date, tipo: str
) -> None:
    with conectar_banco() as conexao:
        conexao.execute(
            """
            INSERT INTO clientes (nome, endereco, data_nascimento, tipo_cliente)
            VALUES (?, ?, ?, ?)
            """,
            (nome.strip(), endereco.strip(), nascimento.isoformat(), tipo),
        )


def consultar_clientes(
    nome: str = "",
    tipo: str = "Todos",
    id_cliente: int | None = None,
    nascimento_de: date | None = None,
    nascimento_ate: date | None = None,
) -> list[sqlite3.Row]:
    sql = """
        SELECT id, nome, endereco, data_nascimento, tipo_cliente, origem
        FROM clientes
        WHERE 1 = 1
    """
    parametros: list[Any] = []

    if nome.strip():
        sql += " AND nome LIKE ? COLLATE NOCASE"
        parametros.append(f"%{nome.strip()}%")
    if tipo != "Todos":
        sql += " AND tipo_cliente = ?"
        parametros.append(tipo)
    if id_cliente is not None:
        sql += " AND id = ?"
        parametros.append(id_cliente)
    if nascimento_de:
        sql += " AND data_nascimento >= ?"
        parametros.append(nascimento_de.isoformat())
    if nascimento_ate:
        sql += " AND data_nascimento <= ?"
        parametros.append(nascimento_ate.isoformat())

    sql += " ORDER BY nome COLLATE NOCASE, id"
    with conectar_banco() as conexao:
        return conexao.execute(sql, parametros).fetchall()


def buscar_cliente_por_id(id_cliente: int) -> sqlite3.Row | None:
    with conectar_banco() as conexao:
        return conexao.execute(
            "SELECT * FROM clientes WHERE id = ?", (id_cliente,)
        ).fetchone()


def atualizar_cliente(
    id_cliente: int, nome: str, endereco: str, nascimento: date, tipo: str
) -> None:
    with conectar_banco() as conexao:
        conexao.execute(
            """
            UPDATE clientes
            SET nome = ?, endereco = ?, data_nascimento = ?, tipo_cliente = ?,
                atualizado_em = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (nome.strip(), endereco.strip(), nascimento.isoformat(), tipo, id_cliente),
        )


def excluir_cliente(id_cliente: int) -> int:
    with conectar_banco() as conexao:
        cursor = conexao.execute("DELETE FROM clientes WHERE id = ?", (id_cliente,))
        return cursor.rowcount


def quantidade_clientes() -> int:
    with conectar_banco() as conexao:
        return int(conexao.execute("SELECT COUNT(*) FROM clientes").fetchone()[0])


def formatar_tabela(registros: list[sqlite3.Row]) -> pd.DataFrame:
    colunas = {
        "id": "ID",
        "nome": "Nome",
        "endereco": "Endereço",
        "data_nascimento": "Data de nascimento",
        "tipo_cliente": "Tipo de cliente",
        "origem": "Origem",
    }
    if not registros:
        return pd.DataFrame(columns=list(colunas.values()))
    tabela = pd.DataFrame([dict(registro) for registro in registros])
    return tabela[list(colunas)].rename(columns=colunas)


def validar_campos(nome: str, endereco: str, nascimento: date) -> str | None:
    if not nome.strip():
        return "Informe o nome do cliente."
    if not endereco.strip():
        return "Informe o endereço do cliente."
    if nascimento > date.today():
        return "A data de nascimento não pode estar no futuro."
    return None


# Inicializa o banco antes de montar as telas.
inicializar_banco()


# -----------------------------------------------------------------------------
# Interface Streamlit
# -----------------------------------------------------------------------------
st.title("Cadastro de Clientes")
st.caption("Sistema de cadastro com operações CRUD e banco de dados SQLite.")

quantidade = quantidade_clientes()
st.info(
    f"Banco de dados: `{CAMINHO_BANCO.name}` · "
    f"{quantidade} cliente(s) cadastrado(s). A base inicial inclui 50 registros fictícios."
)

tab_cadastro, tab_consulta, tab_edicao, tab_exclusao = st.tabs(
    ["Cadastrar", "Consultar", "Editar", "Excluir"]
)


# CREATE ----------------------------------------------------------------------
with tab_cadastro:
    st.subheader("Cadastrar novo cliente")
    with st.form("form_cadastro", clear_on_submit=True):
        nome_novo = st.text_input("Nome do cliente", max_chars=120)
        endereco_novo = st.text_input("Endereço", max_chars=200)
        nascimento_novo = st.date_input(
            "Data de nascimento",
            value=date(1990, 1, 1),
            min_value=DATA_MINIMA,
            max_value=DATA_MAXIMA,
            format="DD/MM/YYYY",
        )
        tipo_novo = st.selectbox("Tipo de cliente", TIPOS_CLIENTE)
        enviar_cadastro = st.form_submit_button(
            "Cadastrar cliente", type="primary", use_container_width=True
        )

    if enviar_cadastro:
        erro = validar_campos(nome_novo, endereco_novo, nascimento_novo)
        if erro:
            st.error(erro)
        else:
            try:
                cadastrar_cliente(nome_novo, endereco_novo, nascimento_novo, tipo_novo)
                st.success("Cliente cadastrado com sucesso!")
                st.rerun()
            except sqlite3.Error as erro_db:
                st.error(f"Não foi possível cadastrar o cliente: {erro_db}")


# READ ------------------------------------------------------------------------
with tab_consulta:
    st.subheader("Consultar clientes")
    st.write("Pesquise por nome, ID, tipo de cliente ou período de nascimento.")

    with st.form("form_consulta"):
        col_nome, col_id, col_tipo = st.columns([2, 1, 1])
        with col_nome:
            filtro_nome = st.text_input("Nome contém")
        with col_id:
            filtro_id_texto = st.text_input("ID exato", placeholder="Opcional")
        with col_tipo:
            filtro_tipo = st.selectbox("Tipo", ["Todos", *TIPOS_CLIENTE])

        col_data1, col_data2 = st.columns(2)
        with col_data1:
            filtro_data_de = st.date_input(
                "Nascimento a partir de",
                value=None,
                min_value=DATA_MINIMA,
                max_value=DATA_MAXIMA,
                format="DD/MM/YYYY",
                key="consulta_data_de",
            )
        with col_data2:
            filtro_data_ate = st.date_input(
                "Nascimento até",
                value=None,
                min_value=DATA_MINIMA,
                max_value=DATA_MAXIMA,
                format="DD/MM/YYYY",
                key="consulta_data_ate",
            )
        pesquisar = st.form_submit_button("Pesquisar", type="primary")

    if pesquisar:
        id_filtro: int | None = None
        if filtro_id_texto.strip():
            if not filtro_id_texto.strip().isdigit():
                st.error("O ID deve ser um número inteiro.")
            else:
                id_filtro = int(filtro_id_texto.strip())

        if not filtro_id_texto.strip() or id_filtro is not None:
            if filtro_data_de and filtro_data_ate and filtro_data_de > filtro_data_ate:
                st.error("A data inicial não pode ser posterior à data final.")
            else:
                resultados = consultar_clientes(
                    nome=filtro_nome,
                    tipo=filtro_tipo,
                    id_cliente=id_filtro,
                    nascimento_de=filtro_data_de,
                    nascimento_ate=filtro_data_ate,
                )
                st.session_state["resultado_consulta"] = resultados

    if "resultado_consulta" in st.session_state:
        resultados = st.session_state["resultado_consulta"]
        st.caption(f"Resultado: {len(resultados)} registro(s).")
        if resultados:
            st.dataframe(
                formatar_tabela(resultados),
                use_container_width=True,
                hide_index=True,
            )
        else:
            st.warning("Nenhum cliente encontrado com os filtros informados.")

    if st.button("Listar todos os clientes", key="listar_todos"):
        resultados = consultar_clientes()
        st.session_state["resultado_consulta"] = resultados
        st.rerun()


# UPDATE ----------------------------------------------------------------------
with tab_edicao:
    st.subheader("Editar cliente")
    clientes_para_editar = consultar_clientes()

    if not clientes_para_editar:
        st.info("Não há clientes cadastrados para editar.")
    else:
        mapa_edicao = {
            registro["id"]: f'#{registro["id"]} — {registro["nome"]}'
            for registro in clientes_para_editar
        }
        id_edicao = st.selectbox(
            "Selecione o cliente",
            options=list(mapa_edicao),
            format_func=lambda valor: mapa_edicao[valor],
            key="cliente_para_editar",
        )
        cliente_edicao = buscar_cliente_por_id(id_edicao)

        if cliente_edicao:
            try:
                data_atual = date.fromisoformat(cliente_edicao["data_nascimento"])
            except ValueError:
                data_atual = date(1990, 1, 1)

            with st.form("form_edicao"):
                nome_edicao = st.text_input(
                    "Nome do cliente",
                    value=cliente_edicao["nome"],
                    max_chars=120,
                    key=f"editar_nome_{id_edicao}",
                )
                endereco_edicao = st.text_input(
                    "Endereço",
                    value=cliente_edicao["endereco"],
                    max_chars=200,
                    key=f"editar_endereco_{id_edicao}",
                )
                nascimento_edicao = st.date_input(
                    "Data de nascimento",
                    value=data_atual,
                    min_value=DATA_MINIMA,
                    max_value=DATA_MAXIMA,
                    format="DD/MM/YYYY",
                    key=f"editar_nascimento_{id_edicao}",
                )
                tipo_edicao = st.selectbox(
                    "Tipo de cliente",
                    TIPOS_CLIENTE,
                    index=TIPOS_CLIENTE.index(cliente_edicao["tipo_cliente"]),
                    key=f"editar_tipo_{id_edicao}",
                )
                salvar_edicao = st.form_submit_button(
                    "Salvar alterações", type="primary", use_container_width=True
                )

            if salvar_edicao:
                erro = validar_campos(nome_edicao, endereco_edicao, nascimento_edicao)
                if erro:
                    st.error(erro)
                else:
                    try:
                        atualizar_cliente(
                            id_edicao,
                            nome_edicao,
                            endereco_edicao,
                            nascimento_edicao,
                            tipo_edicao,
                        )
                        st.success(f"Cadastro #{id_edicao} atualizado com sucesso!")
                        st.rerun()
                    except sqlite3.Error as erro_db:
                        st.error(f"Não foi possível atualizar o cliente: {erro_db}")


# DELETE ----------------------------------------------------------------------
with tab_exclusao:
    st.subheader("Excluir cliente")
    clientes_para_excluir = consultar_clientes()

    if not clientes_para_excluir:
        st.info("Não há clientes cadastrados para excluir.")
    else:
        mapa_exclusao = {
            registro["id"]: f'#{registro["id"]} — {registro["nome"]}'
            for registro in clientes_para_excluir
        }
        id_exclusao = st.selectbox(
            "Selecione o cliente que deseja excluir",
            options=list(mapa_exclusao),
            format_func=lambda valor: mapa_exclusao[valor],
            key="cliente_para_excluir",
        )
        cliente_exclusao = buscar_cliente_por_id(id_exclusao)

        if cliente_exclusao:
            st.warning(
                f"Você está prestes a excluir **{cliente_exclusao['nome']}** "
                f"(ID {cliente_exclusao['id']}). Esta ação não poderá ser desfeita."
            )
            confirmar_exclusao = st.checkbox(
                "Confirmo que desejo excluir este cliente.",
                key=f"confirmar_exclusao_{id_exclusao}",
            )
            if st.button(
                "Excluir cliente",
                type="primary",
                disabled=not confirmar_exclusao,
                key="botao_excluir",
            ):
                try:
                    removidos = excluir_cliente(id_exclusao)
                    if removidos:
                        st.success("Cliente excluído com sucesso!")
                        st.rerun()
                    else:
                        st.warning("O cliente selecionado não foi encontrado.")
                except sqlite3.Error as erro_db:
                    st.error(f"Não foi possível excluir o cliente: {erro_db}")


st.divider()
st.caption(
    "Os dados são armazenados localmente em clientes.db. Faça cópias de segurança "
    "desse arquivo para preservar os cadastros."
)
