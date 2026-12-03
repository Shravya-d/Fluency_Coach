
import requests

from config import PREDICT_ENDPOINT


def analyze_audio(audio_file):
    try:
        audio_bytes = audio_file.getvalue()
        files = {
            "file": (
                audio_file.name,
                audio_bytes,
                audio_file.type or "audio/wav"
            )
        }

        response = requests.post(
            PREDICT_ENDPOINT,
            files=files,
            timeout=120
        )

        try:
            result = response.json()
        except ValueError:
            return {
                "status": "error",
                "message": "The backend returned an invalid response.",
            }

        if not isinstance(result, dict):
            return {
                "status": "error",
                "message": "The backend returned an unexpected response.",
            }

        if not response.ok:
            detail = result.get("detail", "The backend could not analyze this audio.")
            if isinstance(detail, list):
                detail = "; ".join(
                    str(item.get("msg", item)) if isinstance(item, dict) else str(item)
                    for item in detail
                )
            return {"status": "error", "message": str(detail)}

        return result

    except requests.exceptions.ConnectionError:
        return {
            "status": "error",
            "message": (
                "The backend is not running or could not be reached. "
                "Start the API and try again."
            ),
        }

    except requests.exceptions.Timeout:
        return {
            "status": "error",
            "message": "Analysis took too long. Please try again.",
        }

    except requests.exceptions.RequestException as error:
        return {
            "status": "error",
            "message": f"Could not analyze audio: {error}",
        }
