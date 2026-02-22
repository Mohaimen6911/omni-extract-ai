import json
import requests
import streamlit as st

# ----------------------------
# Page config
# ----------------------------
st.set_page_config(
    page_title="Omni Extract AI",
    page_icon="📄",
    layout="wide"
)

# ----------------------------
# Helpers
# ----------------------------
def call_extract_api(file_obj, document_type: str, api_url: str):
    files = {
        "file": (file_obj.name, file_obj.getvalue(), file_obj.type)
    }
    data = {
        "document_type": document_type
    }

    response = requests.post(api_url, files=files, data=data, timeout=120)
    return response


# ----------------------------
# Sidebar
# ----------------------------
st.sidebar.title("⚙️ Settings")
backend_url = st.sidebar.text_input(
    "FastAPI endpoint",
    value="http://127.0.0.1:8000/api/extract"
)

document_type = st.sidebar.selectbox(
    "Extraction mode",
    options=[
        "raw",
        "resume",       # OpenAI mode (needs billing/quota)
        "resume_free",  # we'll wire this next
        "id_card_free"  # we'll wire this next
    ],
    index=0,
    help="Use 'raw' for OCR/text output. Other modes return structured data."
)

st.sidebar.markdown("---")
st.sidebar.info(
    "Make sure your FastAPI server is running before using this UI.\n\n"
    "Example:\n`python -m uvicorn app.main:app --port 8000`"
)

# ----------------------------
# Main header
# ----------------------------
st.title("📄 Omni Extract AI")
st.caption("Upload PDFs or images and extract text / structured data")

col1, col2 = st.columns([1.2, 1])

with col1:
    uploaded_file = st.file_uploader(
        "Upload a PDF or image",
        type=["pdf", "png", "jpg", "jpeg"]
    )

    if uploaded_file:
        st.success(f"Loaded: {uploaded_file.name} ({uploaded_file.type})")

    run_btn = st.button("🚀 Extract", use_container_width=True)

with col2:
    st.subheader("How to use")
    st.markdown(
        """
        1. Upload a PDF or image  
        2. Choose extraction mode in the sidebar  
        3. Click **Extract**  
        4. Review results below
        """
    )

# ----------------------------
# Results area
# ----------------------------
st.markdown("---")
st.subheader("Results")

if run_btn:
    if not uploaded_file:
        st.warning("Please upload a file first.")
    else:
        with st.spinner("Extracting..."):
            try:
                response = call_extract_api(uploaded_file, document_type, backend_url)

                st.write(f"**Status Code:** {response.status_code}")

                # Try parse JSON
                try:
                    result = response.json()
                except Exception:
                    st.error("Backend did not return valid JSON.")
                    st.code(response.text)
                    st.stop()

                if response.status_code != 200:
                    st.error("Extraction failed")
                    st.json(result)
                    st.stop()

                # Metadata
                meta_cols = st.columns(4)
                meta_cols[0].metric("Filename", result.get("filename", "-"))
                meta_cols[1].metric("Type", result.get("content_type", "-"))
                meta_cols[2].metric("Method", result.get("extraction_method", "-"))
                meta_cols[3].metric("Size (bytes)", str(result.get("size_bytes", "-")))

                st.success(result.get("message", "Done"))

                # Structured data if exists
                if "structured_data" in result and result["structured_data"] is not None:
                    st.markdown("### 🧠 Structured Data")
                    st.json(result["structured_data"])

                # Text preview if exists
                if "extracted_text_preview" in result and result["extracted_text_preview"]:
                    st.markdown("### 👀 Extracted Text Preview")
                    st.text_area(
                        "Preview",
                        value=result["extracted_text_preview"],
                        height=250
                    )

                # Raw extracted text if exists
                if "extracted_text" in result and result["extracted_text"]:
                    st.markdown("### 📝 Extracted Text")
                    st.text_area(
                        "Raw Text",
                        value=result["extracted_text"],
                        height=350
                    )

                # Full JSON response
                with st.expander("Show full JSON response"):
                    st.json(result)

            except requests.exceptions.ConnectionError:
                st.error("Could not connect to FastAPI server. Make sure it is running.")
            except requests.exceptions.Timeout:
                st.error("Request timed out. Try a smaller file or increase backend timeout.")
            except Exception as e:
                st.error(f"Unexpected error: {e}")

# ----------------------------
# Footer
# ----------------------------
st.markdown("---")
st.caption("Built with FastAPI + OCR + Streamlit")