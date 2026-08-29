"""Quick, self-service file drop: upload a file, get a one-time code,
share the code, the other side downloads once and the file is gone.

Files live only in server memory (never written to disk) and expire
automatically. This is meant for quick, low-stakes transfers between
your own devices or with people you trust with the code. It is not a
vault for long-term or highly sensitive storage.
"""

import io
import secrets
import string
import threading
import zipfile
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

import streamlit as st

MAX_FILE_SIZE_BYTES = 100 * 1024 * 1024  # 100 MB, mirrors .streamlit/config.toml
EXPIRY = timedelta(minutes=30)
MAX_PENDING_ENTRIES = 10  # bounds memory use since the app is publicly reachable
CODE_LENGTH = 8
CODE_ALPHABET = "".join(
    c for c in string.ascii_uppercase + string.digits if c not in "0O1IL"
)


@dataclass
class Entry:
    filename: str
    data: bytes
    expires_at: datetime


@st.cache_resource
def get_store() -> tuple[dict[str, Entry], threading.Lock]:
    """Process-wide pending-file store, shared across every visitor's session."""
    return {}, threading.Lock()


def _purge_expired(store: dict[str, Entry]) -> None:
    now = datetime.now(timezone.utc)
    for code in [c for c, e in store.items() if e.expires_at <= now]:
        del store[code]


def generate_code(store: dict[str, Entry]) -> str:
    while True:
        code = "".join(secrets.choice(CODE_ALPHABET) for _ in range(CODE_LENGTH))
        if code not in store:
            return code


def take_entry(code: str) -> Entry | None:
    """Validate a code and atomically remove the entry so it can't be reused."""
    store, lock = get_store()
    code = code.strip().upper()
    with lock:
        _purge_expired(store)
        entry = store.get(code)
        if entry is None:
            return None
        del store[code]
        return entry


st.set_page_config(page_title="File drop", page_icon=":material/upload_file:")
st.title("File drop", anchor=False)
st.caption(
    "Self-service, one-time file transfer. Nothing is written to disk; "
    f"unclaimed files expire after {int(EXPIRY.total_seconds() // 60)} minutes."
)

upload_tab, download_tab = st.tabs(["Upload", "Download"])

with upload_tab:
    with st.form("upload_form", clear_on_submit=True, border=False):
        uploaded = st.file_uploader(
            "Choose file(s), or a zipped folder",
            accept_multiple_files=True,
        )
        st.caption(
            "Browsers can't upload a folder directly. Zip it first, or select "
            "multiple files here and they'll be bundled into one zip for you."
        )
        submitted = st.form_submit_button("Get a share code", width="content")

    if submitted:
        total_size = sum(f.size for f in uploaded) if uploaded else 0
        if not uploaded:
            st.error("Choose at least one file first.")
        elif total_size > MAX_FILE_SIZE_BYTES:
            st.error(f"Total size is too large. Limit is {MAX_FILE_SIZE_BYTES // (1024 * 1024)} MB.")
        else:
            if len(uploaded) == 1:
                filename, data = uploaded[0].name, uploaded[0].getvalue()
            else:
                buffer = io.BytesIO()
                with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as zf:
                    for f in uploaded:
                        zf.writestr(f.name, f.getvalue())
                filename, data = "shared_files.zip", buffer.getvalue()

            store, lock = get_store()
            with lock:
                _purge_expired(store)
                if len(store) >= MAX_PENDING_ENTRIES:
                    st.error("Too many files waiting for pickup right now. Try again shortly.")
                else:
                    code = generate_code(store)
                    store[code] = Entry(
                        filename=filename,
                        data=data,
                        expires_at=datetime.now(timezone.utc) + EXPIRY,
                    )
                    st.success("File staged. Share this code, it's shown only once:")
                    st.code(code, language=None)
                    st.caption(
                        "The file is deleted as soon as someone redeems this code, "
                        "or automatically after 30 minutes if nobody does."
                    )

with download_tab:
    if "retrieved" not in st.session_state:
        st.session_state.retrieved = None

    code_input = st.text_input("Enter the share code", max_chars=CODE_LENGTH)
    if st.button("Fetch file", width="content"):
        entry = take_entry(code_input) if code_input else None
        if entry is None:
            st.error("That code is invalid, already used, or expired.")
            st.session_state.retrieved = None
        else:
            st.session_state.retrieved = entry

    if st.session_state.retrieved:
        entry = st.session_state.retrieved
        st.success(f"Ready: {entry.filename}")
        st.download_button(
            "Download",
            data=entry.data,
            file_name=entry.filename,
            width="content",
        )
