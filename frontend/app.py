import streamlit as st
import requests
import json
from typing import List, Dict, Any

API = "http://localhost:8000"

st.set_page_config(page_title="RxGuideAI", page_icon="💊", layout="wide")

# --- Header ---
st.title("💊 RxGuideAI — Intelligent Medication Assistant")
st.markdown("---")
st.markdown(
    "> ⚠️ **Demo only**: Dosage and interaction data are for illustrative purposes. **Always consult a healthcare professional for medical advice.**"
)
st.markdown("---")

# --- Empty Sidebar (Placeholder for future use) ---
with st.sidebar:
    # This space is reserved for user information to be developed later.
    st.header("User Information")
    st.info("Coming soon!")

# --- Centered Content Container ---
# Using columns to create a centered block of content
col_left, col_center, col_right = st.columns([1, 3, 1])

with col_center:
    st.subheader("Medication Analysis")

    # All inputs are now in the center
    age = st.number_input("Patient Age (Years)", min_value=0, max_value=120, value=40)
    drugs_csv = st.text_input(
        "Medications (comma-separated)", value="warfarin, ibuprofen"
    )
    st.caption("Tip: Try 'simvastatin, clarithromycin'.")

    st.markdown("---")

    text = st.text_area(
        "Or paste clinical text here for automatic extraction:",
        height=200,
        placeholder="e.g., 'Start patient on amlodipine 5mg daily and monitor blood pressure. Patient also takes aspirin.'",
        key="central_text_area",
    )

    analyze_button = st.button("Analyze Text & Drugs", use_container_width=True)

    # --- Main Area for Results ---
    if analyze_button:
        # Build a consistent payload for the backend API
        payload: Dict[str, Any] = {"age": int(age)}
        if text.strip():
            payload["text"] = text.strip()
        elif drugs_csv.strip():
            payload["drugs"] = [d.strip() for d in drugs_csv.split(",") if d.strip()]

        if not payload.get("text") and not payload.get("drugs"):
            st.warning("Please enter drug names or paste clinical text to analyze.")
        else:
            try:
                with st.spinner("Analyzing medications..."):
                    r = requests.post(f"{API}/analyze", json=payload, timeout=60)

                if r.status_code == 200:
                    data = r.json()
                    st.subheader("Analysis Results")
                    st.markdown("---")

                    st.markdown("#### Medication Details")
                    if data.get("normalized_drugs"):
                        st.info(
                            f"**Processed Medications:** {', '.join(data['normalized_drugs'])}"
                        )
                    else:
                        st.info("No medications identified.")
                    st.markdown("---")

                    st.markdown("#### Drug Interactions")
                    if data.get("interactions"):
                        for hit in data["interactions"]:
                            severity = str(hit["severity"]).capitalize()
                            severity_icon = (
                                "⚠️" if severity in ["Major", "Moderate"] else "ℹ️"
                            )
                            st.error(
                                f"{severity_icon} **{hit['drug1']} × {hit['drug2']}** — **{severity}**"
                            )
                            if hit.get("mechanism"):
                                st.caption(f"Mechanism: {hit['mechanism']}")
                            if hit.get("guidance"):
                                st.caption(f"Guidance: {hit['guidance']}")
                            st.markdown("---")
                    else:
                        st.success(
                            "✅ No significant drug interactions found in our database."
                        )

                    st.markdown("#### Dosage Information (Demo)")
                    if data.get("dosages"):
                        for dosage in data["dosages"]:
                            st.markdown(f"**{dosage['drug']}**")
                            st.write(f"**Age Group:** {dosage['age_band']}")
                            if dosage.get("recommended_dose"):
                                st.info(
                                    f"**Typical Dosage:** {dosage['recommended_dose']}"
                                )
                            else:
                                st.warning("Dosage information not available.")
                            if dosage.get("notes"):
                                st.caption(f"Notes: {dosage['notes']}")
                            st.markdown("---")
                    else:
                        st.info(
                            "Dosage information not available for the provided medications."
                        )

                    st.markdown("#### Alternative Suggestions")
                    if data.get("alternatives"):
                        for suggestion in data["alternatives"]:
                            st.markdown(f"**For:** {suggestion['problematic_drug']}")
                            if suggestion["alternatives"]:
                                st.info(
                                    f"**Consider Alternatives:** {', '.join(suggestion['alternatives'])}"
                                )
                            else:
                                st.warning(
                                    "No safe same-class alternatives found in our demo data."
                                )
                            if suggestion.get("rationale"):
                                st.caption(f"Rationale: {suggestion['rationale']}")
                            st.markdown("---")
                    else:
                        st.info("No alternative suggestions available.")

                else:
                    st.error(f"API Error: {r.status_code} — {r.text}")
            except requests.exceptions.ConnectionError:
                st.error(
                    "Could not connect to the backend API. Please ensure your FastAPI application is running."
                )
