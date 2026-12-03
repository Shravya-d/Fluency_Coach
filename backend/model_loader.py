import json
import logging
from dataclasses import dataclass
from pathlib import Path

import torch
from transformers import (
    AutoFeatureExtractor,
    Wav2Vec2FeatureExtractor,
    Wav2Vec2ForSequenceClassification,
)

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class ModelBundle:
    model: Wav2Vec2ForSequenceClassification
    feature_extractor: Wav2Vec2FeatureExtractor
    thresholds: dict[str, float]
    labels: tuple[str, ...]
    sampling_rate: int
    target_length: int
    device: torch.device


def load_model(checkpoint_dir: Path) -> ModelBundle:
    checkpoint_dir = Path(checkpoint_dir).resolve()
    required_files = (
        "config.json",
        "model.safetensors",
        "preprocessor_config.json",
        "model_v1_metadata.json",
        "optimal_thresholds.json",
    )
    missing_files = [name for name in required_files if not (checkpoint_dir / name).is_file()]
    if missing_files:
        raise FileNotFoundError(
            f"Incomplete trained model checkpoint at {checkpoint_dir}: "
            f"missing {', '.join(missing_files)}"
        )

    with (checkpoint_dir / "model_v1_metadata.json").open(encoding="utf-8") as file:
        metadata = json.load(file)
    with (checkpoint_dir / "optimal_thresholds.json").open(encoding="utf-8") as file:
        thresholds = json.load(file)

    labels = tuple(metadata["labels"])
    audio_configuration = metadata["audio_configuration"]
    sampling_rate = int(audio_configuration["sampling_rate"])
    target_length = int(audio_configuration["target_length"])

    if not labels or len(set(labels)) != len(labels):
        raise ValueError("The model metadata must contain unique output labels.")
    if set(thresholds) != set(labels):
        raise ValueError("The saved thresholds do not match the model's label mapping.")
    if any(not 0.0 <= float(value) <= 1.0 for value in thresholds.values()):
        raise ValueError("The saved model thresholds must be between 0 and 1.")

    config_path = checkpoint_dir / "config.json"
    with config_path.open(encoding="utf-8") as file:
        config = json.load(file)
    if config.get("architectures") != ["Wav2Vec2ForSequenceClassification"]:
        raise ValueError("The checkpoint is not a Wav2Vec2 sequence classifier.")
    if config.get("problem_type") != "multi_label_classification":
        raise ValueError("The checkpoint is not configured for multi-label prediction.")
    configured_label_count = config.get("num_labels", len(config.get("id2label", {})))
    if int(configured_label_count) != len(labels):
        raise ValueError("The checkpoint output count does not match the label metadata.")

    feature_extractor = AutoFeatureExtractor.from_pretrained(
        str(checkpoint_dir),
        local_files_only=True,
    )
    if feature_extractor.sampling_rate != sampling_rate:
        raise ValueError("The processor sample rate does not match model metadata.")

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = Wav2Vec2ForSequenceClassification.from_pretrained(
        str(checkpoint_dir),
        local_files_only=True,
        use_safetensors=True,
    )
    if model.config.num_labels != len(labels):
        raise ValueError("The loaded model output count does not match the label metadata.")
    model.to(device)
    model.eval()

    logger.info(
        "Loaded fine-tuned Wav2Vec2 weights from %s using %s",
        checkpoint_dir / "model.safetensors",
        device,
    )

    return ModelBundle(
        model=model,
        feature_extractor=feature_extractor,
        thresholds={label: float(thresholds[label]) for label in labels},
        labels=labels,
        sampling_rate=sampling_rate,
        target_length=target_length,
        device=device,
    )