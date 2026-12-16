from openai import OpenAI

# configurar o cliente para usar a OpenRouter
client =  OpenAI(
    api_key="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",
    base_url="https://openrouter.ai/api/v1"
)
# -----------------------------------------------
# loop principal do chatbot
while True:
    
    # Recebe a mensagem do usuario
    pergunta = input("Você: ")
    
    # Encerra o programa caso o usuario digite 'sair'
    if pergunta.lower() == "sair":
        print ('Encerrando ...')
        break
    try:
        # envia a pergunta para o modelo
        response = client.chat.completions.create(
            model ="openai/gpt-4.1-mini",
            messages=[
                {
                    "role": "user",
                    "content": pergunta
                }
            ],
            max_tokens=500 # limite maximo de tokens na resposta
        )
        # exibe a resposta gerada
        print("🤖 GPT:", response.choices[0].message.content)
    except Exception as erro:
        print(f"Erro: {erro}")













"""
    Nesta atividade, você deverá desenvolver um chatbot simples em Python utilizando a API da OpenRouter e a biblioteca OpenAI. 
    O programa deve permitir que o usuário envie perguntas pelo terminal e receba respostas geradas por um modelo de Inteligência Artificial. 
    Além disso, o chatbot deve permanecer em execução até que o usuário digite a palavra "sair", encerrando o programa. Durante o desenvolvimento, 
    identifique e compreenda a função de cada parte do código, incluindo a configuração da conexão com a API, o envio das mensagens, 
    o recebimento das respostas e o tratamento de possíveis erros.
"""

# salvar as conversas feitas (armazenar as conversar)