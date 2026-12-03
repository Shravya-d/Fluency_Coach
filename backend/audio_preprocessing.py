import io
import math

import miniaudio
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly
from transformers import Wav2Vec2FeatureExtractor


class AudioProcessingError(ValueError):
    """Raised when an uploaded file cannot be prepared for model inference."""


def preprocess_audio(
    audio_bytes: bytes,
    feature_extractor: Wav2Vec2FeatureExtractor,
    sampling_rate: int = 16000,
    target_length: int = 48000,
    file_extension: str = ".wav",
) -> tuple[np.ndarray, float]:
    try:
        if file_extension.lower() == ".mp3":
            decoded = miniaudio.mp3_read_f32(audio_bytes)
            audio = np.asarray(decoded.samples, dtype=np.float32).reshape(
                -1,
                decoded.nchannels,
            )
            source_rate = decoded.sample_rate
        else:
            audio, source_rate = sf.read(
                io.BytesIO(audio_bytes),
                dtype="float32",
                always_2d=True,
            )
    except (
        RuntimeError,
        ValueError,
        sf.LibsndfileError,
        miniaudio.MiniaudioError,
    ) as error:
        raise AudioProcessingError(
            "The audio could not be decoded. Upload a valid WAV or MP3 file."
        ) from error

    if audio.size == 0 or source_rate <= 0:
        raise AudioProcessingError("The uploaded audio contains no samples.")

    if not np.isfinite(audio).all():
        raise AudioProcessingError("The uploaded audio contains invalid sample values.")

    duration_seconds = audio.shape[0] / source_rate
    mono_audio = audio.mean(axis=1, dtype=np.float32)

    if source_rate != sampling_rate:
        divisor = math.gcd(source_rate, sampling_rate)
        mono_audio = resample_poly(
            mono_audio,
            sampling_rate // divisor,
            source_rate // divisor,
        ).astype(np.float32, copy=False)

    try:
        processed = feature_extractor(
            mono_audio,
            sampling_rate=sampling_rate,
            return_tensors="np",
        )
        input_values = np.asarray(processed.input_values[0], dtype=np.float32)
    except (TypeError, ValueError) as error:
        raise AudioProcessingError(
            "The audio could not be prepared for the speech model."
        ) from error

    if input_values.size == 0 or not np.isfinite(input_values).all():
        raise AudioProcessingError(
            "The audio could not be prepared for the speech model."
        )

    if input_values.size < target_length:
        input_values = np.pad(
            input_values,
            (0, target_length - input_values.size),
            mode="constant",
        )
    else:
        input_values = input_values[:target_length]

    return np.ascontiguousarray(input_values, dtype=np.float32), duration_seconds