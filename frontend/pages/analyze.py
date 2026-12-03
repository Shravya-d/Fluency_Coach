
import hashlib

import streamlit as st

from components import render_html
from components.header import page_header
from services.api_client import analyze_audio
from config import ALLOWED_AUDIO_TYPES


def show_analyze():

    page_header(
        "Speech Analysis",
        "Upload a speech recording to identify possible disfluencies."
    )

    render_html("""
    <div class="info-panel">
        <p>
        <b>Before uploading</b><br>
        Choose a quiet environment when recording your speech.
        Speak naturally and make sure your audio is clear.
        Upload a short recording in WAV or MP3 format.
        </p>
    </div>
    """)

    # AUDIO UPLOAD
    st.markdown(
        '<div class="section-heading">01 · Upload your audio</div>',
        unsafe_allow_html=True
    )

    audio_file = st.file_uploader(
        "Choose your speech recording",
        type=ALLOWED_AUDIO_TYPES,
        help="Supported formats: WAV and MP3."
    )

    if audio_file is not None:
        audio_bytes = audio_file.getvalue()
        analysis_key = hashlib.sha256(audio_bytes).hexdigest()

        if st.session_state.get("analysis_audio_key") != analysis_key:
            st.session_state.pop("analysis_result", None)
            st.session_state["analysis_audio_key"] = analysis_key

        # AUDIO PREVIEW
        st.markdown(
            '<div class="section-heading">02 · Preview your recording</div>',
            unsafe_allow_html=True
        )

        st.audio(
            audio_bytes,
            format=audio_file.type
        )

        file_size = len(audio_bytes) / 1024

        st.success("Your audio file is ready for analysis.")
        st.caption(f"File name: {audio_file.name}")

        col1, col2 = st.columns(2)

        with col1:
            st.metric("File size", f"{file_size:.1f} KB")

        with col2:
            st.metric("File format", audio_file.name.split(".")[-1].upper())

        st.markdown("---")

        # ANALYSIS
        st.markdown(
            '<div class="section-heading">03 · Analyze your speech</div>',
            unsafe_allow_html=True
        )

        if st.button(
            "✨ Analyze My Speech",
            use_container_width=True
        ):
            with st.spinner("Analyzing your speech..."):
                result = analyze_audio(audio_file)
            st.session_state["analysis_result"] = result

        result = st.session_state.get("analysis_result")
        if result is not None:
            if result.get("status") == "error":
                st.error(
                    result.get(
                        "message",
                        "Analysis is currently unavailable. Please try again.",
                    )
                )

            elif (
                result.get("status") == "success"
                and isinstance(result.get("categories"), list)
                and isinstance(result.get("overall_detection"), dict)
            ):
                overall_detected = result["overall_detection"].get("detected")
                if not isinstance(overall_detected, bool):
                    st.error("The backend returned an incomplete analysis result.")
                else:
                    st.markdown("### Analysis Result")

                    if overall_detected:
                        st.warning("Possible speech disfluency detected.")
                    else:
                        st.success("No supported disfluency category detected.")

                    st.write(result.get("message", "Analysis completed."))
                    if result.get("audio_duration_seconds") is not None:
                        st.caption(
                            "Recording duration: "
                            f"{result['audio_duration_seconds']:.2f} seconds. "
                            "The model analyzes the first 3 seconds."
                        )

                    st.markdown("#### Category results")
                    for category in result["categories"]:
                        if not isinstance(category, dict):
                            st.error(
                                "The backend returned an invalid category result."
                            )
                            break

                        name = category.get("category", category.get("label", "Category"))
                        probability = category.get("probability")
                        threshold = category.get("threshold")
                        detected = category.get("detected")

                        if (
                            not isinstance(probability, (int, float))
                            or not 0 <= probability <= 1
                            or not isinstance(threshold, (int, float))
                            or not 0 <= threshold <= 1
                            or not isinstance(detected, bool)
                        ):
                            st.error(
                                f"The backend returned invalid scores for {name}."
                            )
                            break

                        with st.container(border=True):
                            col1, col2 = st.columns([3, 1])
                            with col1:
                                st.markdown(f"**{name}**")
                                st.progress(float(probability))
                                st.caption(
                                    f"Model score: {probability:.1%} · "
                                    f"Detection threshold: {threshold:.1%}"
                                )
                            with col2:
                                if detected:
                                    st.warning("Detected")
                                else:
                                    st.success("Not detected")

            else:
                st.error("Unexpected response received from the backend.")

    else:

        st.info(
            "Upload an audio file to see its preview and begin analysis."
        )

    render_html("""
    <div class="footer">
        FLUENCY COACH · SPEECH AWARENESS PLATFORM<br>
        This tool supports speech awareness and is not a medical diagnosis.
    </div>
    """)
