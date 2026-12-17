
import tempfile
from pathlib import Path

import streamlit as st


@st.cache_resource
def load_whisper():

    from faster_whisper import WhisperModel

    return WhisperModel(
        "small",
        device="cpu",
        compute_type="int8"
    )


def transcribe_audio(audio_bytes):

    model = load_whisper()

    temp_path = None

    try:

        with tempfile.NamedTemporaryFile(
            suffix=".wav",
            delete=False
        ) as temp:

            temp.write(audio_bytes)
            temp_path = Path(temp.name)

        segments, info = model.transcribe(
            str(temp_path),
            language="pt",
            vad_filter=True,
            beam_size=3
        )

        text = " ".join(
            segment.text.strip()
            for segment in segments
        )

        return text.strip()

    finally:

        if temp_path and temp_path.exists():
            temp_path.unlink()
