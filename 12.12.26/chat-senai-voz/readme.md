Assistente IA

Assistente virtual inteligente desenvolvido em Python, com interface web, integração com modelos de linguagem e síntese de voz.

O Assistente IA é uma aplicação desenvolvida com Streamlit e OpenRouter, projetada para proporcionar uma experiência de conversação interativa, personalizável e acessível por meio de uma interface web.

O sistema permite interagir com modelos de inteligência artificial, manter o contexto das conversas, configurar parâmetros de geração de respostas e utilizar síntese de voz para reprodução do conteúdo gerado.

Visão geral

O projeto integra diferentes tecnologias para oferecer uma solução de chatbot modular e extensível.

A comunicação com os modelos de inteligência artificial é realizada por meio da API do OpenRouter, enquanto o Streamlit é responsável pela interface e pelo gerenciamento da interação com o usuário.

Para a funcionalidade de áudio, é utilizada a biblioteca Pyttsx3, que permite converter respostas textuais em fala utilizando as vozes disponíveis no ambiente de execução.

Funcionalidades
Conversação com inteligência artificial
Integração com modelos de linguagem disponibilizados pelo OpenRouter.
Comunicação contextualizada por meio do histórico de mensagens.
Exibição progressiva das respostas utilizando streaming.
Personalização do modelo utilizado na conversação.
Sistema de áudio
Conversão automática de texto em fala.
Seleção entre as vozes instaladas no ambiente de execução.
Controle de velocidade da reprodução.
Ajuste de volume.
Ativação e desativação da reprodução automática.
Gerenciamento de conversas
Armazenamento temporário do histórico durante a sessão.
Controle da quantidade de mensagens utilizadas como contexto.
Inicialização de novas conversas.
Limpeza do histórico existente.
Configurações da inteligência artificial
Personalização da temperatura de geração.
Definição do limite máximo de tokens.
Seleção do modelo de linguagem.
Configuração da memória contextual.
Interface
Interface web desenvolvida com Streamlit.
Organização das funcionalidades em painel lateral.
Exibição estruturada das mensagens.
Indicadores de configuração e estado da aplicação.
Layout adaptável ao navegador.
Tecnologias e ferramentas
Tecnologia	Aplicação
Python	Linguagem principal do projeto
Streamlit	Interface web e gerenciamento da aplicação
OpenAI SDK	Cliente de comunicação com a API
OpenRouter	Integração com modelos de inteligência artificial
Pyttsx3	Conversão de texto em fala
SQLite	Tecnologia prevista para persistência futura
Arquitetura do projeto

A estrutura atual foi organizada para facilitar a configuração, manutenção e evolução da aplicação.

text
assistente_ia/
│
├── app.py
│
├── requirements.txt
│
├── .gitignore
│
├── README.md
│
└── .streamlit/
    └── secrets.toml

Descrição dos arquivos
Arquivo	Responsabilidade
app.py	Implementação da aplicação e interface
requirements.txt	Dependências necessárias
.gitignore	Exclusão de arquivos sensíveis e temporários
secrets.toml	Armazenamento local das credenciais
README.md	Documentação do projeto
Requisitos do sistema

Para executar a aplicação, são necessários:

Python 3.10 ou superior.
Pip para gerenciamento de dependências.
Conexão com a internet.
Conta e chave de API do OpenRouter.
Sistema operacional compatível com as dependências utilizadas.
Mecanismo de síntese de voz compatível com Pyttsx3.
Instalação e configuração
1. Obter o código-fonte

Clone o repositório:

bash
git clone URL_DO_REPOSITORIO


Acesse o diretório:

bash
cd assistente_ia

2. Criar ambiente virtual

Recomenda-se utilizar um ambiente virtual para isolar as dependências do projeto.

Windows:

bash
python -m venv venv
venv\Scripts\activate


Linux ou macOS:

bash
python3 -m venv venv
source venv/bin/activate

3. Instalar dependências

Execute:

bash
pip install -r requirements.txt


O arquivo requirements.txt deve conter:

text
streamlit>=1.40.0
openai>=1.50.0
pyttsx3>=2.98
python-dotenv>=1.0.1

4. Configurar a API

A aplicação utiliza o OpenRouter para acessar os modelos de inteligência artificial.

Para configurar a integração:

Acesse OpenRouter.
Crie uma conta ou autentique-se.
Gere uma chave de API.
Configure a credencial no projeto.

Crie o arquivo:

text
.streamlit/secrets.toml


Adicione a seguinte configuração:

toml
OPENROUTER_API_KEY = "SUA_CHAVE_API"


Substitua o valor pela chave gerada na plataforma.

Segurança: o arquivo secrets.toml não deve ser enviado ao GitHub ou disponibilizado publicamente. Recomenda-se mantê-lo listado no .gitignore.

5. Executar a aplicação

Após concluir as configurações, inicie o Streamlit:

bash
streamlit run app.py


Por padrão, a aplicação poderá ser acessada pelo endereço:

text
http://localhost:8501

Integração com o OpenRouter

A comunicação com os modelos é realizada utilizando o SDK da OpenAI, configurado para utilizar o endereço de API do OpenRouter.

Exemplo de configuração:

python
from openai import OpenAI

client = OpenAI(
    api_key="SUA_CHAVE_API",
    base_url="https://openrouter.ai/api/v1"
)


A seleção do modelo é realizada por meio do identificador disponibilizado pelo OpenRouter.

A relação de modelos disponíveis, preços e características pode ser consultada em:

https://openrouter.ai/models

A disponibilidade, os limites de utilização e os custos dependem do modelo e das condições do provedor.

Sistema de síntese de voz

A funcionalidade de áudio utiliza a biblioteca Pyttsx3 para transformar as respostas textuais em conteúdo falado.

O sistema permite selecionar as vozes disponíveis no ambiente em que a aplicação está sendo executada.

Os principais parâmetros configuráveis são:

Identificador da voz.
Velocidade da fala.
Volume da reprodução.
Ativação da síntese automática.

Observação técnica: o Pyttsx3 utiliza os mecanismos de voz instalados no computador servidor. Em aplicações hospedadas remotamente, as vozes disponíveis serão as do ambiente de hospedagem, não necessariamente as do dispositivo do usuário.

Em ambientes Linux, pode ser necessário instalar o mecanismo de síntese:

bash
sudo apt install espeak-ng

Gerenciamento de contexto

O histórico das mensagens é gerenciado por meio do mecanismo de estado do Streamlit (st.session_state).

As mensagens recentes são enviadas ao modelo juntamente com a nova solicitação, permitindo preservar o contexto da interação.

O limite de mensagens pode ser ajustado na interface.

Na implementação atual, o histórico permanece disponível durante a sessão da aplicação. O encerramento ou a reinicialização da sessão não garante sua preservação.

Segurança e boas práticas

Para manter a aplicação segura e facilitar sua manutenção, recomenda-se:

Armazenar credenciais em arquivos de configuração protegidos.
Nunca disponibilizar chaves de API em repositórios públicos.
Utilizar variáveis de ambiente ou o sistema de secrets do Streamlit.
Manter as dependências atualizadas.
Configurar limites de consumo na plataforma de API.
Evitar registrar informações confidenciais nos logs.
Utilizar mecanismos de autenticação caso a aplicação seja disponibilizada publicamente.
Evolução do projeto

O projeto foi estruturado como uma base para o desenvolvimento de um assistente virtual mais completo.

As seguintes funcionalidades podem ser incorporadas em versões futuras:

Reconhecimento de voz por microfone.
Conversação por áudio em tempo real.
Integração com serviços de síntese de voz neural.
Persistência de conversas utilizando SQLite.
Gerenciamento de múltiplas conversas.
Upload e processamento de documentos PDF.
Recuperação de informações em documentos.
Exportação de conversas.
Download das respostas em áudio.
Interrupção da geração de respostas.
Autenticação e gerenciamento de usuários.
Implantação em ambiente de produção.
Limitações conhecidas
O histórico atual é temporário e vinculado à sessão.
A qualidade e a variedade das vozes dependem do sistema operacional.
A geração de respostas depende da disponibilidade da API e do modelo selecionado.
O processamento de áudio pode aumentar o tempo de resposta.
A aplicação atual não implementa autenticação de usuários nem armazenamento persistente.
Contribuição

Contribuições são bem-vindas.

Para propor melhorias:

Faça um fork do repositório.
Crie uma branch para sua implementação.
Realize as alterações necessárias.
Teste as funcionalidades modificadas.
Envie um Pull Request com a descrição das alterações.
Licença

Este projeto poderá ser distribuído sob a licença MIT, mediante inclusão do respectivo arquivo LICENSE no repositório.

Assistente IA

Desenvolvido em Python, com Streamlit, OpenRouter e Pyttsx3.