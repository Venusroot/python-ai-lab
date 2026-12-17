# pip install pyttsx3
# pip install openai

from openai import OpenAI
import pyttsx3

# ==========================================
# CONFIGURAÇÃO DA API (OPENROUTER)
# ==========================================
OPENROUTER_API_KEY = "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"

client = OpenAI(
    api_key=OPENROUTER_API_KEY,
    base_url="https://openrouter.ai/api/v1"
)

def falar(texto):
    """
    Cria uma nova instância do pyttsx3 a cada fala.
    Isso evita o problema de a voz funcionar apenas
    na primeira resposta.
    """
    try:
        engine = pyttsx3.init()

        # Velocidade da fala
        engine.setProperty("rate", 180)

        # Procura uma voz em português
        voices = engine.getProperty("voices")
        for voice in voices:
            if (
                "brazil" in voice.name.lower()
                or "portuguese" in voice.name.lower()
            ):
                engine.setProperty("voice", voice.id)
                break

        engine.say(texto)
        engine.runAndWait()
        engine.stop()

    except Exception as erro_audio:
        print(f"Erro de áudio: {erro_audio}")
        
# ==========================================
# MEMÓRIA DO CHATBOT
# ==========================================
historico = [
    {
        "role": "system",
        "content": (
            "Você é um chatbot útil e educado. "
            "Responda sempre em português de forma clara, natural e objetiva. "
            "Suas respostas serão lidas por voz, portanto evite excesso de símbolos "
            "ou formatações desnecessárias."
        )
    }
]

# Quantidade máxima de mensagens mantidas na memória
LIMITE_HISTORICO = 5

print("=" * 50)
print("Chatbot com memória e áudio iniciado!")
print("Digite 'sair' para encerrar.")
print("=" * 50)

# ==========================================
# LOOP PRINCIPAL DA CONVERSA
# ==========================================
while True:

    # Recebe a mensagem do usuário
    mensagem = input("\nVocê: ")

    # Comando para encerrar o programa
    if mensagem.lower() == "sair":
        print("Chatbot: Até mais!")
        falar("Até mais!")
        break

    # Adiciona a mensagem do usuário ao histórico
    historico.append({
        "role": "user",
        "content": mensagem
    })

    # Mantém apenas o prompt do sistema + últimas mensagens
    mensagens_enviadas = [historico[0]] + historico[-LIMITE_HISTORICO:]

    try:

        # ==========================================
        # CHAMADA DA API
        # ==========================================
        resposta = client.chat.completions.create(
            model="openai/gpt-4.1-mini",
            messages=mensagens_enviadas,
            max_tokens=500
        )

        # Extrai o texto retornado pelo modelo
        texto_resposta = resposta.choices[0].message.content

        # Exibe no terminal
        print(f"\nChatbot: {texto_resposta}")

        # Reproduz o áudio da resposta
        falar(texto_resposta)

        # Salva a resposta da IA no histórico
        historico.append({
            "role": "assistant",
            "content": texto_resposta
        })

        # Limita o tamanho do histórico
        historico = [historico[0]] + historico[-LIMITE_HISTORICO:]

    except Exception as e:

        # Tratamento de erros
        print(f"\nErro: {e}")

        try:
            falar("Ocorreu um erro ao processar sua solicitação.")
        except:
            pass

























