import numpy as np
import torch

from backend.model_loader import ModelBundle

CATEGORY_NAMES = {
    "Prolongation_binary": "Prolongation",
    "Block_binary": "Blocks",
    "SoundRep_binary": "Sound repetitions",
    "WordRep_binary": "Word repetitions",
    "Interjection_binary": "Interjections",
}


def predict(
    input_values: np.ndarray,
    duration_seconds: float,
    bundle: ModelBundle,
) -> dict:
    waveform = torch.from_numpy(input_values).unsqueeze(0).to(bundle.device)

    with torch.inference_mode():
        logits = bundle.model(input_values=waveform).logits
        if logits.ndim != 2 or logits.shape != (1, len(bundle.labels)):
            raise RuntimeError(
                "The model returned an output shape that does not match its labels."
            )
        probabilities = torch.sigmoid(logits)[0].cpu().tolist()

    categories = []
    for label, probability in zip(bundle.labels, probabilities):
        threshold = bundle.thresholds[label]
        categories.append(
            {
                "label": label,
                "category": CATEGORY_NAMES.get(label, label),
                "detected": probability >= threshold,
                "probability": round(float(probability), 6),
                "threshold": threshold,
            }
        )

    detected_categories = [
        category["category"] for category in categories if category["detected"]
    ]
    possible_disfluency = bool(detected_categories)
    if possible_disfluency:
        summary = "Possible disfluency detected in: " + ", ".join(
            detected_categories
        ) + "."
    else:
        summary = "No supported category crossed its trained detection threshold."

    return {
        "status": "success",
        "possible_disfluency": possible_disfluency,
        "overall_detection": {
            "detected": possible_disfluency,
            "category_count": len(detected_categories),
            "categories": detected_categories,
        },
        "categories": categories,
        "message": summary,
        "audio_duration_seconds": round(duration_seconds, 3),
    }