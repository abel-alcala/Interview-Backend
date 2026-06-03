from interview_helper.context_manager.resource_keys import WAVE_WRITE_BUFFER
from wave import Wave_write
from interview_helper.audio_stream_handler.types import PCMAudioArray
import numpy as np
from av.audio.frame import AudioFrame
import logging
import anyio.to_thread

from interview_helper.context_manager.session_context_manager import SessionContext

from interview_helper.audio_stream_handler.types import AudioChunk

logger = logging.getLogger(__name__)


def to_pcm(
    frame: AudioFrame,
) -> AudioChunk:
    chunks: list[PCMAudioArray] = []

    # Causes a robotic voice.
    # resampler = AudioResampler(
    #     format="s16p",
    #     layout=layout,
    #     rate=target_rate,
    # )

    # for rframe in resampler.resample(frame):
    rframe = frame
    arr = rframe.to_ndarray()
    pcm = np.asarray(arr, dtype=np.int16)

    chunks.append(pcm)

    return AudioChunk(data=chunks, framerate=frame.sample_rate, number_of_channels=2)


async def write_to_memory_audio_consumer(ctx: SessionContext, audio_chunk: AudioChunk):
    """Buffer audio chunks in-memory as a WAV (replacing disk writes)."""
    import io
    import wave as wave_mod

    buf_and_wf = await ctx.get(WAVE_WRITE_BUFFER)
    if buf_and_wf is None:
        raw_buf: io.BytesIO = io.BytesIO()
        wf: wave_mod.Wave_write = wave_mod.open(raw_buf, "wb")
        wf.setnchannels(audio_chunk.number_of_channels)
        wf.setsampwidth(2)  # 2 bytes for 16-bit audio
        wf.setframerate(audio_chunk.framerate)
        await ctx.register(WAVE_WRITE_BUFFER, (raw_buf, wf))
        buf_and_wf = (raw_buf, wf)

    raw_buf, wf = buf_and_wf
    await anyio.to_thread.run_sync(write_pcmaudio_to_wav, audio_chunk, wf)


async def upload_audio_to_firebase(ctx: SessionContext):
    """Finalizer: close the in-memory WAV, upload to Firebase Storage."""
    import json
    import firebase_admin
    from firebase_admin import credentials
    from interview_helper.storage.firebase_storage import upload_audio

    buf_and_wf = await ctx.get(WAVE_WRITE_BUFFER)
    if buf_and_wf is None:
        return  # Nothing recorded this session

    raw_buf, wf = buf_and_wf
    wf.close()
    wav_bytes = raw_buf.getvalue()
    await ctx.unregister(WAVE_WRITE_BUFFER)

    settings = ctx.get_settings()
    if not settings.firebase_service_account_key or not settings.firebase_storage_bucket:
        logger.warning(
            "Firebase Storage not configured — audio for session %s discarded",
            ctx.session_id,
        )
        return

    try:
        firebase_admin.get_app()
    except ValueError:
        sa_dict = json.loads(settings.firebase_service_account_key)
        cred = credentials.Certificate(sa_dict)
        firebase_admin.initialize_app(cred, {
            "storageBucket": settings.firebase_storage_bucket
        })

    project_id_str = str(ctx.project_id)
    session_id_str = str(ctx.session_id)

    await anyio.to_thread.run_sync(
        lambda: upload_audio(
            settings.firebase_storage_bucket,  # type: ignore[arg-type]
            project_id_str,
            session_id_str,
            wav_bytes,
        )
    )
    logger.info(
        "Uploaded audio for session %s / project %s to Firebase Storage",
        session_id_str,
        project_id_str,
    )


async_audio_firebase_consumer_pair = (
    write_to_memory_audio_consumer,
    upload_audio_to_firebase,
)


def write_pcmaudio_to_wav(audio_chunk: AudioChunk, open_wave_fd: Wave_write):
    """
    Writes an AudioChunk to a WAV file.
    """

    full_frame = np.concatenate(audio_chunk.data, axis=0)

    try:
        open_wave_fd.writeframes(full_frame.tobytes())
    except AttributeError:
        pass  # Expected when closing the file, this is OK as we don't care about the last little bit.
