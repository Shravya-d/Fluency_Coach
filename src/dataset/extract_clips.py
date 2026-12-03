
# For licensing see accompanying LICENSE file.
# Copyright (C) 2021 Apple Inc. All Rights Reserved.
#
# Modified for robust SEP-28k clip extraction.

import os
import argparse
import pathlib

import pandas as pd
from scipy.io import wavfile
from tqdm import tqdm


def extract_clips(label_file, data_dir, output_dir, show_progress=False):

    # Load annotation data
    data = pd.read_csv(label_file, dtype={"EpId": str})

    os.makedirs(output_dir, exist_ok=True)

    # Extraction statistics
    extracted = 0
    already_exists = 0
    missing_audio = 0
    invalid_clips = 0
    errors = 0

    missing_episodes = set()

    # Cache the currently loaded episode
    loaded_wav = None
    audio = None
    sample_rate = None

    rows = data.iterrows()

    if show_progress:
        rows = tqdm(rows, total=len(data))

    for _, row in rows:

        show = str(row["Show"]).strip()
        episode = str(row["EpId"]).strip()
        clip_id = str(row["ClipId"]).strip()

        wav_path = os.path.join(
            data_dir, show, f"{episode}.wav"
        )

        clip_dir = pathlib.Path(
            output_dir, show, episode
        )

        clip_path = clip_dir / f"{show}_{episode}_{clip_id}.wav"

        # Skip clips that have already been extracted
        if clip_path.exists():
            already_exists += 1
            continue

        # Check whether source audio exists
        if not os.path.exists(wav_path):
            missing_audio += 1
            missing_episodes.add((show, episode))
            continue

        try:

            # Load episode audio only when required
            if wav_path != loaded_wav:

                sample_rate, audio = wavfile.read(wav_path)

                if sample_rate != 16000:
                    raise ValueError(
                        f"Expected 16000 Hz, got {sample_rate}"
                    )

                loaded_wav = wav_path

            # Read clip boundaries as sample indices
            start = int(row["Start"])
            stop = int(row["Stop"])

            # Validate boundaries
            if (
                start < 0
                or stop <= start
                or stop > len(audio)
            ):
                invalid_clips += 1
                continue

            # Extract audio segment
            clip = audio[start:stop]

            # Validate extracted clip
            if len(clip) == 0:
                invalid_clips += 1
                continue

            # Create output directory
            clip_dir.mkdir(parents=True, exist_ok=True)

            # Save extracted clip
            wavfile.write(
                str(clip_path),
                sample_rate,
                clip
            )

            extracted += 1

        except Exception as e:

            errors += 1

            print(
                f"\nError processing {show}/{episode}/{clip_id}: {e}"
            )

    # Final summary
    print("\n========== EXTRACTION SUMMARY ==========")
    print("Total annotations:", len(data))
    print("Successfully extracted:", extracted)
    print("Already existing:", already_exists)
    print("Missing audio references:", missing_audio)
    print("Unique missing episodes:", len(missing_episodes))
    print("Invalid clips:", invalid_clips)
    print("Processing errors:", errors)
    print("========================================")


if __name__ == "__main__":

    parser = argparse.ArgumentParser(
        description="Extract clips from SEP-28k or FluencyBank."
    )

    parser.add_argument(
        "--labels",
        type=str,
        required=True,
        help="Path to annotation CSV"
    )

    parser.add_argument(
        "--wavs",
        type=str,
        default="wavs",
        help="Directory containing episode WAV files"
    )

    parser.add_argument(
        "--clips",
        type=str,
        default="clips",
        help="Directory where clips will be saved"
    )

    parser.add_argument(
        "--progress",
        action="store_true",
        help="Display extraction progress"
    )

    args = parser.parse_args()

    extract_clips(
        args.labels,
        args.wavs,
        args.clips,
        args.progress
    )
