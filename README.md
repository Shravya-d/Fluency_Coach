# Fluency_Coach
Speech Disfluency Detection System
# Fluency Coach

Fluency Coach is a speech analysis project focused on identifying
stuttering-related events using the SEP-28k dataset.

## Dataset

This project uses the SEP-28k dataset released by Apple AIML Research.

The dataset contains speech recordings, extracted audio clips,
and annotations for different speech events.

## Dataset Preparation

The dataset preparation pipeline includes:

1. Downloading the source audio recordings.
2. Extracting audio clips using annotation start and stop sample indices.
3. Matching extracted clips with their corresponding annotations.
4. Generating a metadata CSV containing clip paths and labels.

## Project Structure

```text
Fluency_Coach/
├── notebooks/
│   └── SEP28K_Dataset_Preparation.ipynb
├── src/
│   └── dataset/
│       ├── download_audio.py
│       └── extract_clips.py
├── data/
├── README.md
├── requirements.txt
└── .gitignore