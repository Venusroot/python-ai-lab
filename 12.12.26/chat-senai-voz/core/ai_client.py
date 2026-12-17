
from openai import OpenAI


OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"

MODELS = {
    "Muse Ember 1.1 (gratuito)": "meta/muse-ember-1.1:free",
    "Roteador automático gratuito": "openrouter/free",
}

SYSTEM_PROMPT = """
Você é um assistente virtual inteligente, educado e prestativo.

Regras de comportamento:

1. Responda sempre em português brasileiro.
2. Utilize linguagem natural e profissional.
3. Seja claro, objetivo e didático.
4. Explique assuntos complexos com exemplos.
5. Ajude com programação, tecnologia, estudos e conhecimentos gerais.
6. Não invente informações.
7. Evite excesso de emojis e símbolos.
8. Organize respostas extensas em seções.
9. Considere o histórico da conversa.
10. Não repita informações desnecessariamente.

Suas respostas também serão utilizadas para síntese de voz.
Portanto, escreva de maneira natural e adequada para leitura.
"""


def create_client(api_key):

    if not api_key:
        raise ValueError("Chave API não configurada.")

    return OpenAI(
        api_key=api_key,
        base_url=OPENROUTER_BASE_URL,
        timeout=120,
        max_retries=2,
        default_headers={
            "X-Title": "Assistente IA 3.0"
        }
    )


def stream_response(
    api_key,
    messages,
    model,
    temperature=0.7,
    max_tokens=1500
):

    client = create_client(api_key)

    stream = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=temperature,
        max_tokens=max_tokens,
        stream=True
    )

    for chunk in stream:

        if not chunk.choices:
            continue

        content = chunk.choices[0].delta.content

        if isinstance(content, str) and content:
            yield content
