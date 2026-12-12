import os

import streamlit as st
import requests
import json
import time

# ==========================================
# CONFIGURATION & PAGE SETUP
# ==========================================
DEFAULT_API_KEY = os.getenv("NVIDIA_API_KEY", "")  # paste your key in the sidebar, or set this env var
DEV_GITHUB = "https://github.com/NamithRN"

st.set_page_config(
    page_title="NEXA • Powered by Namith",
    page_icon="🧠",
    layout="centered",
    initial_sidebar_state="expanded",
)

# ==========================================
# CYBER-NEURAL CSS STYLING
# ==========================================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;600&display=swap');

    html, body, [data-testid="stAppViewContainer"] {
        background-color: #0B0F19;
        color: #F3F4F6;
        font-family: 'Inter', sans-serif;
    }

    [data-testid="stSidebar"] {
        background-color: #111827;
        border-right: 1px solid rgba(255, 255, 255, 0.08);
    }

    .nexa-header {
        text-align: center;
        padding: 1.5rem 0 0.5rem 0;
    }
    .nexa-title {
        font-size: 2.3rem;
        font-weight: 700;
        letter-spacing: -0.04em;
        background: linear-gradient(135deg, #60A5FA 0%, #A78BFA 50%, #F472B6 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.2rem;
    }
    .nexa-tagline {
        font-size: 0.9rem;
        color: #9CA3AF;
        margin-bottom: 1.5rem;
    }
    .love-badge {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 999px;
        background: rgba(167, 139, 250, 0.12);
        border: 1px solid rgba(167, 139, 250, 0.3);
        font-size: 0.8rem;
        color: #DDD6FE;
        margin-bottom: 2rem;
    }

    .prompt-chip {
        background: rgba(255, 255, 255, 0.04);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 10px;
        padding: 0.75rem 1rem;
        font-size: 0.88rem;
        color: #E5E7EB;
        transition: all 0.2s ease;
        margin-bottom: 0.5rem;
    }
    .prompt-chip:hover {
        border-color: #818CF8;
        background: rgba(129, 140, 248, 0.08);
        transform: translateY(-1px);
    }

    .dev-footer {
        position: fixed;
        bottom: 0;
        width: 100%;
        padding: 1rem;
        font-size: 0.8rem;
        color: #9CA3AF;
        text-align: center;
        background: linear-gradient(180deg, transparent, #111827);
    }
    a.dev-link {
        color: #93C5FD;
        text-decoration: none;
        font-weight: 600;
    }
    a.dev-link:hover {
        text-decoration: underline;
    }
</style>
""", unsafe_allow_html=True)

# ==========================================
# SESSION STATE INIT
# ==========================================
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "Hello. I am **NEXA**, engineered by Namith. What problem shall we solve today?"}
    ]

if "api_key" not in st.session_state:
    st.session_state.api_key = DEFAULT_API_KEY

# ==========================================
# SIDEBAR
# ==========================================
with st.sidebar:
    st.markdown("### 🎛️ NEXA Control Panel")
    
    with st.expander("🔑 API Configuration"):
        user_key = st.text_input("Nvidia/Custom API Key", value=st.session_state.api_key, type="password", placeholder="nvapi-...")
        if user_key != st.session_state.api_key:
            st.session_state.api_key = user_key
            st.toast("API Key updated!", icon="⚡")

    st.markdown("---")
    st.markdown("### 🧬 System Stats")
    st.metric(label="Model Core", value="NEXA-v2-Omni")
    st.metric(label="Architect", value="Namith")
    st.metric(label="Status", value="Online 🟢")

    st.markdown("---")
    if st.button("🧹 Clear Neural Memory", use_container_width=True):
        st.session_state.messages = [
            {"role": "assistant", "content": "Memory wiped. Fresh session initialized by Namith."}
        ]
        st.rerun()

    st.markdown("---")
    st.markdown(
        f"""
        <div style='text-align: center; padding-top: 1rem;'>
            <p style='color: #9CA3AF; font-size: 0.85rem;'>Created with ❤️ by <b>Namith</b></p>
            <a href='{DEV_GITHUB}' target='_blank' style='display:inline-block; padding: 0.5rem 1rem; background: #1F2937; border: 1px solid #374151; border-radius: 8px; color: #F3F4F6; text-decoration: none; font-size: 0.85rem; font-weight: 500;'>
                ⭐ Support Developer on GitHub
            </a>
        </div>
        """,
        unsafe_allow_html=True
    )

# ==========================================
# MAIN INTERFACE HEADER
# ==========================================
st.markdown("""
<div class="nexa-header">
    <div class="nexa-title">NEXA</div>
    <div class="nexa-tagline">Autonomous Python & Systems Intelligence</div>
    <div class="love-badge">✨ Powered by Namith • Built with Love</div>
</div>
""", unsafe_allow_html=True)

# ==========================================
# QUICK STARTERS
# ==========================================
if len(st.session_state.messages) <= 1:
    cols = st.columns(2)
    starters = [
        "Explain async/await in Python like I'm 10",
        "Write a clean FastAPI endpoint with auth",
        "Debug race conditions in multi-threaded code",
        "Architect a clean microservices folder structure"
    ]
    for i, text in enumerate(starters):
        with cols[i % 2]:
            if st.button(text, key=f"starter_{i}", use_container_width=True):
                st.session_state.messages.append({"role": "user", "content": text})
                st.rerun()

# ==========================================
# RENDER CHAT HISTORY
# ==========================================
for msg in st.session_state.messages:
    avatar = "🧠" if msg["role"] == "assistant" else "👤"
    with st.chat_message(msg["role"], avatar=avatar):
        st.markdown(msg["content"])

# ==========================================
# API CALL HANDLER
# ==========================================
def query_nexa(messages_history):
    """Fallback-safe API connector supporting OpenAI-compatible endpoints"""
    if not st.session_state.api_key:
        return (
            "🔑 **NEXA needs an API key first.** Open **🔑 API Configuration** in the "
            "sidebar and paste your NVIDIA key (it starts with `nvapi-`).\n\n"
            "Get one free at [build.nvidia.com](https://build.nvidia.com/) — "
            "then ask again."
        )

    headers = {
        "Authorization": f"Bearer {st.session_state.api_key}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": "meta/llama-3.1-70b-instruct",  # common high-speed default; switchable
        "messages": [
            {"role": "system", "content": "You are NEXA, a razor-sharp, helpful AI assistant created with love by Namith. Be concise, technical yet accessible, and clean."}
        ] + messages_history,
        "temperature": 0.4,
        "max_tokens": 1024
    }

    try:
        response = requests.post(
            "https://integrate.api.nvidia.com/v1/chat/completions",
            headers=headers,
            json=payload,
            timeout=35
        )
        if response.status_code == 200:
            return response.json()["choices"][0]["message"]["content"]
        else:
            return f"⚠️ **NEXA Neural Sync Interrupted** (Status `{response.status_code}`)\n```json\n{response.text}\n```"
    except Exception as e:
        return f"🔌 Connection error to core: `{str(e)}`"

# ==========================================
# CHAT INPUT
# ==========================================
prompt = st.chat_input("Ask NEXA anything... (Shift+Enter for newline)")

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user", avatar="👤"):
        st.markdown(prompt)

    with st.chat_message("assistant", avatar="🧠"):
        with st.status("⚡ NEXA is thinking...", expanded=False) as status:
            reply = query_nexa(st.session_state.messages)
            status.update(label="Complete", state="complete", expanded=False)
        st.markdown(reply)

    st.session_state.messages.append({"role": "assistant", "content": reply})
