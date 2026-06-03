import io
import wave
from azure.cognitiveservices.speech.audio import AudioStreamFormat, PushAudioInputStream  # pyright: ignore[reportMissingTypeStubs]
from azure.cognitiveservices.speech.transcription import ConversationTranscriber  # pyright: ignore[reportMissingTypeStubs]
try:
    from vosk import KaldiRecognizer
except ImportError:
    KaldiRecognizer = object  # type: ignore[assignment,misc]
from aiortc.rtcpeerconnection import RTCPeerConnection
from anyio.from_thread import BlockingPortal

from interview_helper.context_manager.concurrent_websocket import ConcurrentWebSocket
from interview_helper.context_manager.types import ResourceKey


# Static Resource Key Types
WEBSOCKET = ResourceKey[ConcurrentWebSocket]("websocket")

WEBRTC_PEER_CONNECTION = ResourceKey[RTCPeerConnection]("webrtc")
WAVE_WRITE_BUFFER = ResourceKey[tuple[io.BytesIO, wave.Wave_write]]("wave_write_buffer")
TRANSCRIBER_SESSION = ResourceKey[KaldiRecognizer]("kalidi_transcriber")

AZURE_TRANSCRIBER = ResourceKey[ConversationTranscriber]("azure_transcriber")
AZURE_STREAM = ResourceKey[PushAudioInputStream]("azure_push_stream")
AZURE_AUDIO_FORMAT = ResourceKey[AudioStreamFormat]("azure_audio_format")

ANYIO_BLOCKING_PORTAL = ResourceKey[BlockingPortal]("anyio_blocking_portal")
