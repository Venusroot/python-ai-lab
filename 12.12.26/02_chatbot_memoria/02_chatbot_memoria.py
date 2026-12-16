#python
# ============================================================
# CHATBOT PYTHON COM MEMÓRIA PERSISTENTE
# API: Google
# MODELO: gemma-4-31b-it
# ============================================================

from openai import OpenAI
from datetime import datetime
from pathlib import Path
import json
import os

# ============================================================
# 1. CONFIGURAÇÃO DA API KEY
# ============================================================

# COLOQUE SUA API KEY DO OPENROUTER ENTRE AS ASPAS ABAIXO.
# Exemplo: API_KEY = "SUA_CHAVE_REAL"

API_KEY = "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"

# Endereço da API
BASE_URL = "https://openrouter.ai/api/v1"

# Modelo utilizado
MODELO = "google/gemma-4-31b-it"

# ============================================================
# 2. ARQUIVOS DE MEMÓRIA
# ============================================================

ARQUIVO_HISTORICO = Path("historico.json")
ARQUIVO_LOG = Path("conversa.txt")

# ============================================================
# 3. PERSONALIDADE DO ASSISTENTE
# ============================================================

INSTRUCAO_SISTEMA = {
    "role": "system",
    "content": (
        "Você é um assistente útil, educado e bem-humorado, "
        "especialista em programação Python. "
        "Responda sempre em português do Brasil. "
        "Considere as mensagens anteriores para manter o contexto "
        "e recordar informações compartilhadas pelo usuário."
    )
}

# ============================================================
# 4. CONFIGURAR CLIENTE OPENROUTER
# ============================================================

def configurar_cliente():

    if not API_KEY or API_KEY == "COLE_SUA_API_KEY_AQUI":
        raise ValueError(
            "Você precisa inserir sua API KEY na seção 1 do código."
        )

    return OpenAI(
        api_key=API_KEY,
        base_url=BASE_URL
    )

# ============================================================
# 5. SALVAR HISTÓRICO EM JSON
# ============================================================

def salvar_historico(historico):

    arquivo_temporario = ARQUIVO_HISTORICO.with_suffix(".tmp")

    with open(arquivo_temporario, "w", encoding="utf-8") as arquivo:
        json.dump(
            historico,
            arquivo,
            ensure_ascii=False,
            indent=4
        )

    os.replace(arquivo_temporario, ARQUIVO_HISTORICO)

# ============================================================
# 6. CARREGAR MEMÓRIA ANTERIOR
# ============================================================

def carregar_historico():

    mensagens = []

    if ARQUIVO_HISTORICO.exists():

        try:
            with open(ARQUIVO_HISTORICO, "r", encoding="utf-8") as arquivo:
                dados = json.load(arquivo)

            if not isinstance(dados, list):
                raise ValueError("O formato do histórico é inválido.")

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

            print("Memória anterior carregada com sucesso!")

        except (OSError, json.JSONDecodeError, ValueError) as erro:
            print(f"Erro ao carregar histórico: {erro}")
            print("Uma nova memória será iniciada.")
            mensagens = []

    else:
        print("Nenhum histórico encontrado. Nova memória criada.")

    return [INSTRUCAO_SISTEMA.copy()] + mensagens

# ============================================================
# 7. REGISTRAR CONVERSA EM TXT
# ============================================================

def registrar_conversa(pergunta, resposta):

    horario = datetime.now().strftime("%d/%m/%Y %H:%M:%S")

    with open(ARQUIVO_LOG, "a", encoding="utf-8") as arquivo:

        arquivo.write(f"\n[{horario}]\n")
        arquivo.write(f"Você: {pergunta}\n\n")
        arquivo.write(f"Assistente: {resposta}\n")
        arquivo.write("-" * 60 + "\n")

# ============================================================
# 8. LIMPAR MEMÓRIA
# ============================================================

def limpar_memoria():

    confirmacao = input(
        "\nDeseja apagar a memória ativa? (s/n): "
    ).strip().lower()

    if confirmacao == "s":

        nova_memoria = [INSTRUCAO_SISTEMA.copy()]

        try:
            salvar_historico(nova_memoria)
            print("Memória apagada com sucesso!")
            return nova_memoria

        except OSError as erro:
            print(f"Erro ao limpar a memória: {erro}")

    print("Memória preservada.")
    return None

# ============================================================
# 9. PROGRAMA PRINCIPAL
# ============================================================

def main():

    try:
        client = configurar_cliente()

    except ValueError as erro:
        print(f"\nERRO: {erro}")
        return

    historico = carregar_historico()

    print("\n" + "=" * 55)
    print(" CHATBOT PYTHON COM MEMÓRIA PERSISTENTE")
    print("=" * 55)
    print("Digite sua pergunta normalmente.")
    print("Digite 'sair' para encerrar.")
    print("Digite 'limpar' para reiniciar a memória.")
    print("=" * 55)

    while True:

        try:
            pergunta = input("\nVocê: ").strip()

        except (KeyboardInterrupt, EOFError):
            print("\nEncerrando o chatbot...")
            break

        if not pergunta:
            print("Digite uma pergunta válida.")
            continue

        comando = pergunta.lower()

        if comando == "sair":
            print("Até a próxima!")
            break

        if comando == "limpar":

            nova_memoria = limpar_memoria()

            if nova_memoria is not None:
                historico = nova_memoria

            continue

        # Adiciona a pergunta ao histórico
        historico.append({
            "role": "user",
            "content": pergunta
        })

        try:

            print("\nAssistente está pensando...")

            resposta_api = client.chat.completions.create(
                model=MODELO,
                messages=historico,
                max_tokens=1000
            )

            resposta = resposta_api.choices[0].message.content

            if not resposta:
                raise ValueError("A API retornou uma resposta vazia.")

            print(f"\nAssistente: {resposta}")

            # Guarda a resposta na memória
            historico.append({
                "role": "assistant",
                "content": resposta
            })

            # Salva a memória e o registro
            salvar_historico(historico)
            registrar_conversa(pergunta, resposta)

            print("Memória salva com sucesso!")

        except Exception as erro:

            # Remove a pergunta se não houver resposta válida
            if (
                historico
                and historico[-1]["role"] == "user"
                and historico[-1]["content"] == pergunta
            ):
                historico.pop()

            print(f"\nErro ao consultar a API: {erro}")
            print("Verifique a API KEY, a conexão e o modelo.")

    print("\nChatbot encerrado.")

# ============================================================
# 10. INICIAR A APLICAÇÃO
# ============================================================

if __name__ == "__main__":
    main()
