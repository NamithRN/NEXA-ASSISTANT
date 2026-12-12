<!--
  NEXA-ASSISTANT
  The animated GIFs below are not screen recordings — they are drawn frame by
  frame by assets/generate_animations.py and rendered by Pillow.
  Rebuild them any time with:  python assets/generate_animations.py
-->

<div align="center">

<img src="assets/nexa-hero.gif" alt="NEXA — Autonomous Python &amp; Systems Intelligence" width="880">

<br>

### One Python file. One command. Your own AI assistant.

A clean, fast, dark-mode chat app powered by **Streamlit** and **NVIDIA NIM** —
built to be read, changed, and understood in an afternoon.

<a href="#install"><b>Install</b></a> ·
<a href="#api-key"><b>API key</b></a> ·
<a href="#features"><b>Features</b></a> ·
<a href="#how-it-works"><b>How it works</b></a> ·
<a href="#troubleshooting"><b>Troubleshooting</b></a> ·
<a href="#faq"><b>FAQ</b></a>

<br><br>

![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.32%2B-FF4B4B?logo=streamlit&logoColor=white)
![NVIDIA NIM](https://img.shields.io/badge/Powered%20by-NVIDIA%20NIM-76B900?logo=nvidia&logoColor=white)
![No build step](https://img.shields.io/badge/build%20step-none-brightgreen)
![PRs welcome](https://img.shields.io/badge/PRs-welcome-ff69b4)
[![GitHub stars](https://img.shields.io/github/stars/NamithRN/NEXA-ASSISTANT?style=flat&logo=github)](https://github.com/NamithRN/NEXA-ASSISTANT/stargazers)

</div>

---

<a name="install"></a>

## ⚡ Install

**Time: about 60 seconds.** No build tools, no `npm`, no Docker, no config files.
You need three things: Python, the repo, and an NVIDIA API key.

**The whole install, in four lines:**

```bash
git clone https://github.com/NamithRN/NEXA-ASSISTANT.git
cd NEXA-ASSISTANT
pip install -r requirements.txt
streamlit run nexa.py
```

That's it. Your browser opens `http://localhost:8501` and NEXA says hello.

<div align="center">

<img src="assets/install-demo.gif" width="820" alt="An animated terminal typing the four install commands and starting NEXA on localhost:8501">

<sub>The animation above is what success looks like — commands, output and all.</sub>

</div>

### Step by step (never used a terminal? start here)

<details open>
<summary><b>0 · Open a terminal and check Python</b></summary>

<br>

| Your computer | How to open a terminal |
| :-- | :-- |
| **Windows** | Press <kbd>Win</kbd>, type `PowerShell`, press <kbd>Enter</kbd> |
| **macOS** | <kbd>Cmd</kbd> + <kbd>Space</kbd>, type `Terminal`, press <kbd>Enter</kbd> |
| **Linux** | <kbd>Ctrl</kbd> + <kbd>Alt</kbd> + <kbd>T</kbd> |

Now check your Python version:

```bash
python --version
```

You want **Python 3.9 or newer**. If you see `command not found` or
`not recognized`, try `python3 --version` instead — on macOS and Linux the
command is usually `python3`. Still nothing? Install Python from
[python.org](https://www.python.org/downloads/) (on Windows, tick
**“Add Python to PATH”** during setup).

</details>

<details open>
<summary><b>1 · Clone the repository</b></summary>

<br>

```bash
git clone https://github.com/NamithRN/NEXA-ASSISTANT.git
cd NEXA-ASSISTANT
```

No Git installed? Click **Code → Download ZIP**, unzip it, then `cd` into the
folder. Everything below still works.

**You should see:** a new folder containing `nexa.py`, `requirements.txt`,
`README.md` and `assets/`. Confirm with `ls` (macOS/Linux) or `dir` (Windows).

</details>

<details open>
<summary><b>2 · Install the two dependencies</b></summary>

<br>

```bash
pip install -r requirements.txt
```

That installs `streamlit` (the UI) and `requests` (the API calls). Nothing else.

<details>
<summary>Recommended: use a virtual environment first</summary>

<br>

A virtual environment keeps NEXA's packages separate from the rest of your
computer. Skip this if you just want to try it.

```bash
# macOS / Linux
python3 -m venv .venv
source .venv/bin/activate

# Windows PowerShell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Your prompt gains a `(.venv)` prefix. Now run `pip install -r requirements.txt`.
Next time you open a terminal, activate the environment again first.

</details>

</details>

<details open>
<summary><b>3 · Start NEXA</b></summary>

<br>

```bash
streamlit run nexa.py
```

**You should see** something like this in your terminal:

```text
  You can now view your Streamlit app in your browser.

  Local URL: http://localhost:8501
  Network URL: http://192.168.1.42:8501
```

Open **http://localhost:8501** if your browser doesn't open by itself.

To stop the app, press <kbd>Ctrl</kbd> + <kbd>C</kbd> in the terminal.

> **`streamlit: command not found`?** Use `python -m streamlit run nexa.py` —
> same app, and it works even when the `streamlit` shortcut isn't on your PATH.

</details>

<details>
<summary><b>4 · Say hello</b></summary>

<br>

Paste your API key into the sidebar (next section), then ask NEXA anything.
The first reply usually lands in a couple of seconds.

</details>

> [!TIP]
> **The animations on this page are code, not video.** Every frame is drawn by
> [`assets/generate_animations.py`](assets/generate_animations.py) with
> [Pillow](https://python-pillow.org/). Change a colour, re-run it, commit the
> new GIF. `pip install Pillow && python assets/generate_animations.py`

---

<a name="api-key"></a>

## 🔑 API key

NEXA talks to **NVIDIA NIM**, which runs open models on NVIDIA's infrastructure.
You need a free developer key:

1. Open **[build.nvidia.com](https://build.nvidia.com/)** and sign in.
2. Pick a model (NEXA defaults to `meta/llama-3.1-70b-instruct`).
3. Click **Get API Key** and copy the value (it starts with `nvapi-`).
4. Run NEXA, open the sidebar, expand **🔑 API Configuration**, paste the key.

The field starts empty — that's expected. It's a password input, so your key
shows as dots, and a toast confirms **“API Key updated!”**. You only paste it
once per session. If you forget, NEXA replies with a reminder instead of failing
silently.

<div align="center">

| 🔒 Key rule | What it means |
| :-- | :-- |
| **Entered in the UI** | The key lives in Streamlit's per-session memory (`st.session_state`) — never written to disk, never put in a cookie, never sent to the browser. |
| **Used server-side** | `nexa.py` attaches it to the request server-side when calling NVIDIA. |
| **Gone on restart** | Refresh or restart the app and you paste it again. That is the safe default. |

</div>

<details>
<summary><b>Prefer environment variables?</b> (built in)</summary>

<br>

If you don't want to paste the key every session, start NEXA with it in the
environment. `nexa.py` reads `NVIDIA_API_KEY` on startup:

```bash
# macOS / Linux
NVIDIA_API_KEY="nvapi-your-key" streamlit run nexa.py

# Windows PowerShell
$env:NVIDIA_API_KEY = "nvapi-your-key"
streamlit run nexa.py
```

Anything you type in the sidebar still overrides the environment for that
session. Nothing is ever written to disk.

</details>

---

<a name="features"></a>

## ✨ Features

<div align="center">

| 💬 Talk | 🎨 Craft | 🎛️ Control |
| :--: | :--: | :--: |
| **💬 Real chat UI**<br><sub>Avatars, history, thinking status</sub> | **⚡ Quick starters**<br><sub>Four one-click prompts when the chat is empty</sub> | **🎛️ Control panel**<br><sub>Key, stats and memory reset in the sidebar</sub> |
| **🧠 Session memory**<br><sub>The whole conversation goes with each request</sub> | **🎨 Custom brand**<br><sub>Gradient wordmark, dark theme, Inter + JetBrains Mono</sub> | **🔐 Masked key input**<br><sub>Password field, session-only, server-side calls</sub> |
| **🧹 One-click reset**<br><sub>“Clear Neural Memory” wipes the chat</sub> | **📱 Responsive**<br><sub>Works on a phone browser too</sub> | **🪶 Tiny stack**<br><sub>~240 lines, two dependencies, no build step</sub> |

</div>

**NEXA is good at:** explaining code, writing FastAPI endpoints, debugging race
conditions, designing project structures, and turning “I don't get decorators”
into “oh, that's all it is”.

---

## 💬 Your first conversation

When the chat is empty, NEXA offers four starter prompts:

| Prompt | What it exercises |
| :-- | :-- |
| *Explain async/await in Python like I'm 10* | Teaching mode |
| *Write a clean FastAPI endpoint with auth* | Code generation |
| *Debug race conditions in multi-threaded code* | Reasoning about concurrency |
| *Architect a clean microservices folder structure* | System design |

Type your own question in the box at the bottom and press <kbd>Enter</kbd>.
While the request is in flight you'll see **⚡ NEXA is thinking…**, which flips
to **Complete** when the reply lands.

```text
You    ▸ How do I read a large CSV without loading it into memory?

NEXA   ▸ Use chunked reads. `pandas.read_csv(path, chunksize=100_000)`
         yields DataFrames you can aggregate one at a time, so peak memory
         stays flat even for multi-GB files.
         …
```

---

## 🎛️ The control panel

Everything lives in the sidebar, so the chat area stays clean.

| Control | What it does |
| :-- | :-- |
| **🔑 API Configuration** | Paste or change your NVIDIA key. Applies immediately. |
| **🧬 System Stats** | Shows the model core (`NEXA-v2-Omni`), the architect, and status. |
| **🧹 Clear Neural Memory** | Resets `st.session_state.messages` to a fresh greeting. |
| **⭐ Support Developer** | Links to the author's GitHub. Stars are appreciated. |

---

<a name="how-it-works"></a>

## 🧠 How it works

NEXA is a thin, readable layer over an OpenAI-compatible chat endpoint. There is
no database, no queue, no vector store — just a browser session, a Python
function, and an HTTPS POST.

```mermaid
sequenceDiagram
    autonumber
    actor You
    participant UI as Streamlit UI
    participant NIM as NVIDIA NIM API

    You->>UI: Type a question
    UI->>UI: Append to st.session_state.messages
    UI->>NIM: POST /v1/chat/completions (Bearer key)
    NIM-->>UI: JSON: choices[0].message.content
    UI-->>You: Render the reply in the chat
```

<details>
<summary><b>What actually gets sent</b></summary>

<br>

`query_nexa()` posts to `https://integrate.api.nvidia.com/v1/chat/completions`
with a system prompt that defines NEXA's personality:

```python
payload = {
    "model": "meta/llama-3.1-70b-instruct",
    "messages": [
        {"role": "system", "content": "You are NEXA … created with love by Namith."},
        *conversation_history,
    ],
    "temperature": 0.4,
    "max_tokens": 1024,
}
```

Requests time out after 35 seconds. A non-200 response is shown in the chat as a
**⚠️ NEXA Neural Sync Interrupted** block containing the status code and raw
body — which is genuinely useful when a key is expired. Network failures surface
as **🔌 Connection error to core**.

</details>

<details>
<summary><b>Change the model</b></summary>

<br>

Edit the `"model"` value in `query_nexa()` inside `nexa.py`. Any model ID your
NVIDIA account can access works, for example a smaller, faster one for quick
edits:

```python
"model": "meta/llama-3.1-8b-instruct",
```

Restart Streamlit and ask something new.

</details>

<details>
<summary><b>Repository map</b></summary>

<br>

```text
NEXA-ASSISTANT/
├── nexa.py                      ← the entire application (~240 lines)
├── requirements.txt             ← streamlit + requests
├── README.md                    ← you are here
└── assets/
    ├── nexa-hero.gif            ← generated hero animation
    ├── install-demo.gif         ← generated install animation
    └── generate_animations.py   ← rebuilds both GIFs with Pillow
```

One file to read. That is the point.

</details>

---

<a name="troubleshooting"></a>

## 🩺 Troubleshooting

Find your symptom, apply the fix, thank the terminal.

| Symptom | Likely cause | Fix |
| :-- | :-- | :-- |
| `python: command not found`<br>`'python' is not recognized` | Python isn't installed, or not on PATH | Try `python3 --version`; on Windows reinstall Python and tick **Add Python to PATH** |
| `streamlit: command not found` | Scripts folder not on PATH | Run `python -m streamlit run nexa.py` |
| `ModuleNotFoundError: No module named 'streamlit'` | Wrong environment / deps missing | Activate your venv, then `pip install -r requirements.txt` |
| `source: command not found` | You're on Windows | Use `.venv\Scripts\Activate.ps1` |
| PowerShell blocks `Activate.ps1` | Execution policy | `Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned` |
| Port 8501 already in use | Another app owns the port | `streamlit run nexa.py --server.port 8502` |
| **401** in the chat | Key is invalid, expired or mistyped | Regenerate it at [build.nvidia.com](https://build.nvidia.com/) and paste again |
| **402 / 429** in the chat | Out of credits, or rate limited | Wait a moment, or check your NVIDIA account quota |
| **🔌 Connection error to core** | No internet, VPN, or firewall | Disconnect the VPN, retry; check that `integrate.api.nvidia.com` is reachable |
| Chat area stays blank | The app is still starting or crashed | Refresh the page and read the terminal output |
| Reply takes a long time | Large model, cold start | Normal on first request; ask a shorter question to test |

Still stuck? [Open an issue](https://github.com/NamithRN/NEXA-ASSISTANT/issues)
with the exact terminal output — it makes fixes fast.

---

## ☁️ Deploy it to the cloud

You can share NEXA without asking anyone to install Python.

1. Push your copy to GitHub.
2. Go to **[share.streamlit.io](https://share.streamlit.io/)** and sign in with GitHub.
3. Click **New app**, choose your repository and branch, and set the main file
   to **`nexa.py`**.
4. Click **Deploy**. Streamlit installs `requirements.txt` automatically.
5. Open the public URL and paste your key into the sidebar.

> [!WARNING]
> A public app means public traffic. Every visitor should paste **their own**
> key — never hard-code yours for a deployment.

---

## 🗺️ Roadmap

- [x] Chat UI with session memory
- [x] Sidebar control panel and masked key input
- [x] Quick starter prompts
- [x] Animated README generated from code
- [ ] 🎙️ Voice input and spoken replies
- [ ] 📎 File and image attachments
- [ ] 💾 Persistent conversations (SQLite)
- [ ] 🌐 Web search tool
- [ ] ⚙️ Model and temperature pickers in the sidebar
- [ ] 🔌 Plugin / tool calling support

Have a better idea? Open an issue — small, focused PRs are very welcome.

---

<a name="faq"></a>

## ❓ FAQ

<details>
<summary><b>Does this cost money?</b></summary>

<br>

The code is free. NVIDIA NIM offers developer credits; usage beyond that depends
on your NVIDIA account. NEXA itself makes no other network calls.
</details>

<details>
<summary><b>Where is my chat history stored?</b></summary>

<br>

In memory, for the current session only — `st.session_state.messages`. Nothing
is written to disk or a database. Refresh the page, or press **Clear Neural
Memory**, and the conversation is gone.
</details>

<details>
<summary><b>Why is the file called <code>nexa.py</code> and not <code>app.py</code>?</b></summary>

<br>

Because it is NEXA, and the file name is the whole program. Run it with
`streamlit run nexa.py`. Renaming it is fine as long as you pass the new name to
`streamlit run`.
</details>

<details>
<summary><b>Can I use OpenAI, Ollama, or another provider?</b></summary>

<br>

`query_nexa()` speaks the OpenAI-compatible chat format. Point the URL at another
compatible endpoint, swap the model ID, and keep the key in the sidebar. The
response parsing (`choices[0].message.content`) stays the same.
</details>

<details>
<summary><b>Does it work offline?</b></summary>

<br>

No — the model runs on NVIDIA's servers. NEXA needs internet access.
</details>

<details>
<summary><b>Can I change the look?</b></summary>

<br>

Yes. The entire theme is a CSS block near the top of `nexa.py`. Change the
palette in one place and the gradient wordmark, badge and buttons follow. The
README animations use the same colours in `assets/generate_animations.py`.
</details>

---

## 🤝 Contributing

1. Fork the repository.
2. Create a branch: `git checkout -b feature/my-idea`.
3. Make your change — keep it small and readable.
4. Commit: `git commit -m "Add my idea"`.
5. Push and open a Pull Request.

Please keep NEXA a **single file that a beginner can read end to end**. If a
feature needs more files, it probably belongs behind a toggle.

---

## 🔐 Security

- **Keys stay out of Git.** Paste yours in the sidebar or export
  `NVIDIA_API_KEY`. `nexa.py` ships with no key baked in, and nothing is written
  to disk.
- **Treat leaked keys as public.** If a key ever reaches a commit — even an old
  one that was deleted later — revoke it in your NVIDIA account and issue a new
  one. Git history keeps what you removed.
- **Check before you push.** `git diff --staged` is a two-second habit that
  catches most accidents. Add `.env` to `.gitignore` if you introduce one.
- **Report issues privately.** Found a vulnerability? Contact the author rather
  than opening a public issue with details.

---

## 📜 License

No `LICENSE` file has been added yet, so all rights are reserved by the author.
If you plan to reuse or redistribute NEXA, ask first — or open an issue
suggesting MIT, which is a friendly default for projects like this.

---

<div align="center">

### Built by Namith RN

**Developer · Music · Instruments**

<a href="https://github.com/NamithRN">
  <img src="https://img.shields.io/badge/GitHub-NamithRN-181717?style=for-the-badge&logo=github&logoColor=white" alt="GitHub — NamithRN">
</a>

<sub>Powered by Namith · Created with ❤️ · README animations generated with Pillow</sub>

<br><br>

**If NEXA saved you an afternoon, a ⭐ helps someone else find it.**

</div>
