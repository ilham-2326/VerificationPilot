import json

import requests
import streamlit as st

from api_client import check_backend, review_document


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="VerificationPilot",
    page_icon="🔍",
    layout="wide"
)


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "result" not in st.session_state:
    st.session_state.result = None


def reset_result():
    st.session_state.result = None


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.title("VerificationPilot")

    st.caption("AI-assisted document review")

    st.divider()

    backend_online = check_backend()

    if backend_online:
        st.success("Backend connected")
    else:
        st.error("Backend disconnected")

    st.divider()

    st.subheader("System capabilities")

    st.write("✓ Image quality analysis")
    st.write("✓ OCR extraction")
    st.write("✓ Field validation")
    st.write("✓ Guideline retrieval")
    st.write("✓ AI explanations")
    st.write("✓ Conditional routing")

    st.divider()

    st.caption("Version 1.0.0")


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.title("Document Review Dashboard")

st.write(
    "Upload a synthetic identity document to analyse "
    "image quality, validate extracted information "
    "and receive an evidence-based recommendation."
)

st.warning(
    "Demonstration only. Use synthetic documents. "
    "Do not upload real identity documents."
)

st.divider()


# --------------------------------------------------
# DOCUMENT UPLOAD
# --------------------------------------------------

left, right = st.columns([1, 1])


with left:

    st.subheader("1. Upload document")

    uploaded_file = st.file_uploader(
        "Choose a PNG or JPEG image",
        type=["png", "jpg", "jpeg"],
        on_change=reset_result
    )

    if uploaded_file is not None:

        st.image(
            uploaded_file,
            caption=uploaded_file.name,
            use_container_width=True
        )

        st.caption(
            f"File size: {uploaded_file.size / 1024:.2f} KB"
        )


# --------------------------------------------------
# ANALYSE DOCUMENT
# --------------------------------------------------

with right:

    st.subheader("2. Run analysis")

    st.write(
        "The AI agent will select the appropriate "
        "analysis tools based on the document."
    )

    analyse = st.button(
        "Analyse Document",
        type="primary",
        use_container_width=True,
        disabled=(
            uploaded_file is None
            or not backend_online
        )
    )

    if analyse and uploaded_file is not None:

        st.session_state.result = None

        try:

            with st.spinner(
                "Analysing document..."
            ):

                result = review_document(
                    filename=uploaded_file.name,
                    content=uploaded_file.getvalue(),
                    content_type=uploaded_file.type
                )

                st.session_state.result = result

            st.success("Analysis completed.")

        except requests.Timeout:

            st.error(
                "The analysis timed out. Please try again."
            )

        except requests.ConnectionError:

            st.error(
                "Unable to connect to the backend."
            )

        except requests.HTTPError as error:

            try:
                detail = error.response.json().get(
                    "detail",
                    "Document analysis failed."
                )

            except ValueError:
                detail = "Document analysis failed."

            st.error(str(detail))

        except requests.RequestException:

            st.error(
                "An unexpected request error occurred."
            )


# --------------------------------------------------
# REVIEW RESULTS
# --------------------------------------------------

result = st.session_state.result


if result is not None:

    st.divider()

    st.header("Review Results")

    action = result["next_step"]


    # --------------------------------------------------
    # RECOMMENDED ACTION
    # --------------------------------------------------

    if action == "request_new_photo":

        st.warning("Recommended action — Retake photo")

    elif action == "request_current_document":

        st.warning(
            "Recommended action — Provide a current document"
        )

    elif action == "manual_review":

        st.info(
            "Recommended action — Human review required"
        )

    elif action == "continue_checks":

        st.success(
            "Recommended action — Continue verification checks"
        )


    # --------------------------------------------------
    # SUMMARY METRICS
    # --------------------------------------------------

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Issues detected",
        len(result["issues"])
    )

    col2.metric(
        "Tools executed",
        len(result["tools_used"])
    )

    col3.metric(
        "Guidelines retrieved",
        len(result["guidelines"])
    )

    col4.metric(
        "Processing time",
        f"{result['processing_time_seconds']:.2f} s"
    )


    st.divider()


    # --------------------------------------------------
    # RESULT TABS
    # --------------------------------------------------

    tab1, tab2, tab3, tab4 = st.tabs([
        "Image Quality",
        "Validation",
        "AI Explanation",
        "Agent Trace"
    ])


    # --------------------------------------------------
    # TAB 1 - IMAGE QUALITY
    # --------------------------------------------------

    with tab1:

        quality = result["quality"]

        st.subheader("Image quality assessment")

        if quality.get("passed"):

            st.success("Image quality passed.")

        else:

            st.warning("Image quality failed.")


        q1, q2, q3 = st.columns(3)

        q1.metric(
            "Blur score",
            quality.get("blur_score", "N/A")
        )

        q2.metric(
            "Brightness",
            quality.get("brightness", "N/A")
        )

        q3.metric(
            "Glare",
            f"{quality.get('glare_percentage', 0)}%"
        )


        st.write(
            "Resolution:",
            quality.get("width", "?"),
            "×",
            quality.get("height", "?")
        )

        st.subheader("Quality issues")

        if quality.get("issues"):

            for issue in quality["issues"]:

                st.warning(
                    issue.replace("_", " ").title()
                )

        else:

            st.success("No image quality issues detected.")


    # --------------------------------------------------
    # TAB 2 - VALIDATION
    # --------------------------------------------------

    with tab2:

        st.subheader("Document validation")

        if result["validation"]:

            st.json(result["validation"])

        else:

            st.info(
                "Validation was skipped or no validation "
                "results were available."
            )


        st.subheader("Detected issues")

        if result["issues"]:

            for issue in result["issues"]:

                st.write(
                    "•",
                    issue.replace("_", " ").title()
                )

        else:

            st.write("No issues reported.")


    # --------------------------------------------------
    # TAB 3 - AI EXPLANATION
    # --------------------------------------------------

    with tab3:

        st.subheader("Review explanation")

        st.write(result["explanation"])


        st.caption(
            f"Explanation source: {result['source']}"
        )

        st.caption(
            f"Retrieval status: {result['retrieval_status']}"
        )


        st.subheader("Guideline citations")

        if result["citations"]:

            for citation in result["citations"]:

                st.write("•", citation)

        else:

            st.info("No citations available.")


        with st.expander("Retrieved guidelines"):

            st.json(result["guidelines"])


    # --------------------------------------------------
    # TAB 4 - AGENT TRACE
    # --------------------------------------------------

    with tab4:

        st.subheader("Agent execution trace")

        st.write(
            "The following tools were executed in order."
        )

        for index, tool in enumerate(
            result["tools_used"],
            start=1
        ):

            tool_name = tool.replace("_", " ").title()

            st.write(
                f"**Step {index}** — {tool_name}"
            )


        if "ocr" not in result["tools_used"]:

            st.info(
                "OCR was skipped by the agent."
            )


        with st.expander("Complete API response"):

            st.json(result)


    # --------------------------------------------------
    # DOWNLOAD REPORT
    # --------------------------------------------------

    st.divider()

    st.download_button(
        label="Download JSON Report",
        data=json.dumps(
            result,
            indent=4
        ),
        file_name="verification_report.json",
        mime="application/json"
    )