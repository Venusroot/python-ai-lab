# Cadastro de Clientes — Streamlit + SQLite

Aplicação de cadastro com operações CRUD (Create, Read, Update e Delete), usando SQLite para persistência dos dados.

## Funcionalidades

- **Cadastrar:** inclui cliente com nome, endereço, data de nascimento e tipo.
- **Consultar:** pesquisa por nome, ID, tipo de cliente e intervalo de nascimento.
- **Editar:** altera os dados de um cliente já cadastrado.
- **Excluir:** remove um cliente após confirmação.
- **Carga inicial:** cria 50 clientes fictícios automaticamente na primeira inicialização.
- **Importação legada:** importa os registros existentes em `clientes.csv` uma única vez e corrige a coluna vazia que aparecia no início das linhas do arquivo enviado.

## Requisitos

- Python 3.10 ou superior.

## Como executar

No terminal, dentro da pasta do projeto:

```bash
python -m venv .venv
```

No Windows:

```bash
.venv\Scripts\activate
```

Instale as dependências:

```bash
pip install -r requirements.txt
```

Inicie a aplicação:

```bash
streamlit run cadastro01.py
```

## Banco de dados

O arquivo `clientes.db` é o banco SQLite utilizado pela aplicação. Ele é criado automaticamente na pasta do projeto quando ainda não existe.

A carga de 50 registros fictícios e a importação do CSV são controladas por metadados internos. Portanto, a aplicação não insere novamente a amostra a cada atualização da página.

**Importante:** preserve e faça backup do arquivo `clientes.db`, pois ele contém os cadastros e as alterações realizadas.
