import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from starlette.concurrency import run_in_threadpool

from backend.audio_preprocessing import AudioProcessingError, preprocess_audio
from backend.model_loader import ModelBundle, load_model
from backend.prediction import predict

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

CHECKPOINT_DIR = Path(__file__).resolve().parent.parent / "model-checkpoints"


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.model_bundle = load_model(CHECKPOINT_DIR)
    logger.info("Wav2Vec2 model is ready on %s", app.state.model_bundle.device)
    yield


app = FastAPI(
    title="Fluency Coach API",
    description="Speech disfluency inference using the supplied fine-tuned model.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:8501",
        "http://127.0.0.1:8501",
    ],
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


@app.get("/health")
async def health(request: Request):
    bundle: ModelBundle | None = getattr(request.app.state, "model_bundle", None)
    return {
        "status": "ok" if bundle is not None else "starting",
        "model_loaded": bundle is not None,
        "device": str(bundle.device) if bundle is not None else None,
    }


@app.post("/predict")
async def predict_endpoint(
    request: Request,
    file: UploadFile = File(...),
):
    if not file.filename:
        raise HTTPException(status_code=400, detail="Choose a WAV or MP3 audio file.")

    extension = Path(file.filename).suffix.lower()
    if extension not in {".wav", ".mp3"}:
        raise HTTPException(
            status_code=415,
            detail="Unsupported audio format. Upload a WAV or MP3 file.",
        )

    audio_bytes = await file.read()
    if not audio_bytes:
        raise HTTPException(status_code=400, detail="The uploaded audio file is empty.")

    bundle: ModelBundle | None = getattr(request.app.state, "model_bundle", None)
    if bundle is None:
        raise HTTPException(status_code=503, detail="The speech model is not ready.")

    try:
        input_values, duration_seconds = await run_in_threadpool(
            preprocess_audio,
            audio_bytes,
            bundle.feature_extractor,
            bundle.sampling_rate,
            bundle.target_length,
            extension,
        )
    except AudioProcessingError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

    try:
        return await run_in_threadpool(
            predict,
            input_values,
            duration_seconds,
            bundle,
        )
    except Exception as error:
        logger.exception("Model inference failed")
        raise HTTPException(
            status_code=500,
            detail="The model could not analyze this audio.",
        ) from error
