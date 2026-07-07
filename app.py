import streamlit as st
import time
import re

st.set_page_config(
    page_title="MARS · Multi-Agent Research System",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html,body,.stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"],.main,section.main,
[data-testid="stMainBlockContainer"],
[data-testid="stAppViewBlockContainer"] {
    background:#050505!important;color:#fff!important;font-family:'Inter',sans-serif!important;
}
.block-container{padding:0 3rem 4rem!important;max-width:1080px!important;background:#050505!important;}
#MainMenu,footer,header,[data-testid="stToolbar"],[data-testid="stDecoration"],[data-testid="stStatusWidget"]{display:none!important}

p,li,label,.stMarkdown,[data-testid="stMarkdownContainer"]{color:#fff!important;}
[data-testid="stMarkdownContainer"] span{color:#fff!important;}
[data-testid="stMarkdownContainer"] span[style*="color"]{color:inherit!important;}
h1,h2,h3,h4,h5,h6{color:#fff!important;}
.stMarkdown p,.stMarkdown li,.stMarkdown span,.stMarkdown strong,.stMarkdown em{color:#e0e0e0!important;}
.stMarkdown h1,.stMarkdown h2,.stMarkdown h3{color:#fff!important;}
.stMarkdown a{color:#f97316!important;}

section[data-testid="stSidebar"],[data-testid="stSidebar"],
[data-testid="stSidebarContent"],[data-testid="stSidebarUserContent"]{
    background:#070707!important;border-right:1px solid #111!important;
}
section[data-testid="stSidebar"] *,[data-testid="stSidebar"] *{
    color:#666!important;font-family:'Inter',sans-serif!important;
}
section[data-testid="stSidebar"] [data-testid="stButton"]>button,
[data-testid="stSidebar"] [data-testid="stButton"]>button{
    background:linear-gradient(135deg,#f97316,#ea580c)!important;
    border:none!important;color:#000!important;border-radius:10px!important;
    font-size:13px!important;font-weight:700!important;width:100%!important;
    padding:.65rem 1rem!important;margin-top:4px!important;
}

[data-testid="stTextArea"] textarea{
    background:#0c0c0c!important;border:1.5px solid #1c1c1c!important;
    border-radius:14px!important;color:#fff!important;
    font-family:'Inter',sans-serif!important;font-size:15px!important;
    caret-color:#f97316!important;padding:16px 18px!important;
    transition:border-color .2s!important;
}
[data-testid="stTextArea"] textarea::placeholder{color:#2a2a2a!important;}
[data-testid="stTextArea"] textarea:focus{
    border-color:#f97316!important;
    box-shadow:0 0 0 3px rgba(249,115,22,.08)!important;outline:none!important;
}

[data-testid="stButton"]>button{
    background:linear-gradient(135deg,#f97316,#ea580c)!important;
    color:#000!important;border:none!important;border-radius:12px!important;
    font-size:15px!important;font-weight:700!important;padding:.8rem 2.5rem!important;
    cursor:pointer!important;font-family:'Inter',sans-serif!important;
    box-shadow:0 4px 24px rgba(249,115,22,.3)!important;transition:all .2s!important;
    letter-spacing:.01em!important;
}
[data-testid="stButton"]>button:hover{transform:translateY(-2px)!important;box-shadow:0 8px 32px rgba(249,115,22,.4)!important;}
[data-testid="stButton"]>button:active{transform:translateY(0)!important;}
[data-testid="stButton"]>button:disabled{background:#151515!important;color:#333!important;box-shadow:none!important;transform:none!important;}

[data-testid="stDownloadButton"]>button{
    background:transparent!important;border:1px solid #1e1e1e!important;
    color:#666!important;border-radius:10px!important;font-size:13px!important;
    font-weight:500!important;padding:.55rem 1.5rem!important;transition:all .2s!important;
}
[data-testid="stDownloadButton"]>button:hover{border-color:#f97316!important;color:#f97316!important;background:rgba(249,115,22,.05)!important;}

[data-testid="stSpinner"]>div{border-top-color:#f97316!important;}
[data-testid="stSpinner"] p,.stSpinner p{color:#555!important;}
[data-testid="stAlert"]{background:rgba(249,115,22,.06)!important;border:1px solid rgba(249,115,22,.18)!important;border-radius:12px!important;}
[data-testid="stAlert"] p{color:#fdba74!important;}
[data-testid="column"]{background:#050505!important;}

@keyframes pd{0%,100%{opacity:1;transform:scale(1);}50%{opacity:.3;transform:scale(1.5);}}
@keyframes glow-pulse{0%,100%{box-shadow:0 0 8px 2px rgba(249,115,22,.55);}50%{box-shadow:0 0 24px 8px rgba(249,115,22,.9);}}
.glow-btn{transition:box-shadow .25s,transform .2s!important;}
.glow-btn:hover{box-shadow:0 0 22px 6px rgba(249,115,22,.75)!important;transform:translateY(-2px)!important;animation:glow-pulse 1.2s ease-in-out infinite!important;}
</style>
""", unsafe_allow_html=True)

# ── SESSION STATE ────────────────────────────────────────────
DEFAULTS = {
    "running": False, "done": False, "_streamed": False,
    "error": None, "topic": "", "report": "",
    "feedback": "", "search_results": "", "scraped_content": "", "active_step": 0,
}
for k, v in DEFAULTS.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ── HELPERS ──────────────────────────────────────────────────
AGENTS = [
    ("🔍", "Search Agent", "Queries the web for live data"),
    ("📄", "Reader Agent", "Scrapes & extracts content"),
    ("✍️", "Writer Agent", "Drafts the full report"),
    ("🎯", "Critic Agent", "Reviews & scores output"),
]

def render_pipeline(active):
    tiles = ""
    for i, (icon, name, desc) in enumerate(AGENTS):
        step = i + 1
        if active > step:
            bdr, bg, dc, check = "#22c55e", "rgba(34,197,94,0.07)", "#22c55e", " ✓"
        elif active == step:
            bdr, bg, dc, check = "#f97316", "rgba(249,115,22,0.08)", "#f97316", ""
        else:
            bdr, bg, dc, check = "#0f0f0f", "#080808", "#1e1e1e", ""
        op = "1" if active >= step else "0.32"
        tiles += (
            f'<div style="flex:1;background:{bg};border:1px solid {bdr};border-radius:16px;'
            f'padding:22px 14px 18px;text-align:center;opacity:{op};transition:all .3s;">'
            f'<div style="font-size:26px;margin-bottom:10px;">{icon}</div>'
            f'<div style="font-size:13px;font-weight:700;color:#fff;letter-spacing:-.01em;">'
            f'<span style="display:inline-block;width:7px;height:7px;border-radius:50%;'
            f'background:{dc};margin-right:6px;vertical-align:middle;"></span>'
            f'{name}{check}</div>'
            f'<div style="font-size:10.5px;color:#666;margin-top:4px;">{desc}</div>'
            f'</div>'
        )
    st.markdown(f'<div style="display:flex;gap:12px;margin:10px 0 0;">{tiles}</div>', unsafe_allow_html=True)

def sec_label(text, mt="2.2rem"):
    st.markdown(
        f'<div style="display:flex;align-items:center;gap:14px;margin:{mt} 0 1rem;">'
        f'<span style="font-size:10px;font-weight:700;letter-spacing:.16em;text-transform:uppercase;'
        f'color:#f97316;white-space:nowrap;">{text}</span>'
        f'<span style="flex:1;height:1px;background:#1a1a1a;display:block;"></span></div>',
        unsafe_allow_html=True
    )

def word_stream(text, delay=0.012):
    for w in text.split(" "):
        yield w + " "
        time.sleep(delay)

def extract_urls(text):
    return list(dict.fromkeys(re.findall(r'https?://[^\s\)\]\,\"\'<>]+', text)))

def build_md(text):
    import html as hl
    lines, out, ul = text.split('\n'), [], False
    for line in lines:
        s = line.rstrip()
        if s.startswith('### '):
            if ul: out.append('</ul>'); ul = False
            out.append(f'<h3 style="color:#d0d0d0;font-size:1rem;font-weight:600;margin:.9rem 0 .3rem;">{hl.escape(s[4:])}</h3>')
        elif s.startswith('## '):
            if ul: out.append('</ul>'); ul = False
            out.append(f'<h2 style="color:#f97316;font-size:1.1rem;font-weight:700;margin:1.2rem 0 .4rem;">{hl.escape(s[3:])}</h2>')
        elif s.startswith('# '):
            if ul: out.append('</ul>'); ul = False
            out.append(f'<h1 style="color:#fff;font-size:1.45rem;font-weight:800;margin:1.3rem 0 .5rem;border-bottom:1px solid #111;padding-bottom:.45rem;">{hl.escape(s[2:])}</h1>')
        elif s.startswith('- ') or s.startswith('* '):
            if not ul: out.append('<ul style="margin:.35rem 0 .35rem 1.2rem;padding:0;">'); ul = True
            out.append(f'<li style="color:#d0d0d0;margin:.28rem 0;">{hl.escape(s[2:])}</li>')
        elif s == '---':
            if ul: out.append('</ul>'); ul = False
            out.append('<hr style="border:none;border-top:1px solid #111;margin:.9rem 0;">')
        elif s == '':
            if ul: out.append('</ul>'); ul = False
            out.append('<div style="height:.32rem;"></div>')
        else:
            if ul: out.append('</ul>'); ul = False
            out.append(f'<p style="color:#d0d0d0;margin:.38rem 0;line-height:1.8;">{hl.escape(s)}</p>')
    if ul: out.append('</ul>')
    return '\n'.join(out)

def build_download(s):
    return f"# Research Report — {s['topic']}\n\n{s['report']}\n\n---\n\n## Critic Review\n\n{s['feedback']}"

# ── SIDEBAR ──────────────────────────────────────────────────
with st.sidebar:
    step_now = st.session_state.active_step
    slabel = {0:"Idle",1:"Searching…",2:"Reading…",3:"Writing…",4:"Critiquing…",5:"Complete ✓"}.get(step_now,"Idle")
    sdot = "#22c55e" if step_now==5 else ("#f97316" if step_now>0 else "#222")

    # Logo
    st.markdown(f"""
<div style="padding:22px 4px 18px;">
  <div style="display:flex;align-items:center;gap:12px;">
    <div style="width:40px;height:40px;background:linear-gradient(135deg,#f97316,#ea580c);border-radius:12px;display:flex;align-items:center;justify-content:center;font-size:20px;flex-shrink:0;">🔬</div>
    <div>
      <div style="font-size:18px;font-weight:800;color:#f97316;letter-spacing:-.02em;line-height:1.1;">MARS</div>
      <div style="font-size:9px;color:#444;letter-spacing:.10em;text-transform:uppercase;margin-top:2px;">Multi-Agent Research System</div>
    </div>
  </div>
</div>
<div style="height:1px;background:#0f0f0f;margin-bottom:20px;"></div>
<div style="font-size:9px;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:#f97316;margin-bottom:14px;">Pipeline</div>
""", unsafe_allow_html=True)

    step_defs = [
        ("🔍","Search Agent","Queries the web for live info"),
        ("📄","Reader Agent","Scrapes top sources deeply"),
        ("✍️","Writer Agent","Drafts a structured report"),
        ("🎯","Critic Agent","Reviews and scores the report"),
    ]
    for idx, (ic, nm, ds) in enumerate(step_defs):
        s = idx + 1
        if step_now > s:   clr="#22c55e"; nc="#fff"
        elif step_now == s: clr="#f97316"; nc="#fff"
        else:               clr="#151515"; nc="#333"
        st.markdown(f"""
<div style="display:flex;align-items:flex-start;gap:11px;margin-bottom:14px;">
  <div style="width:30px;height:30px;border-radius:9px;background:{clr}18;border:1px solid {clr}35;display:flex;align-items:center;justify-content:center;font-size:14px;flex-shrink:0;margin-top:1px;">{ic}</div>
  <div>
    <div style="font-size:12.5px;font-weight:600;color:{nc};line-height:1.2;">{nm}</div>
    <div style="font-size:10px;color:#444;margin-top:2px;line-height:1.3;">{ds}</div>
  </div>
</div>""", unsafe_allow_html=True)

    st.markdown(f"""
<div style="height:1px;background:#0f0f0f;margin:14px 0 18px;"></div>
<div style="font-size:9px;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:#f97316;margin-bottom:12px;">Stack</div>
<div style="font-size:12px;line-height:2.2;color:#444;">
  <span style="color:#c4b5fd;">🤖</span> &nbsp;<span style="color:#ccc;">LLaMA 3.3 70B &middot; Groq</span><br>
  <span style="color:#86efac;">🔗</span> &nbsp;<span style="color:#ccc;">LangChain Agents</span><br>
  <span style="color:#fdba74;">🌐</span> &nbsp;<span style="color:#ccc;">Tavily Web Search</span><br>
  <span style="color:#e2e8f0;">📄</span> &nbsp;<span style="color:#ccc;">BeautifulSoup</span><br>
  <span style="color:#fbbf24;">⚡</span> &nbsp;<span style="color:#ccc;">Streamlit</span>
</div>
<div style="height:1px;background:#0f0f0f;margin:16px 0 18px;"></div>
<div style="font-size:9px;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:#f97316;margin-bottom:12px;">Status</div>
<div style="background:#0a0a0a;border:1px solid #111;border-radius:12px;padding:14px 16px;">
  <div style="display:flex;align-items:center;gap:8px;margin-bottom:12px;">
    <span style="width:8px;height:8px;border-radius:50%;background:{sdot};display:inline-block;flex-shrink:0;"></span>
    <span style="font-size:13px;font-weight:700;color:#fff;">{slabel}</span>
  </div>
  <div style="display:flex;justify-content:space-between;font-size:11.5px;padding:5px 0;border-top:1px solid #161616;">
    <span style="color:#555;">State</span><span style="color:#fff;font-weight:600;">{slabel}</span>
  </div>
  <div style="display:flex;justify-content:space-between;font-size:11.5px;padding:5px 0;border-top:1px solid #161616;">
    <span style="color:#555;">Step</span><span style="color:#fff;font-weight:600;">{min(step_now,4)} / 4</span>
  </div>
  <div style="display:flex;justify-content:space-between;font-size:11.5px;padding:5px 0;border-top:1px solid #161616;">
    <span style="color:#555;">Model</span><span style="color:#fff;font-weight:600;">LLaMA 70B</span>
  </div>
  <div style="display:flex;justify-content:space-between;font-size:11.5px;padding:5px 0;border-top:1px solid #161616;">
    <span style="color:#555;">Agents</span><span style="color:#fff;font-weight:600;">4 Active</span>
  </div>
</div>
""", unsafe_allow_html=True)

    if st.session_state.done:
        st.markdown(f"""
<div style="height:1px;background:#0f0f0f;margin:16px 0 14px;"></div>
<div style="font-size:9px;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:#f97316;margin-bottom:8px;">Last Topic</div>
<div style="background:#0a0a0a;border:1px solid rgba(249,115,22,.15);border-radius:10px;padding:10px 13px;font-size:12px;color:#e0e0e0;line-height:1.55;word-break:break-word;margin-bottom:10px;">{st.session_state.topic}</div>
""", unsafe_allow_html=True)
        if st.button("↺  New Research", use_container_width=True):
            for k, v in DEFAULTS.items():
                st.session_state[k] = v
            st.rerun()

    st.markdown("""
<div style="height:1px;background:#161616;margin:18px 0 10px;"></div>
<div style="font-size:11px;color:#333;text-align:center;line-height:1.9;">
  Built by <span style="color:#f97316;font-weight:700;">Gaurav Raipurkar</span><br>&copy; 2026 MARS
</div>
""", unsafe_allow_html=True)

# ── TOP NAV ──────────────────────────────────────────────────
st.markdown("""
<div style="display:flex;align-items:center;justify-content:space-between;padding:20px 0 0;border-bottom:1px solid #080808;margin-bottom:0;">
  <div style="display:flex;align-items:center;gap:12px;">
    <span style="font-size:13px;font-weight:800;color:#f97316;letter-spacing:-.01em;">MARS</span>
    <span style="width:1px;height:16px;background:#141414;display:inline-block;"></span>
    <span style="font-size:12px;color:#555;font-weight:400;">Multi-Agent Research System</span>
  </div>
  <div style="display:flex;align-items:center;gap:6px;">
    <span style="width:7px;height:7px;border-radius:50%;background:#22c55e;display:inline-block;animation:pd 2s infinite;"></span>
    <span style="font-size:11px;color:#555;font-weight:500;">Live</span>
  </div>
</div>
""", unsafe_allow_html=True)

# ── HERO ─────────────────────────────────────────────────────
st.markdown("""
<div style="padding:54px 0 44px;">
  <div style="display:inline-flex;align-items:center;gap:8px;background:#111;border:1px solid #222;border-radius:100px;padding:7px 20px;font-size:11px;font-weight:700;color:#f97316;letter-spacing:.10em;text-transform:uppercase;margin-bottom:28px;">
    <span style="width:7px;height:7px;border-radius:50%;background:#f97316;display:inline-block;animation:pd 2s infinite;flex-shrink:0;"></span>
    AI-POWERED &nbsp;&middot;&nbsp; 4-AGENT PIPELINE
  </div>
  <div style="font-size:3.8rem;font-weight:800;line-height:1.1;letter-spacing:-.04em;margin-bottom:2px;">
    <span style="color:#f97316;">Multi-Agent AI Research</span>
  </div>
  <div style="font-size:3.8rem;font-weight:800;line-height:1.1;letter-spacing:-.04em;margin-bottom:24px;">
    <span style="color:#f97316;">System</span>
  </div>
  <p style="font-size:1.05rem;color:#888;line-height:1.8;max-width:560px;font-weight:400;margin:0 0 36px;">
    Enter any topic. Four specialized AI agents search the web, scrape sources, draft a structured report, and critique it &mdash; fully automated.
  </p>
  <div style="display:flex;gap:0;align-items:stretch;background:#0a0a0a;border:1px solid #1a1a1a;border-radius:14px;padding:20px 28px;max-width:480px;">
    <div style="text-align:center;flex:1;">
      <div style="font-size:24px;font-weight:800;color:#f97316;letter-spacing:-.02em;">4</div>
      <div style="font-size:9px;color:#555;text-transform:uppercase;letter-spacing:.10em;margin-top:3px;font-weight:600;">AI Agents</div>
    </div>
    <div style="width:1px;background:#1a1a1a;margin:0 20px;"></div>
    <div style="text-align:center;flex:1;">
      <div style="font-size:24px;font-weight:800;color:#f97316;letter-spacing:-.02em;">70B</div>
      <div style="font-size:9px;color:#555;text-transform:uppercase;letter-spacing:.10em;margin-top:3px;font-weight:600;">Parameters</div>
    </div>
    <div style="width:1px;background:#1a1a1a;margin:0 20px;"></div>
    <div style="text-align:center;flex:1;">
      <div style="font-size:24px;font-weight:800;color:#f97316;letter-spacing:-.02em;">Live</div>
      <div style="font-size:9px;color:#555;text-transform:uppercase;letter-spacing:.10em;margin-top:3px;font-weight:600;">Web Search</div>
    </div>
    <div style="width:1px;background:#1a1a1a;margin:0 20px;"></div>
    <div style="text-align:center;flex:1;">
      <div style="font-size:24px;font-weight:800;color:#f97316;letter-spacing:-.02em;">Free</div>
      <div style="font-size:9px;color:#555;text-transform:uppercase;letter-spacing:.10em;margin-top:3px;font-weight:600;">To Use</div>
    </div>
  </div>
</div>
""", unsafe_allow_html=True)

# ── INPUT ────────────────────────────────────────────────────
st.markdown('<div style="background:#080808;border:1px solid #0f0f0f;border-radius:20px;padding:26px 26px 22px;margin-bottom:24px;">', unsafe_allow_html=True)
st.markdown('<div style="font-size:13px;font-weight:600;color:#fff;margin-bottom:12px;letter-spacing:-.01em;">🔎 &nbsp;What do you want to research?</div>', unsafe_allow_html=True)

topic_input = st.text_area(
    "topic", label_visibility="collapsed",
    placeholder="e.g.  Latest breakthroughs in quantum computing 2025, impact of AI on healthcare, future of renewable energy …",
    height=105, key="topic_box",
)
c1, c2 = st.columns([1.6, 5])
with c1:
    run_btn = st.button("🔬  Start Research", use_container_width=True, disabled=st.session_state.running)
with c2:
    st.markdown('<div style="padding-top:11px;font-size:11px;color:#444;">&#9889; Takes ~60 seconds</div>', unsafe_allow_html=True)

st.markdown('</div>', unsafe_allow_html=True)

# ── PIPELINE ─────────────────────────────────────────────────
sec_label("Agent Pipeline", mt="0.5rem")
pipeline_ph = st.empty()
with pipeline_ph:
    render_pipeline(st.session_state.active_step)

# ── RUN ──────────────────────────────────────────────────────
if run_btn and topic_input.strip():
    for k, v in DEFAULTS.items():
        st.session_state[k] = v
    st.session_state.running = True
    st.session_state.topic = topic_input.strip()
    try:
        from agents import build_search_agent, build_reader_agent, writer_chain, critic_chain
        topic = st.session_state.topic
        state = {}

        st.session_state.active_step = 1
        pipeline_ph.empty()
        with pipeline_ph: render_pipeline(1)
        with st.spinner("🔍  Search Agent querying the web…"):
            sa = build_search_agent()
            sr = sa.invoke({"messages": [("user", f"Find recent, reliable and detailed information about: {topic}")]})
            state["search_results"] = sr["messages"][-1].content
            st.session_state.search_results = state["search_results"]

        st.session_state.active_step = 2
        pipeline_ph.empty()
        with pipeline_ph: render_pipeline(2)
        with st.spinner("📄  Reader Agent scraping sources…"):
            ra = build_reader_agent()
            rr = ra.invoke({"messages": [("user",
                f"Based on the following search results about '{topic}', "
                f"pick the most relevant URL and scrape it for deeper content.\n\n"
                f"Search Results:\n{state['search_results'][:800]}")]})
            state["scraped_content"] = rr["messages"][-1].content
            st.session_state.scraped_content = state["scraped_content"]

        st.session_state.active_step = 3
        pipeline_ph.empty()
        with pipeline_ph: render_pipeline(3)
        with st.spinner("✍️  Writer Agent drafting report…"):
            combined = f"SEARCH RESULTS:\n{state['search_results']}\n\nDETAILED SCRAPED CONTENT:\n{state['scraped_content']}"
            state["report"] = writer_chain.invoke({"topic": topic, "research": combined})
            st.session_state.report = state["report"]

        st.session_state.active_step = 4
        pipeline_ph.empty()
        with pipeline_ph: render_pipeline(4)
        with st.spinner("🎯  Critic Agent reviewing…"):
            state["feedback"] = critic_chain.invoke({"report": state["report"]})
            st.session_state.feedback = state["feedback"]

        st.session_state.active_step = 5
        st.session_state.done = True
        st.session_state.running = False

    except ImportError as e:
        st.session_state.error = f"Import error — ensure agents.py is in the same folder.\n{e}"
        st.session_state.running = False
    except Exception as e:
        st.session_state.error = str(e)
        st.session_state.running = False

elif run_btn and not topic_input.strip():
    st.warning("Please enter a research topic first.")

if st.session_state.error:
    st.markdown(
        f'<div style="background:rgba(239,68,68,.06);border:1px solid rgba(239,68,68,.18);'
        f'border-left:3px solid #ef4444;border-radius:12px;padding:16px 20px;margin-top:1rem;">'
        f'<div style="color:#f87171;font-weight:700;margin-bottom:6px;font-size:13px;">Pipeline Error</div>'
        f'<div style="color:#fca5a5;font-size:13px;line-height:1.6;">{st.session_state.error}</div></div>',
        unsafe_allow_html=True
    )

# ── RESULTS ──────────────────────────────────────────────────
if st.session_state.done:
    pipeline_ph.empty()
    with pipeline_ph: render_pipeline(5)

    st.markdown(
        '<div style="background:rgba(34,197,94,.05);border:1px solid rgba(34,197,94,.15);'
        'border-left:3px solid #22c55e;border-radius:12px;padding:13px 20px;font-size:13px;'
        'font-weight:600;color:#4ade80;margin:1.8rem 0 .5rem;display:flex;align-items:center;gap:10px;">'
        '<span style="font-size:15px;">&#10003;</span>'
        '<span>All 4 agents finished &mdash; research complete</span></div>',
        unsafe_allow_html=True
    )

    sec_label("Research Report")
    rph = st.empty()
    BOX = ("background:#070707;border:1px solid #0f0f0f;border-left:3px solid #f97316;"
           "border-radius:16px;padding:2.2rem 2.4rem;font-size:14.5px;line-height:1.95;"
           "font-family:'Inter',sans-serif;")
    if not st.session_state._streamed:
        streamed = ""
        for chunk in word_stream(st.session_state.report, delay=0.012):
            streamed += chunk
            rph.markdown(f'<div style="{BOX}">{build_md(streamed)}</div>', unsafe_allow_html=True)
        st.session_state["_streamed"] = True
    else:
        rph.markdown(f'<div style="{BOX}">{build_md(st.session_state.report)}</div>', unsafe_allow_html=True)

    sec_label("Critic Review")
    CBOX = ("background:#070707;border:1px solid #0f0f0f;border-left:3px solid #7c3aed;"
            "border-radius:16px;padding:1.9rem 2.4rem;font-size:14px;line-height:1.9;"
            "font-family:'Inter',sans-serif;")
    st.markdown(f'<div style="{CBOX}">{build_md(st.session_state.feedback)}</div>', unsafe_allow_html=True)

    urls = extract_urls(st.session_state.search_results + " " + st.session_state.report)
    if urls:
        sec_label("Sources")
        chips = "".join(
            f'<a href="{u}" target="_blank" style="display:inline-flex;align-items:center;gap:5px;'
            f'background:#0a0a0a;border:1px solid #222;border-radius:8px;padding:6px 12px;'
            f'font-size:11px;font-family:monospace;color:#888;margin:3px 5px 3px 0;'
            f'text-decoration:none;max-width:100%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">'
            f'<span style="color:#f97316;font-size:11px;">&#8599;</span>'
            f'{u[:70]}{"…" if len(u)>70 else ""}</a>'
            for u in urls
        )
        st.markdown(f'<div style="line-height:2.6;">{chips}</div>', unsafe_allow_html=True)

    st.markdown('<div style="height:1px;background:#080808;margin:2.2rem 0;"></div>', unsafe_allow_html=True)
    dc, _ = st.columns([1.6, 4])
    with dc:
        st.download_button(
            "⬇  Download Report (.md)",
            data=build_download(st.session_state).encode("utf-8"),
            file_name=f"MARS_{st.session_state.topic[:30].replace(' ','_')}.md",
            mime="text/markdown",
        )

# ── FOOTER ───────────────────────────────────────────────────
st.markdown("""
<div style="margin-top:90px;margin-bottom:32px;">
<div style="height:1px;background:linear-gradient(90deg,transparent,#1a1a1a,transparent);margin-bottom:52px;"></div>
<div style="background:#080808;border:1px solid #111;border-radius:24px;padding:50px 40px;text-align:center;">

<div style="display:flex;align-items:center;justify-content:center;gap:14px;margin-bottom:10px;">
<div style="width:50px;height:50px;background:linear-gradient(135deg,#f97316,#ea580c);border-radius:14px;display:flex;align-items:center;justify-content:center;font-size:26px;flex-shrink:0;">&#x1F52C;</div>
<div style="font-size:22px;font-weight:800;color:#ffffff;letter-spacing:-.03em;font-family:'Inter',sans-serif;">Multi-Agent AI Research System</div>
</div>

<p style="color:#888;font-size:14px;margin:0 0 32px;letter-spacing:.01em;font-family:'Inter',sans-serif;">LangChain-Based Multi-Agent Research Automation Platform</p>

<div style="display:flex;justify-content:center;gap:10px;flex-wrap:wrap;margin-bottom:30px;">
<span style="background:#1d4ed8;border-radius:50px;padding:9px 22px;color:#fff;font-weight:700;font-size:13px;font-family:'Inter',sans-serif;">&#x1F9E0; Groq</span>
<span style="background:#0f766e;border-radius:50px;padding:9px 22px;color:#fff;font-weight:700;font-size:13px;font-family:'Inter',sans-serif;">&#x1F517; LangChain</span>
<span style="background:#f97316;border-radius:50px;padding:9px 22px;color:#fff;font-weight:700;font-size:13px;font-family:'Inter',sans-serif;">&#x1F310; Tavily</span>
<span style="background:#7c3aed;border-radius:50px;padding:9px 22px;color:#fff;font-weight:700;font-size:13px;font-family:'Inter',sans-serif;">&#x1F916; LLaMA 3.3 70B</span>
<span style="background:#be123c;border-radius:50px;padding:9px 22px;color:#fff;font-weight:700;font-size:13px;font-family:'Inter',sans-serif;">&#x1F40D; Python</span>
</div>

<div style="height:1px;background:#111;margin:0 auto 28px;max-width:400px;"></div>

<div style="display:flex;justify-content:center;gap:14px;flex-wrap:wrap;margin-bottom:30px;">
<a href="https://github.com/Gaurav2025G" target="_blank" class="glow-btn" style="display:inline-flex;align-items:center;gap:8px;text-decoration:none;background:#000;border:2px solid #f97316;padding:11px 28px;border-radius:50px;color:#f97316;font-weight:700;font-size:13px;font-family:'Inter',sans-serif;letter-spacing:.01em;">&#x1F419; &nbsp;GitHub</a>
<a href="https://www.linkedin.com/in/gaurav-raipurkardataanalyst/" target="_blank" class="glow-btn" style="display:inline-flex;align-items:center;gap:8px;text-decoration:none;background:#000;border:2px solid #f97316;padding:11px 28px;border-radius:50px;color:#f97316;font-weight:700;font-size:13px;font-family:'Inter',sans-serif;letter-spacing:.01em;">&#x1F4BC; &nbsp;LinkedIn</a>
</div>

<p style="color:#666;font-size:14px;line-height:2.2;margin:0;font-family:'Inter',sans-serif;">
&copy; 2026 Multi-Agent AI Research System by <strong style="color:#f97316;">Gaurav Raipurkar</strong>
<br>
Built with &#x2764; using &nbsp;LangChain &nbsp;&middot;&nbsp; Groq &nbsp;&middot;&nbsp; Tavily &nbsp;&middot;&nbsp; Streamlit
</p>

</div>
</div>
""", unsafe_allow_html=True)