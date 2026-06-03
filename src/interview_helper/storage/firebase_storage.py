"""
Thin wrapper around firebase-admin Storage for audio files.
Path convention:  interview-audio/{project_id}/{session_id}.wav
This is entirely separate from incident data in Firestore.
"""
import firebase_admin
from firebase_admin import storage as fb_storage


def _bucket(bucket_name: str):
    try:
        firebase_admin.get_app()
    except ValueError:
        raise RuntimeError(
            "firebase_admin must be initialized before calling storage helpers"
        )
    return fb_storage.bucket(bucket_name)


def audio_blob_path(project_id: str, session_id: str) -> str:
    return f"interview-audio/{project_id}/{session_id}.wav"


def upload_audio(
    bucket_name: str,
    project_id: str,
    session_id: str,
    wav_bytes: bytes,
) -> str:
    """Upload WAV bytes, return the GCS blob path (not a signed URL)."""
    blob_path = audio_blob_path(project_id, session_id)
    bucket = _bucket(bucket_name)
    blob = bucket.blob(blob_path)
    blob.upload_from_string(wav_bytes, content_type="audio/wav")
    return blob_path


def download_audio(bucket_name: str, project_id: str, session_id: str) -> bytes | None:
    """Download a single session's WAV bytes. Returns None if not found."""
    blob_path = audio_blob_path(project_id, session_id)
    bucket = _bucket(bucket_name)
    blob = bucket.blob(blob_path)
    if not blob.exists():
        return None
    return blob.download_as_bytes()


def delete_audio(bucket_name: str, project_id: str, session_id: str) -> None:
    """Delete a single session's WAV. Silently ignores missing files."""
    blob_path = audio_blob_path(project_id, session_id)
    bucket = _bucket(bucket_name)
    blob = bucket.blob(blob_path)
    if blob.exists():
        blob.delete()
