import streamlit as st
import asyncio
from membit import AsyncMembitClient
import os
import pandas as pd
import time

# --- 1. SETUP & CONFIGURATION ---
st.set_page_config(
    page_title="AirScout Pro",
    page_icon="🐰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- 2. ADVANCED CSS (BRAND THEME MATCHING BUNNY LOGO) ---
advanced_css = """
<style>
    :root {
        --primary-color: #8B8CFF;      /* Bunny purple */
        --primary-soft: rgba(139, 140, 255, 0.16);
        --accent-color: #5F6CFF;       /* Ground purple */
        --accent-soft: rgba(95, 108, 255, 0.20);
        --bg-dark: #050816;            /* Deep navy background */
        --bg-elevated: rgba(12, 16, 46, 0.92);
        --card-bg: rgba(18, 22, 64, 0.92);
        --text-color: #EEF0FF;
        --text-muted: #9EA3C9;
        --border-subtle: rgba(255, 255, 255, 0.06);
        --radius-lg: 18px;
        --radius-md: 12px;
    }

    /* Global App Background */
    .stApp {
        background: radial-gradient(circle at 0% 0%, rgba(139, 140, 255, 0.16), transparent 55%),
                    radial-gradient(circle at 100% 100%, rgba(95, 108, 255, 0.14), transparent 55%),
                    var(--bg-dark);
        color: var(--text-color);
        font-family: "Inter", system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    }

    /* Sidebar */
    [data-testid="stSidebar"] > div:first-child {
        background: linear-gradient(180deg, rgba(9, 11, 34, 0.98), rgba(6, 7, 24, 0.98));
        border-right: 1px solid var(--border-subtle);
    }

    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3 {
        color: var(--text-color);
    }

    /* Typography */
    h1, h2, h3 {
        font-weight: 700;
        color: var(--text-color) !important;
        letter-spacing: 0.02em;
    }
    p, span, label, .stMarkdown {
        color: var(--text-muted);
        font-size: 0.94rem;
    }

    /* App header / hero */
    .app-header {
        padding: 0.75rem 1.1rem 1.25rem 1.1rem;
        margin-bottom: 0.75rem;
        border-radius: var(--radius-lg);
        background: linear-gradient(135deg, rgba(139, 140, 255, 0.26), rgba(5, 8, 22, 0.95));
        border: 1px solid rgba(139, 140, 255, 0.45);
        box-shadow: 0 18px 50px rgba(0, 0, 0, 0.55);
    }
    .app-header-title {
        display: flex;
        align-items: center;
        gap: 0.6rem;
    }
    .app-header-pill {
        padding: 0.15rem 0.6rem;
        border-radius: 999px;
        border: 1px solid rgba(5, 8, 22, 0.45);
        background: rgba(5, 8, 22, 0.35);
        font-size: 0.74rem;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        color: var(--text-color);
    }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        padding: 0.4rem 0.1rem;
    }
    .stTabs [data-baseweb="tab"] {
        height: 44px;
        white-space: nowrap;
        background-color: rgba(10, 12, 32, 0.8);
        border-radius: 999px;
        padding-inline: 1.2rem;
        color: var(--text-muted);
        font-weight: 600;
        border: 1px solid transparent;
        transition: all 0.18s ease-out;
    }
    .stTabs [data-baseweb="tab"]:hover {
        border-color: rgba(139, 140, 255, 0.45);
        color: var(--text-color);
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, var(--primary-color), var(--accent-color)) !important;
        color: white !important;
        border-color: transparent !important;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.35);
    }

    /* Project Cards */
    .project-card {
        background: var(--card-bg);
        border: 1px solid var(--border-subtle);
        backdrop-filter: blur(14px);
        border-radius: var(--radius-lg);
        padding: 20px 22px 18px 22px;
        margin-bottom: 16px;
        transition: transform 0.18s ease-out, box-shadow 0.18s ease-out, border-color 0.18s ease-out;
        position: relative;
        overflow: hidden;
    }
    .project-card::before {
        content: "";
        position: absolute;
        inset: -40%;
        background: radial-gradient(circle at 0% 0%, rgba(139, 140, 255, 0.18), transparent 60%);
        opacity: 0;
        transition: opacity 0.25s ease-out;
        pointer-events: none;
    }
    .project-card:hover {
        transform: translateY(-4px);
        border-color: rgba(139, 140, 255, 0.7);
        box-shadow: 0 18px 40px rgba(0, 0, 0, 0.8);
    }
    .project-card:hover::before {
        opacity: 1;
    }

    /* Status Badges with soft brand colors */
    .status-badge {
        padding: 4px 10px;
        border-radius: 999px;
        font-size: 0.7rem;
        font-weight: 700;
        text-transform: uppercase;
        display: inline-flex;
        align-items: center;
        gap: 4px;
        margin-bottom: 6px;
        letter-spacing: 0.06em;
    }
    .status-live {
        background: var(--primary-soft);
        color: #DDE0FF;
        border: 1px solid rgba(139, 140, 255, 0.7);
    }
    .status-ended {
        background: rgba(36, 21, 54, 0.9);         /* deep plum */
        color: #EBD8FF;
        border: 1px solid rgba(183, 141, 255, 0.85);
    }
    .status-soon {
        background: rgba(22, 34, 78, 0.9);         /* muted indigo */
        color: #DCE7FF;
        border: 1px solid rgba(143, 172, 255, 0.85);
    }

    /* Validation chips */
    .validation-chip {
        background: rgba(10, 12, 32, 0.7);
        border: 1px solid var(--border-subtle);
        padding: 3px 10px;
        border-radius: 999px;
        font-size: 0.72rem;
        margin-right: 6px;
        margin-bottom: 4px;
        display: inline-flex;
        align-items: center;
        gap: 4px;
        color: var(--text-muted);
    }

    /* Links row */
    .project-links a {
        text-decoration: none;
        color: var(--primary-color);
        font-size: 0.85rem;
        font-weight: 600;
        padding: 4px 10px;
        border-radius: 999px;
        background: rgba(8, 10, 26, 0.9);
        border: 1px solid rgba(139, 140, 255, 0.35);
        transition: background 0.16s ease-out, transform 0.16s ease-out, box-shadow 0.16s ease-out;
    }
    .project-links a:hover {
        background: linear-gradient(135deg, rgba(139, 140, 255, 0.4), rgba(95, 108, 255, 0.55));
        color: white;
        transform: translateY(-1px);
        box-shadow: 0 8px 18px rgba(0, 0, 0, 0.7);
    }

    /* Metric cards */
    [data-testid="metric-container"] {
        background: var(--bg-elevated);
        border-radius: var(--radius-md);
        border: 1px solid var(--border-subtle);
        padding-top: 12px;
        padding-bottom: 12px;
    }

    /* Primary button (INITIATE SCAN) */
    .stButton > button {
        width: 100%;
        border-radius: 999px;
        border: none;
        background: linear-gradient(135deg, var(--primary-color), var(--accent-color));
        color: white;
        font-weight: 600;
        padding: 0.45rem 1rem;
        box-shadow: 0 12px 28px rgba(0, 0, 0, 0.6);
        transition: transform 0.12s ease-out, box-shadow 0.12s ease-out, filter 0.12s ease-out;
    }
    .stButton > button:hover {
        transform: translateY(-1px);
        filter: brightness(1.05);
        box-shadow: 0 16px 34px rgba(0, 0, 0, 0.8);
    }
    .stButton > button:focus {
        outline: 2px solid rgba(139, 140, 255, 0.9);
        outline-offset: 1px;
    }

    /* Download button */
    .stDownloadButton > button {
        border-radius: 999px;
        background: rgba(18, 22, 64, 0.95);
        border: 1px solid var(--border-subtle);
        color: var(--text-color);
        font-weight: 500;
    }
    .stDownloadButton > button:hover {
        border-color: rgba(139, 140, 255, 0.9);
        color: white;
    }

    /* Progress bar */
    .stProgress > div > div {
        background: rgba(9, 11, 34, 1);
        border-radius: 999px;
    }
    .stProgress > div > div > div {
        background: linear-gradient(90deg, var(--primary-color), var(--accent-color));
    }

    /* Dataframe */
    .stDataFrame {
        border-radius: var(--radius-lg);
        overflow: hidden;
        border: 1px solid var(--border-subtle);
    }

    /* Empty state */
    .empty-state {
        text-align: center;
        padding: 64px 32px;
        background: var(--bg-elevated);
        border-radius: var(--radius-lg);
        border: 1px dashed var(--border-subtle);
    }
    .empty-state-pills span {
        padding: 8px 14px;
        border-radius: 999px;
        font-size: 0.8rem;
        border: 1px solid var(--border-subtle);
        background: rgba(9, 11, 34, 0.9);
    }

    /* Streamlit alerts (error/warning/info) toned down to match brand */
    [data-testid="stAlert"] {
        background: var(--bg-elevated) !important;
        border-radius: var(--radius-md);
        border-left: 3px solid var(--primary-color);
    }
</style>
"""
st.markdown(advanced_css, unsafe_allow_html=True)

# --- 3. INTELLIGENT LOGIC CORE ---

def analyze_project_status(text_data: str):
    """
    Analyze project status based on contextual keywords.
    """
    text = text_data.lower()
    
    if any(x in text for x in ['snapshot taken', 'claim is live', 'distributed', 'ended', 'concluded']):
        return "ENDED / CLAIM 🔴", "status-ended"
    elif any(x in text for x in ['season 2', 's2', 'phase 2', 'ongoing']):
        return "SEASON 2 / ONGOING 🟢", "status-live"
    elif any(x in text for x in ['tge soon', 'listing soon', 'upcoming', 'q1 2026', 'q4 2025']):
        return "LISTING SOON 🟠", "status-soon"
    elif any(x in text for x in ['mainnet', 'live', 'open for', 'join now']):
        return "LIVE NOW 🟢", "status-live"
    else:
        return "STATUS UNKNOWN ⚪", "status-soon"

def calculate_advanced_score(text_data: str, reward_types):
    """
    Weighted scoring system for project priority.
    """
    text = text_data.lower()
    score = 0
    validations = []
    
    # 1. VC & Funding (Weight: 40)
    tier1_vcs = ['paradigm', 'a16z', 'binance', 'polychain', 'coinbase', 'multicoin', 'dragonfly']
    for vc in tier1_vcs:
        if vc in text:
            score += 40
            if "VC Backed" not in validations:
                validations.append(f"💎 Backed by {vc.title()}")
            break

    # 2. Activity / Technical (Weight: 30)
    tech_keywords = ['testnet', 'node', 'deploy', 'contract', 'validator', 'bridge']
    if any(k in text for k in tech_keywords):
        score += 30
        validations.append("🛠️ Technical task required")

    # 3. Reward Type Matching (Weight: 20)
    for reward in reward_types:
        if reward.lower() in text:
            score += 20
            validations.append(f"🎁 Confirmed {reward}")
            break

    # 4. Community/Social Hype (Weight: 10)
    if 'fomo' in text or 'early' in text or 'alpha' in text:
        score += 10
    
    score = min(score, 100)
    
    if score >= 65:
        return "HIGH PRIORITY 🔥", score, validations, "#00b894"
    elif score >= 35:
        return "MEDIUM PRIORITY ⚠️", score, validations, "#fdcb6e"
    else:
        return "LOW PRIORITY 💤", score, validations, "#b2bec3"

def make_short_summary(text, max_chars: int = 160) -> str:
    """
    Create a short, one-sentence summary for the card.
    """
    if not text:
        return ""
    raw = str(text).strip().replace("\\n", " ")
    parts = raw.split(". ")
    first_sentence = parts[0].strip()
    if len(first_sentence) > max_chars:
        clipped = first_sentence[:max_chars]
        if " " in clipped:
            clipped = clipped.rsplit(" ", 1)[0]
        first_sentence = clipped + "..."
    else:
        if not first_sentence.endswith("."):
            first_sentence += "."
    return first_sentence

# --- 4. API HANDLER WITH CACHING ---

@st.cache_data(ttl=300)
def fetch_cached_membit_data(api_key, full_query, limit):
    """Synchronous wrapper for the async Membit client."""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    return loop.run_until_complete(_fetch_async(api_key, full_query, limit))

async def _fetch_async(api_key, query, limit):
    client = AsyncMembitClient(api_key=api_key)
    try:
        clusters = await client.cluster_search(query, limit=limit)
        if not clusters.get("clusters"):
            return []
        
        tasks = [
            client.cluster_info(label=c["label"], output_format="llm")
            for c in clusters["clusters"]
        ]
        cluster_details = await asyncio.gather(*tasks)
        
        results = []
        for i, detail in enumerate(cluster_details):
            results.append({
                "label": clusters["clusters"][i]["label"],
                "content": str(detail)
            })
        return results
    except Exception as e:
        return {"error": str(e)}

# --- 5. UI LAYOUT & NAVIGATION ---

# SIDEBAR: Control Panel
with st.sidebar:
    st.title("🐰 AirScout Pro")
    st.caption("v2.0 | Membit Intelligence")
    
    # API Key Section
    with st.expander("🔑 API Credentials", expanded=False):
        env_key = os.getenv("MEMBIT_API_KEY")
        if env_key:
            api_key = env_key
            st.success("API key loaded from environment")
        else:
            api_key = st.text_input("Membit API Key", type="password")

    st.divider()

    # --- INPUT NARRATIVE ---
    st.subheader("🎯 Target Narrative")
    
    categories = st.multiselect(
        "Project category",
        ["Testnet", "Mainnet", "Node Running", "DePIN", "Gaming/GameFi", 
         "SocialFi", "Bounty", "Liquidity/Staking", "NFT Mint"],
        default=["Testnet"]
    )
    
    rewards = st.multiselect(
        "Expected reward",
        ["Airdrop", "Points", "NFT", "Whitelist", "Role", "Ambassador"],
        default=["Airdrop", "Points"]
    )
    
    custom_query = st.text_input(
        "Additional keywords (optional)", 
        placeholder="e.g., Monad ecosystem, Zero Knowledge"
    )
    
    # Construct Final Query
    final_query = f"{' '.join(categories)} {' '.join(rewards)} {custom_query}".strip()
    
    st.divider()
    
    limit_results = st.slider("Data depth (clusters)", 3, 15, 6)
    
    scan_btn = st.button("🚀 INITIATE SCAN", use_container_width=True, type="primary")

# MAIN HEADER / HERO
st.markdown(
    """
    <div class="app-header">
        <div class="app-header-title">
            <span style="font-size:1.7rem;">🐰</span>
            <div>
                <h2 style="margin-bottom:0.1rem;">AirScout Pro</h2>
                <p style="margin:0; font-size:0.86rem; color:var(--text-muted);">
                    A radar for catching airdrop and points opportunities before they get crowded.
                </p>
            </div>
        </div>
        <div style="margin-top:0.6rem; display:flex; gap:0.5rem; flex-wrap:wrap;">
            <span class="app-header-pill">Realtime Membit signals</span>
            <span class="app-header-pill">Brand-themed UI</span>
            <span class="app-header-pill">Priority scoring</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True
)

# MAIN PAGE: Tabs Layout
tab_dashboard, tab_raw, tab_about = st.tabs(
    ["📊 Intelligence Dashboard", "📝 Raw Data Feed", "ℹ️ About & Guide"]
)

# --- TAB 1: DASHBOARD ---
with tab_dashboard:
    if scan_btn:
        if not api_key:
            st.error("⚠️ API key missing. Please check the sidebar.")
        else:
            with st.spinner("Scanning Membit real-time data..."):
                progress_bar = st.progress(0)
                for percent in range(100):
                    time.sleep(0.01)
                    progress_bar.progress(percent + 1)
                progress_bar.empty()

                raw_data = fetch_cached_membit_data(api_key, final_query, limit_results)
                
                if isinstance(raw_data, dict) and "error" in raw_data:
                    st.error(f"System error: {raw_data['error']}")
                elif not raw_data:
                    st.warning("No signals found. Try broadening your categories or keywords.")
                else:
                    processed_data = []
                    for item in raw_data:
                        priority_label, score, validations, color_hex = calculate_advanced_score(
                            item['content'], rewards
                        )
                        status_label, status_class = analyze_project_status(item['content'])
                        
                        processed_data.append({
                            "Project": item['label'],
                            "Description": item['content'],
                            "Priority": priority_label,
                            "Score": score,
                            "Status": status_label,
                            "StatusClass": status_class,
                            "Validations": validations,
                            "Color": color_hex
                        })
                    
                    processed_data = sorted(processed_data, key=lambda x: x['Score'], reverse=True)
                    df = pd.DataFrame(processed_data)

                    # --- METRICS ROW ---
                    c1, c2, c3 = st.columns(3)
                    with c1:
                        st.metric("Projects found", len(df), delta="Active scan")
                    with c2:
                        st.metric("High priority alpha", len(df[df['Score'] >= 65]), delta_color="normal")
                    with c3:
                        st.metric("Avg. hype score", int(df['Score'].mean()))
                    
                    st.markdown("---")

                    # --- RENDER CARDS ---
                    for project in processed_data:
                        val_html = ""
                        for v in project['Validations']:
                            val_html += f"<span class='validation-chip'>{v}</span>"
                        
                        short_desc = make_short_summary(project['Description'])

                        st.markdown(
                            f"""
                            <div class="project-card">
                                <div style="display:flex; justify-content:space-between; align-items:flex-start; gap:16px;">
                                    <div style="min-width:0;">
                                        <span class="status-badge {project['StatusClass']}">{project['Status']}</span>
                                        <h3 style="margin-top:5px; margin-bottom:4px; font-size:1.05rem; word-break:break-word;">
                                            {project['Project']}
                                        </h3>
                                    </div>
                                    <div style="text-align:right; min-width:88px;">
                                        <span style="color:{project['Color']}; font-weight:bold; font-size:0.95em;">
                                            {project['Priority']}
                                        </span>
                                        <div style="font-size:2em; font-weight:800; color:white; line-height:1;">
                                            {project['Score']}
                                        </div>
                                    </div>
                                </div>
                                <p style="margin-top:10px; line-height:1.5; font-size:0.93em; color: var(--text-muted);">
                                    {short_desc}
                                </p>
                                <div style="margin-top:10px;">
                                    {val_html}
                                </div>
                                <div class="project-links" style="margin-top:14px; display:flex; justify-content:flex-end; gap:8px; flex-wrap:wrap;">
                                    <a href="https://twitter.com/search?q={project['Project']}" target="_blank">🐦 Check on X</a>
                                    <a href="https://www.google.com/search?q={project['Project']} crypto" target="_blank">🔍 Google it</a>
                                </div>
                            </div>
                            """,
                            unsafe_allow_html=True
                        )
                        
                    st.session_state['last_scan'] = df

    else:
        # Empty state
        st.markdown(
            """
            <div class="empty-state">
                <h2 style="color: var(--text-color); margin-bottom: 0.4rem;">
                    Start a scan to hunt for new opportunities. 🐰
                </h2>
                <p style="font-size:0.98rem; max-width:520px; margin:0 auto 1.4rem auto;">
                    Set your preferred categories and rewards in the sidebar, then click 
                    <strong>INITIATE SCAN</strong> to see the most promising projects.
                </p>
                <div class="empty-state-pills" style="display:flex; justify-content:center; gap:10px; flex-wrap:wrap;">
                    <span>🤖 AI-powered scoring</span>
                    <span>📡 Real-time narratives</span>
                    <span>🧭 Focus on legit opportunities</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

# --- TAB 2: RAW DATA & EXPORT ---
with tab_raw:
    st.subheader("📝 Processed Data Table")
    if 'last_scan' in st.session_state:
        df = st.session_state['last_scan']
        
        filter_status = st.multiselect(
            "Filter by status:", 
            df['Status'].unique(), 
            default=df['Status'].unique()
        )
        df_filtered = df[df['Status'].isin(filter_status)]
        
        st.dataframe(
            df_filtered[['Project', 'Priority', 'Score', 'Status', 'Description']], 
            use_container_width=True,
            height=400
        )
        
        csv = df_filtered.to_csv(index=False).encode('utf-8')
        st.download_button(
            "📥 Download report as CSV",
            data=csv,
            file_name="airscout_intelligence_report.csv",
            mime="text/csv"
        )
    else:
        st.info("Please run a scan first to see raw data.")

# --- TAB 3: ABOUT ---
with tab_about:
    about_md = """
    ### About AirScout Pro

    AirScout Pro is an **intelligence dashboard** built for the Membit Hackathon.

    #### 🧠 How it works
    1. **Cluster search** – Uses the Membit API to discover trending narratives based on your inputs.  
    2. **Context analysis** – Applies rule-based heuristics to detect:
       * **Funding signals** (Paradigm, a16z, etc.)
       * **Project status** (Live, Ended, Season 2, Listing Soon)
       * **Reward types** (Airdrop, Points, NFT, and more)

    #### ⚡ Features
    * **Smart scoring** – Helps separate signal from noise.  
    * **Real-time filters** – Automatic categorization of project status.  
    * **Direct verification** – One-click links to X (Twitter) and Google for DYOR.
    """
    st.markdown(about_md, unsafe_allow_html=True)