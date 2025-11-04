#!/usr/bin/env python3
"""MCP Voice-to-Text Server using Whisper.

Provides two tools:
1. voice_to_prompt: Captures voice input and returns it as text for prompting
2. voice_to_clipboard: Captures voice, detects "y final" marker, copies to clipboard
"""

import asyncio
import logging
import sys
import time
from typing import Any

import numpy as np
import pyperclip
import sounddevice as sd
import whisper
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

# Audio recording settings
SAMPLE_RATE = 16000  # Whisper expects 16kHz
CHANNELS = 1
SILENCE_THRESHOLD = 0.01  # Threshold for silence detection
SILENCE_DURATION = 2.0  # Seconds of silence to stop recording
MAX_RECORDING_TIME = 60.0  # Maximum recording time in seconds

# Initialize Whisper model (using base model for speed/accuracy balance)
# For Windows, "base" is a good compromise. Use "small" or "medium" for better accuracy
logger.info("Loading Whisper model...")
whisper_model = whisper.load_model("base")
logger.info("Whisper model loaded successfully")


class AudioRecorder:
    """Handles audio recording with silence detection."""

    def __init__(
        self,
        sample_rate: int = SAMPLE_RATE,
        silence_threshold: float = SILENCE_THRESHOLD,
        silence_duration: float = SILENCE_DURATION,
        max_duration: float = MAX_RECORDING_TIME,
    ):
        self.sample_rate = sample_rate
        self.silence_threshold = silence_threshold
        self.silence_duration = silence_duration
        self.max_duration = max_duration
        self.audio_data = []
        self.is_recording = False
        self.last_sound_time = None
        self.start_time = None

    def audio_callback(self, indata, frames, time_info, status):
        """Callback for audio stream."""
        if status:
            logger.warning(f"Audio callback status: {status}")

        # Calculate RMS (Root Mean Square) to detect sound level
        rms = np.sqrt(np.mean(indata**2))

        # Store audio data
        self.audio_data.append(indata.copy())

        # Check if there's sound above threshold
        if rms > self.silence_threshold:
            self.last_sound_time = time.time()

    def record_until_silence(self) -> np.ndarray:
        """Record audio until silence is detected or max duration reached."""
        self.audio_data = []
        self.last_sound_time = time.time()
        self.start_time = time.time()
        self.is_recording = True

        logger.info("🎤 Recording started... Speak now!")

        with sd.InputStream(
            samplerate=self.sample_rate,
            channels=CHANNELS,
            callback=self.audio_callback,
            dtype=np.float32,
        ):
            while self.is_recording:
                time.sleep(0.1)

                # Check for silence duration
                if self.last_sound_time and (time.time() - self.last_sound_time) > self.silence_duration:
                    logger.info("Silence detected, stopping recording")
                    break

                # Check for max duration
                if (time.time() - self.start_time) > self.max_duration:
                    logger.info("Max recording time reached, stopping")
                    break

        # Concatenate all audio chunks
        if self.audio_data:
            audio_array = np.concatenate(self.audio_data, axis=0)
            # Convert to mono if needed
            if audio_array.ndim > 1:
                audio_array = audio_array.mean(axis=1)
            logger.info(f"Recording stopped. Duration: {len(audio_array) / self.sample_rate:.2f}s")
            return audio_array.flatten()
        else:
            logger.warning("No audio data recorded")
            return np.array([])


def transcribe_audio(audio_data: np.ndarray) -> str:
    """Transcribe audio using Whisper.

    Args:
        audio_data: Audio data as numpy array

    Returns:
        Transcribed text
    """
    if len(audio_data) == 0:
        return ""

    logger.info("Transcribing audio with Whisper...")

    # Whisper expects audio in float32 format normalized to [-1, 1]
    audio_data = audio_data.astype(np.float32)

    # Transcribe with Whisper (Spanish language)
    result = whisper_model.transcribe(
        audio_data,
        language="es",  # Spanish
        fp16=False,  # Disable FP16 for CPU compatibility
    )

    text = result["text"].strip()
    logger.info(f"Transcription complete: {text[:100]}...")

    return text


async def voice_to_prompt() -> str:
    """Capture voice input and return as text.

    Returns:
        Transcribed text from voice input
    """
    recorder = AudioRecorder()

    # Record audio until silence
    audio_data = recorder.record_until_silence()

    # Transcribe
    text = transcribe_audio(audio_data)

    return text


async def voice_to_clipboard() -> dict[str, Any]:
    """Capture voice input, detect 'punto y final' marker, and copy to clipboard.

    If the transcription ends with 'punto y final', removes it and copies the rest
    to the clipboard.

    Returns:
        Dictionary with status and message
    """
    recorder = AudioRecorder()

    # Record audio until silence
    audio_data = recorder.record_until_silence()

    # Transcribe
    text = transcribe_audio(audio_data)

    # Check for "punto y final" marker (case insensitive)
    text_lower = text.lower().strip()
    final_markers = ["punto y final", "punto i final", "punto final", "punto", ". y final"]

    found_marker = False
    cleaned_text = text

    for marker in final_markers:
        if text_lower.endswith(marker):
            # Remove the marker from the end
            marker_start = len(text) - len(marker)
            cleaned_text = text[:marker_start].strip()
            found_marker = True
            logger.info(f"Detected marker '{marker}', removing from text")
            break

    if not found_marker:
        return {
            "success": False,
            "message": "No se detectó el marcador 'punto y final' al final del audio",
            "transcription": text,
        }

    # Copy to clipboard
    try:
        pyperclip.copy(cleaned_text)
        logger.info(f"Text copied to clipboard: {cleaned_text[:100]}...")
        return {
            "success": True,
            "message": "Texto copiado al portapapeles exitosamente",
            "transcription": cleaned_text,
        }
    except Exception as e:
        logger.error(f"Error copying to clipboard: {e}")
        return {
            "success": False,
            "message": f"Error al copiar al portapapeles: {str(e)}",
            "transcription": cleaned_text,
        }


# Create MCP server
app = Server("mcp-voice-to-text-server")


@app.list_tools()
async def list_tools() -> list[Tool]:
    """List available voice-to-text tools."""
    return [
        Tool(
            name="voice_to_prompt",
            description=(
                "Captura entrada de voz del usuario y la convierte en texto usando Whisper. "
                "La grabación comienza inmediatamente y se detiene automáticamente después de "
                "detectar una pausa prolongada (2 segundos de silencio). El texto transcrito "
                "se devuelve como resultado y puede usarse como prompt para consultas."
            ),
            inputSchema={
                "type": "object",
                "properties": {},
                "required": [],
            },
        ),
        Tool(
            name="voice_to_clipboard",
            description=(
                "Captura entrada de voz y la copia al portapapeles si detecta el marcador 'punto y final'. "
                "La grabación comienza inmediatamente y se detiene después de una pausa prolongada. "
                "Si el usuario dice 'punto y final' al terminar, el texto transcrito (sin el marcador) "
                "se copia automáticamente al portapapeles. Útil para dictar texto que se necesita "
                "en otras aplicaciones."
            ),
            inputSchema={
                "type": "object",
                "properties": {},
                "required": [],
            },
        ),
    ]


@app.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent]:
    """Handle tool calls for voice-to-text operations."""
    try:
        if name == "voice_to_prompt":
            text = await voice_to_prompt()
            return [
                TextContent(
                    type="text",
                    text=f"Transcripción completada:\n\n{text}",
                )
            ]

        elif name == "voice_to_clipboard":
            result = await voice_to_clipboard()

            if result["success"]:
                return [
                    TextContent(
                        type="text",
                        text=(
                            f"✅ {result['message']}\n\n"
                            f"Texto copiado:\n{result['transcription']}"
                        ),
                    )
                ]
            else:
                return [
                    TextContent(
                        type="text",
                        text=(
                            f"❌ {result['message']}\n\n"
                            f"Transcripción obtenida:\n{result['transcription']}\n\n"
                            f"Nota: Asegúrate de decir 'punto y final' al terminar tu dictado."
                        ),
                    )
                ]

        else:
            return [
                TextContent(
                    type="text",
                    text=f"Error: Herramienta desconocida '{name}'",
                )
            ]

    except Exception as e:
        logger.error(f"Error in tool '{name}': {e}", exc_info=True)
        return [
            TextContent(
                type="text",
                text=f"Error al ejecutar la herramienta: {str(e)}",
            )
        ]


async def main():
    """Run the MCP server."""
    logger.info("Starting MCP Voice-to-Text Server...")
    logger.info("Available tools: voice_to_prompt, voice_to_clipboard")

    async with stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options(),
        )


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Server stopped by user")
    except Exception as e:
        logger.error(f"Server error: {e}", exc_info=True)
        sys.exit(1)
