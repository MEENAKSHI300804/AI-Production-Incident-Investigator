
import requests
import pandas as pd
import streamlit as st


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

import os

API_URL = os.getenv(
    "API_URL",
    "http://127.0.0.1:8000"
)
MAX_FILE_SIZE = 5 * 1024 * 1024

st.set_page_config(
    page_title="Incident Investigator",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)


# --------------------------------------------------
# CUSTOM STYLING
# --------------------------------------------------

st.markdown(
    """
    <style>
        .stApp {
            background-color: #F5F1E8;
            color: #26382F;
        }

        [data-testid="stSidebar"] {
            background-color: #E8E4D8;
        }

        h1, h2, h3 {
            color: #244B3B;
        }

        .main-title {
            font-size: 34px;
            font-weight: 800;
            color: #244B3B;
        }

        .subtitle {
            font-size: 15px;
            color: #77756C;
        }

        .status-card {
            background-color: #E4EBDD;
            padding: 18px;
            border-radius: 12px;
            border-left: 5px solid #426B50;
        }

        .info-card {
            background-color: #EEE5D9;
            padding: 18px;
            border-radius: 12px;
            border-left: 5px solid #B96D4C;
        }
    </style>
    """,
    unsafe_allow_html=True
)


# --------------------------------------------------
# HELPER: DISPLAY INVESTIGATION REPORT
# --------------------------------------------------

def display_investigation_report(report):

    verified = report.get(
        "verified_investigation",
        report
    )

    historical = report.get(
        "historical_retrieval",
        {}
    )

    st.success("Investigation completed successfully!")

    st.divider()

    # VERIFIED RESULTS

    st.subheader("Verified Investigation Results")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Total Logs",
            verified.get("total_logs", 0)
        )

    with col2:
        st.metric(
            "Total Errors",
            verified.get("total_errors", 0)
        )

    with col3:
        st.metric(
            "Confidence",
            f"{verified.get('confidence_percentage', 0)}%"
        )

    st.write("")

    root_cause = verified.get(
        "predicted_root_cause",
        "Not available"
    )

    confidence_level = verified.get(
        "confidence_level",
        "Not available"
    )

    st.markdown(
        f"""
        <div class="status-card">
            <h3>Predicted Root Cause</h3>
            <h2>{root_cause}</h2>
            <p>Confidence Level: {confidence_level}</p>
            <p>
                This is a likely diagnosis, not a confirmed root cause.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    # PREPROCESSING RESULTS

    if "raw_logs_count" in report:

        st.subheader("Log Preprocessing")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Raw Logs",
            report.get("raw_logs_count", 0)
        )

        col2.metric(
            "Valid Logs",
            report.get("valid_logs_count", 0)
        )

        col3.metric(
            "Invalid Logs",
            report.get("invalid_logs_count", 0)
        )

    # ERROR FREQUENCY

    st.subheader("Error Frequency")

    error_frequency = verified.get(
        "error_frequency",
        {}
    )

    if error_frequency:

        chart_data = pd.DataFrame(
            {
                "Error": list(error_frequency.keys()),
                "Count": list(error_frequency.values())
            }
        )

        st.bar_chart(
            chart_data,
            x="Count",
            y="Error",
            horizontal=True
        )

    else:
        st.info("No error frequency data available.")

    # SUPPORTING EVIDENCE

    with st.expander("View Supporting Evidence"):

        evidence = verified.get(
            "supporting_evidence",
            {}
        )

        if evidence:

            for failure, logs in evidence.items():

                st.markdown(f"**{failure}**")

                if logs:

                    for log in logs:
                        st.write(f"- {log}")

                else:
                    st.write("No supporting evidence.")

        else:
            st.info("No supporting evidence available.")

    # INCIDENT TIMELINE

    with st.expander("View Incident Timeline"):

        patterns = verified.get(
            "time_based_patterns",
            []
        )

        if patterns:

            for pattern in patterns:

                st.write(
                    f"**Starting error:** "
                    f"{pattern.get('starting_error', '')}"
                )

                for related_error in pattern.get(
                    "related_errors",
                    []
                ):
                    st.write(f"-> {related_error}")

                st.divider()

        else:
            st.info("No timeline patterns available.")

    # HISTORICAL RETRIEVAL

    st.divider()

    st.subheader("Historical Evidence - RAG")

    retrieved_evidence = historical.get(
        "retrieved_evidence",
        report.get("rag_retrieved_evidence", [])
    )

    retrieved_count = historical.get(
        "retrieved_count",
        report.get("rag_retrieved_count", 0)
    )

    st.metric(
        "Historical Logs Retrieved",
        retrieved_count
    )

    if retrieved_evidence:

        for index, item in enumerate(
            retrieved_evidence,
            start=1
        ):

            with st.expander(
                f"Historical Evidence {index}"
            ):

                st.write(
                    f"**Log:** {item.get('log', '')}"
                )

                distance = item.get(
                    "cosine_distance",
                    item.get("distance", "N/A")
                )

                st.write(
                    f"**Cosine Distance:** {distance}"
                )

                st.json(
                    item.get("metadata", {})
                )

    else:
        st.info("No historical evidence retrieved.")

    # AI RECOMMENDATIONS

    st.divider()

    st.subheader("AI Investigation Assistant")

    llm_status = report.get(
        "llm_analysis_status",
        "Not available"
    )

    st.write(f"**AI Analysis Status:** {llm_status}")

    llm_analysis = report.get(
        "llm_analysis",
        ""
    )

    if llm_analysis:

        st.markdown(llm_analysis)

        st.warning(
            "AI recommendations are unverified suggestions. "
            "An engineer must validate them using actual evidence."
        )

    else:

        st.info(
            "AI recommendations were not requested for this investigation."
        )

    # COMPLETE REPORT

    with st.expander("View Complete Investigation JSON"):
        st.json(report)


# --------------------------------------------------
# HELPER: HANDLE API ERRORS
# --------------------------------------------------

def display_api_error(response):

    try:
        error_details = response.json().get(
            "detail",
            response.text
        )

    except ValueError:
        error_details = response.text

    st.error(
        f"API Error ({response.status_code}): {error_details}"
    )


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.title("Incident AI")

    st.caption("Production Incident Investigator")

    st.divider()

    st.subheader("Navigation")

    page = st.radio(
        "Select a page",
        [
            "Dashboard",
            "Incident Investigation",
            "Upload Log File",
            "Investigation History"
        ]
    )

    st.divider()

    st.caption("AI Production Incident Investigator")
    st.caption("Backend: FastAPI")
    st.caption("AI Model: Qwen2.5 1.5B")


# --------------------------------------------------
# DASHBOARD PAGE
# --------------------------------------------------

if page == "Dashboard":

    st.markdown(
        '<p class="main-title">'
        'Production Incident Dashboard'
        '</p>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<p class="subtitle">'
        'Monitor, investigate and understand production failures.'
        '</p>',
        unsafe_allow_html=True
    )

    st.divider()

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Investigation Engine", "Ready")

    with col2:
        st.metric("AI Model", "Qwen2.5")

    with col3:
        st.metric("Backend", "FastAPI")

    st.write("")

    left, right = st.columns(2)

    with left:

        st.markdown(
            """
            <div class="status-card">
                <h3>Investigation Engine</h3>
                <p>
                    Analyze production logs, identify error patterns,
                    and predict possible root causes.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

    with right:

        st.markdown(
            """
            <div class="info-card">
                <h3>AI Investigation Assistant</h3>
                <p>
                    Retrieve historical evidence and generate
                    technical investigation recommendations.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.write("")

    st.subheader("Supported Incident Scenarios")

    scenario_col1, scenario_col2, scenario_col3, scenario_col4 = (
        st.columns(4)
    )

    with scenario_col1:
        st.info("Database Failure")

    with scenario_col2:
        st.warning("Payment Failure")

    with scenario_col3:
        st.error("API Failure")

    with scenario_col4:
        st.success("Order Failure")


# --------------------------------------------------
# SCENARIO-BASED INVESTIGATION PAGE
# --------------------------------------------------

elif page == "Incident Investigation":

    st.title("Incident Investigation")

    st.write(
        "Select a simulated production failure to begin an investigation."
    )

    scenario = st.selectbox(
        "Choose incident scenario",
        [
            "database",
            "payment",
            "api",
            "order"
        ]
    )

    include_llm = st.checkbox(
        "Generate AI recommendations using Qwen",
        value=False
    )

    if st.button(
        "Start Investigation",
        type="primary",
        use_container_width=True
    ):

        request_data = {
            "scenario": scenario,
            "include_llm": include_llm
        }

        try:

            with st.spinner(
                "Investigating incident... Please wait."
            ):

                response = requests.post(
                    f"{API_URL}/investigate",
                    json=request_data,
                    timeout=300
                )

            if response.status_code == 200:

                result = response.json()

                report = result.get(
                    "investigation_report",
                    {}
                )

                display_investigation_report(report)

            else:
                display_api_error(response)

        except requests.exceptions.ConnectionError:

            st.error(
                "Cannot connect to FastAPI. "
                "Make sure the backend is running on port 8000."
            )

        except requests.exceptions.Timeout:

            st.error(
                "The investigation took too long. "
                "Check the backend server and try again."
            )

        except requests.exceptions.RequestException as error:

            st.error(f"Request failed: {error}")


# --------------------------------------------------
# UPLOAD LOG FILE PAGE
# --------------------------------------------------

elif page == "Upload Log File":

    st.title("Upload Production Logs")

    st.write(
        "Upload your own production log file to investigate "
        "errors, identify patterns and retrieve historical evidence."
    )

    st.markdown(
        """
        <div class="info-card">
            <h3>Supported Files</h3>
            <p>File formats: .log and .txt</p>
            <p>Maximum file size: 5 MB</p>
            <p>Encoding: UTF-8</p>
            <p>
                Expected log format:
                YYYY-MM-DD HH:MM:SS SEVERITY message
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.write("")

    uploaded_file = st.file_uploader(
        "Choose a production log file",
        type=["log", "txt"]
    )

    include_llm_upload = st.checkbox(
        "Generate AI recommendations using Qwen",
        value=False,
        key="upload_include_llm"
    )

    if uploaded_file is not None:

        st.success(
            f"Selected file: {uploaded_file.name}"
        )

        file_content = uploaded_file.getvalue()

        st.write(
            f"File size: {len(file_content) / 1024:.2f} KB"
        )

        if len(file_content) > MAX_FILE_SIZE:

            st.error(
                "File exceeds the maximum allowed size of 5 MB."
            )

        elif len(file_content) == 0:

            st.error("The selected file is empty.")

        else:

            if st.button(
                "Analyze Uploaded Logs",
                type="primary",
                use_container_width=True
            ):

                try:

                    with st.spinner(
                        "Analyzing uploaded logs... "
                        "This may take a few minutes."
                    ):

                        files = {
                            "file": (
                                uploaded_file.name,
                                file_content,
                                uploaded_file.type or "text/plain"
                            )
                        }

                        params = {
                            "include_llm": include_llm_upload
                        }

                        response = requests.post(
                            f"{API_URL}/investigate/upload",
                            params=params,
                            files=files,
                            timeout=300
                        )

                    if response.status_code == 200:

                        result = response.json()

                        st.success(
                            f"Successfully analyzed: "
                            f"{result.get('filename', uploaded_file.name)}"
                        )

                        report = result.get(
                            "investigation_report",
                            {}
                        )

                        display_investigation_report(report)

                    else:
                        display_api_error(response)

                except requests.exceptions.ConnectionError:

                    st.error(
                        "Cannot connect to FastAPI. "
                        "Make sure the backend is running on port 8000."
                    )

                except requests.exceptions.Timeout:

                    st.error(
                        "The upload investigation took too long. "
                        "Check the backend server and try again."
                    )

                except requests.exceptions.RequestException as error:

                    st.error(f"Upload request failed: {error}")


# --------------------------------------------------
# INVESTIGATION HISTORY PAGE
# --------------------------------------------------

elif page == "Investigation History":

    st.title("Investigation History")

    st.info(
        "Investigation history storage will be implemented "
        "in a future development step."
    )
