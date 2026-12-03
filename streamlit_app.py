import asyncio
import json
import os
import time
from pathlib import Path

import inngest
import requests
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="RAG Ingest PDF", page_icon="📄", layout="centered")


# ---------------------------------------------------------------------------
# Inngest client
# ---------------------------------------------------------------------------
@st.cache_resource
def get_inngest_client() -> inngest.Inngest:
    return inngest.Inngest(app_id="rag_app", is_production=False)


# ---------------------------------------------------------------------------
# PDF ingestion
# ---------------------------------------------------------------------------
def save_uploaded_pdf(file) -> Path:
    uploads_dir = Path("uploads")
    uploads_dir.mkdir(parents=True, exist_ok=True)
    file_path = uploads_dir / file.name
    file_path.write_bytes(file.getbuffer())
    return file_path


async def send_rag_ingest_event(pdf_path: Path) -> None:
    client = get_inngest_client()
    await client.send(
        inngest.Event(
            name="rag/ingest_pdf",
            data={
                "pdf_path": str(pdf_path.resolve()),
                "source_id": pdf_path.name,
            },
        )
    )


st.title("Upload a PDF to Ingest")
uploaded = st.file_uploader("Choose a PDF", type=["pdf"], accept_multiple_files=False)

if uploaded is not None:
    # Streamlit reruns the whole script on every interaction (including "Ask"),
    # so remember which file was already ingested to avoid re-triggering it.
    upload_key = f"{uploaded.name}:{uploaded.size}"
    if st.session_state.get("ingested_key") != upload_key:
        with st.spinner("Uploading and triggering ingestion..."):
            path = save_uploaded_pdf(uploaded)
            asyncio.run(send_rag_ingest_event(path))
            time.sleep(0.3)
        st.session_state["ingested_key"] = upload_key
        st.session_state["ingested_name"] = path.name

    st.success(f"Triggered ingestion for: {st.session_state['ingested_name']}")
    st.caption("You can upload another PDF if you like.")

st.divider()
st.title("Ask a question about your PDFs")


# ---------------------------------------------------------------------------
# Querying via Inngest
# ---------------------------------------------------------------------------
async def send_rag_query_event(question: str, top_k: int) -> str:
    client = get_inngest_client()
    ids = await client.send(
        inngest.Event(
            name="rag/query_pdf_ai",
            data={"question": question, "top_k": top_k},
        )
    )
    return ids[0]


def _inngest_api_base() -> str:
    # Local dev server default; configurable via env
    return os.getenv("INNGEST_API_BASE", "http://127.0.0.1:8288/v1")


def fetch_runs(event_id: str) -> list[dict]:
    """List runs triggered by an event. This does NOT include the output."""
    resp = requests.get(f"{_inngest_api_base()}/events/{event_id}/runs", timeout=10)
    resp.raise_for_status()
    return resp.json().get("data") or []


def fetch_run_detail(run_id: str) -> dict:
    """Fetch a single run. This is where the function output lives."""
    resp = requests.get(f"{_inngest_api_base()}/runs/{run_id}", timeout=10)
    resp.raise_for_status()
    body = resp.json()
    return body.get("data", body) if isinstance(body, dict) else {}


def _normalize_output(output) -> dict:
    """Handle output arriving as a JSON string or wrapped in another key."""
    if isinstance(output, str):
        try:
            output = json.loads(output)
        except json.JSONDecodeError:
            return {"answer": output}
    if isinstance(output, dict) and "answer" not in output:
        for key in ("data", "result", "output"):
            if isinstance(output.get(key), dict):
                return output[key]
    return output if isinstance(output, dict) else {}


def wait_for_run_output(
    event_id: str, timeout_s: float = 120.0, poll_interval_s: float = 0.7
) -> dict:
    start = time.time()
    last_run = None

    while time.time() - start < timeout_s:
        runs = fetch_runs(event_id)
        if runs:
            run_id = runs[0].get("run_id")
            if run_id:
                detail = fetch_run_detail(run_id)
                last_run = detail
                status = detail.get("status")

                if status in ("Failed", "Cancelled"):
                    raise RuntimeError(f"Function run {status}")

                if status in ("Completed", "Succeeded", "Success", "Finished"):
                    output = _normalize_output(detail.get("output"))
                    if output:
                        return output
                    # Completed but output not populated yet -> keep polling
        time.sleep(poll_interval_s)

    raise TimeoutError(f"Timed out waiting for output. Last run detail: {last_run}")


# ---------------------------------------------------------------------------
# Query form
# ---------------------------------------------------------------------------
with st.form("rag_query_form"):
    question = st.text_input("Your question")
    top_k = st.number_input(
        "How many chunks to retrieve", min_value=1, max_value=20, value=5, step=1
    )
    submitted = st.form_submit_button("Ask")

if submitted and question.strip():
    with st.spinner("Sending event and generating answer..."):
        try:
            event_id = asyncio.run(send_rag_query_event(question.strip(), int(top_k)))
            output = wait_for_run_output(event_id)
            st.session_state["event_id"] = event_id
            st.session_state["answer"] = output.get("answer", "")
            st.session_state["sources"] = output.get("sources", [])
            st.session_state["raw_output"] = output
        except Exception as e:
            st.error(str(e))
            st.stop()

# Everything below only reads from session_state, so it is safe on first load
if "answer" in st.session_state:
    st.subheader("Answer")
    st.write(st.session_state["answer"] or "(No answer)")

    sources = st.session_state.get("sources", [])
    if sources:
        st.caption("Sources")
        for s in sources:
            st.write(f"- {s}")
