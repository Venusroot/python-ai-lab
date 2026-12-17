
import json
import streamlit.components.v1 as components


def render_speech(text, autoplay=True):

    safe_text = json.dumps(
        text,
        ensure_ascii=False
    ).replace("<", "\\u003c")

    auto_play = "true" if autoplay else "false"

    html = """
    <!DOCTYPE html>
    <html lang="pt-BR">

    <head>
        <meta charset="UTF-8">

        <style>
            body {
                font-family: Arial, sans-serif;
                background: transparent;
                color: #e5e7eb;
                margin: 0;
                padding: 8px;
            }

            .panel {
                background: #191f2b;
                border: 1px solid #30394a;
                border-radius: 12px;
                padding: 14px;
            }

            select, input {
                width: 100%;
                margin: 7px 0 12px;
            }

            select {
                padding: 9px;
                background: #252d3b;
                color: white;
                border: 1px solid #414b5d;
                border-radius: 7px;
            }

            .buttons {
                display: flex;
                gap: 8px;
            }

            button {
                padding: 10px;
                border: 0;
                border-radius: 7px;
                cursor: pointer;
                flex: 1;
                font-weight: bold;
            }

            .play {
                background: #2563eb;
                color: white;
            }

            .stop {
                background: #374151;
                color: white;
            }

            .status {
                color: #9ca3af;
                font-size: 12px;
                margin-top: 9px;
            }

            label {
                font-size: 13px;
                color: #cbd5e1;
            }
        </style>
    </head>

    <body>

        <div class="panel">

            <label for="voice">Voz do assistente</label>
            <select id="voice"></select>

            <label for="rate">Velocidade</label>
            <input
                id="rate"
                type="range"
                min="0.7"
                max="1.5"
                step="0.1"
                value="1"
            >

            <label for="volume">Volume</label>
            <input
                id="volume"
                type="range"
                min="0"
                max="1"
                step="0.1"
                value="1"
            >

            <div class="buttons">
                <button class="play" onclick="speak()">
                    Reproduzir
                </button>

                <button class="stop" onclick="stopSpeech()">
                    Interromper
                </button>
            </div>

            <div class="status" id="status">
                Carregando vozes disponíveis...
            </div>

        </div>

        <script>

            const text = __TEXT__;
            const autoPlay = __AUTOPLAY__;

            const voiceSelect =
                document.getElementById("voice");

            const status =
                document.getElementById("status");

            let voices = [];
            let hasSpoken = false;

            function loadVoices() {

                voices = speechSynthesis.getVoices();

                voiceSelect.innerHTML = "";

                if (!voices.length) {
                    status.textContent =
                        "Nenhuma voz disponível.";
                    return;
                }

                voices.forEach((voice, index) => {

                    const option =
                        document.createElement("option");

                    option.value = index;
                    option.textContent =
                        voice.name + " (" + voice.lang + ")";

                    voiceSelect.appendChild(option);

                });

                const portugueseIndex =
                    voices.findIndex(v =>
                        v.lang.toLowerCase().startsWith("pt-br")
                    );

                if (portugueseIndex >= 0) {
                    voiceSelect.value = portugueseIndex;
                } else {

                    const portuguese =
                        voices.findIndex(v =>
                            v.lang.toLowerCase().startsWith("pt")
                        );

                    if (portuguese >= 0) {
                        voiceSelect.value = portuguese;
                    }
                }

                status.textContent =
                    voices.length + " vozes disponíveis.";

                if (autoPlay && !hasSpoken) {

                    hasSpoken = true;

                    setTimeout(() => {
                        speak();
                    }, 500);
                }
            }

            function speak() {

                if (!text.trim()) return;

                if (!("speechSynthesis" in window)) {
                    status.textContent =
                        "Seu navegador não suporta síntese de voz.";
                    return;
                }

                speechSynthesis.cancel();

                const utterance =
                    new SpeechSynthesisUtterance(text);

                const selected =
                    voices[voiceSelect.value];

                if (selected) {
                    utterance.voice = selected;
                }

                utterance.lang =
                    selected ? selected.lang : "pt-BR";

                utterance.rate =
                    Number(document.getElementById("rate").value);

                utterance.volume =
                    Number(document.getElementById("volume").value);

                utterance.onstart = () => {
                    status.textContent = "Reproduzindo resposta...";
                };

                utterance.onend = () => {
                    status.textContent = "Reprodução concluída.";
                };

                utterance.onerror = (event) => {
                    status.textContent =
                        "Não foi possível iniciar a voz: " +
                        event.error;
                };

                speechSynthesis.speak(utterance);
            }

            function stopSpeech() {

                speechSynthesis.cancel();

                status.textContent = "Reprodução interrompida.";
            }

            if ("speechSynthesis" in window) {

                loadVoices();

                speechSynthesis.onvoiceschanged =
                    loadVoices;

                setTimeout(loadVoices, 1000);

            } else {

                status.textContent =
                    "Síntese de voz não suportada.";
            }

        </script>

    </body>
    </html>
    """

    html = html.replace("__TEXT__", safe_text)
    html = html.replace("__AUTOPLAY__", auto_play)

    components.html(
        html,
        height=245,
        scrolling=False
    )
