# Fluency Coach

## Run Fluency Coach

The backend loads the existing fine-tuned Wav2Vec2 checkpoint from
`model-checkpoints/`. It does not download the base model or train weights.
Keep `config.json`, `model.safetensors`, `preprocessor_config.json`,
`model_v1_metadata.json`, and `optimal_thresholds.json` together in that
directory. Use Python 3.11 or newer.

### Start the backend

From the project root, install the backend dependencies and start the API:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r backend\requirements.txt
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000
```

The model loads once during startup. Check `http://localhost:8000/health` for
readiness. Uploads are analyzed as mono 16 kHz audio; the trained processor
normalizes the waveform, which is then padded or truncated to 3 seconds.
The API accepts WAV and MP3 files; MP3 decoding is provided by the backend
dependencies and does not require a separate FFmpeg installation.

### Start the frontend

In a second terminal, install the Streamlit requirements and launch the app:

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -r frontend\requirements.txt
streamlit run frontend\app.py
```

Open the local Streamlit URL (normally `http://localhost:8501`), select
**Analyze Speech**, upload a WAV or MP3 recording, and click
**Analyze My Speech**. The result shows the overall outcome, each trained
category's model score and saved detection threshold, and the final
classification. Set `API_URL` in the environment if the API is not at
`http://localhost:8000`.

The backend dependencies are listed separately in `backend/requirements.txt`;
the root requirements file remains for dataset utilities.

## Dataset

This project uses the **SEP-28k Stuttering Dataset** released by Apple AIML Research.

The prepared dataset is hosted separately on Google Drive because of its large storage requirements.

### Dataset Access

[Access the SEP28K Dataset – Google Drive](https://drive.google.com/drive/folders/11KHw__flQQElHo5yqHgfw6VLCndXp4Ao?usp=sharing)

The dataset contains:

- `wavs/` – Original audio recordings.
- `clips/` – Extracted audio clips.
- `SEP28K_metadata.csv` – Metadata and annotations associated with the extracted clips.

### Dataset Directory Structure

```text
SEP28K/
├── wavs/
├── clips/
└── SEP28K_metadata.csv
```

### Dataset Setup

1. Open the Google Drive dataset link.
2. Download the dataset files you need.
3. Place them in the expected local dataset directory.
4. Install the project dependencies.
5. Run the dataset preparation or analysis notebook.

**Note:** The dataset is not included in this GitHub repository. Users must obtain it separately and comply with the original dataset's licensing and attribution requirements.

### Original Dataset Source

https://github.com/apple-aiml-research/ml-stuttering-events-dataset