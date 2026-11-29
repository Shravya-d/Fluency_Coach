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