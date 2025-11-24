# AirScout Pro 🐰  
_Intelligence dashboard for discovering airdrop & points opportunities using Membit._

AirScout Pro is a Streamlit-based dashboard that scans real-time narratives from the Membit API, scores projects by priority, and surfaces the most interesting opportunities for airdrops, points, and other rewards.

Designed with a soft purple/blue theme inspired by the bunny logo, AirScout Pro focuses on clarity, quick scanning, and a clean, modern UI.

---

## ✨ Features

- **Realtime narrative scanning**  
  Uses Membit cluster search to discover trending narratives and projects.

- **Priority scoring engine**  
  Rule-based scoring that considers:
  - Tier-1 VC / funding signals (Paradigm, a16z, etc.)
  - Technical / activity keywords (testnet, validator, bridge, etc.)
  - Reward types that you care about (Airdrop, Points, NFT, etc.)
  - Social / hype hints (early, alpha, fomo)

- **One-line project summaries**  
  Each project card shows a short, single-sentence summary for fast reading.

- **Status detection**  
  Automatically tags projects as:
  - `LIVE NOW`
  - `SEASON 2 / ONGOING`
  - `LISTING SOON`
  - `ENDED / CLAIM`
  - `STATUS UNKNOWN`

- **Brand-aligned UI/UX**  
  - Purple/blue “bunny” theme  
  - Glassmorphism-style cards  
  - Soft status colors (no harsh reds/oranges)  
  - Clean metrics row & empty-state layout

- **Data exploration & export**  
  - Filterable processed table  
  - CSV export for further analysis

---

## 🛠 Tech Stack

- **Python 3.9+**
- **Streamlit** – UI framework
- **Pandas** – data handling & CSV export
- **Membit Python SDK** – `AsyncMembitClient` for cluster search & info

---

## 📦 Installation

1. **Clone the repository**

   ```bash
   git clone <your-repo-url>.git
   cd <your-repo-folder>

1. 
Create & activate a virtual environment (recommended)
bashDownloadCopy codepython -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

2. 
Install dependencies
Make sure you have a requirements.txt with:
txtDownloadCopy codestreamlit>=1.32.0
pandas>=2.0.0
membit>=0.1.0
Then install:
bashDownloadCopy codepip install -r requirements.txt



🔐 Configuration (Membit API Key)
AirScout Pro needs a Membit API key to call the API.
You can provide it in two ways:

1. 
Environment variable (recommended)
bashDownloadCopy code# macOS / Linux
export MEMBIT_API_KEY="your-api-key-here"

# Windows (PowerShell)
setx MEMBIT_API_KEY "your-api-key-here"
If this is set, the app will automatically load it and show “API key loaded from environment” in the sidebar.

2. 
Manually via sidebar

Run the app
In the sidebar, open “API Credentials”
Paste your key into “Membit API Key”




▶️ Running the App
From the project folder:
bashDownloadCopy codestreamlit run app.py
Then open the URL shown in your terminal (typically http://localhost:8501).

🚀 How to Use

1. 
Set your target narrative (sidebar)

Pick 1 or more project categories (e.g. Testnet, DePIN, Gaming/GameFi).
Choose your expected rewards (Airdrop, Points, NFT, etc.).
Optionally add extra keywords (e.g. Monad ecosystem, Zero Knowledge).


2. 
Tune scan depth

Adjust “Data depth (clusters)” to control how many clusters are fetched.


3. 
Launch the scan

Click “🚀 INITIATE SCAN” in the sidebar.
A progress bar + spinner will show while data is fetched.


4. 
Read the Intelligence Dashboard

Top metrics show:

Number of projects found
High priority alpha count
Average hype score


Each project card shows:

Status badge (Live, Season 2, Listing Soon, Ended, etc.)
Priority label & score
Short, one-line summary
Validation chips (e.g. VC-backed, technical tasks, confirmed rewards)
Quick links to X (Twitter) and Google for DYOR




5. 
Explore data & export

Go to “📝 Raw Data Feed” tab:

Filter by status
View full descriptions
Download filtered results as CSV




6. 
Learn more about the logic

Open “ℹ️ About & Guide” tab for a human-readable explanation of how scoring & status detection work.




📁 Project Structure
Minimal structure (you can adjust as needed):
.
├─ app.py              # Main Streamlit app
├─ requirements.txt    # Python dependencies
└─ README.md           # This file

If you add assets (logos, screenshots), you might use:
assets/
└─ logo.png


🧪 Development Notes

* The app uses @st.cache_data(ttl=300) to cache Membit responses for 5 minutes.
This speeds up UI tweaks without hammering the API.
* Async calls are wrapped in a synchronous helper so Streamlit can call them easily.
* Scoring & status detection are intentionally rule-based and transparent, not a black box ML model.


❓ FAQ
Q: Can I change the color theme?
Yes. Most colors are defined in the CSS :root section at the top of app.py.
You can tweak --primary-color, --accent-color, and status badge colors.
Q: Where do I change the scoring logic?
Check the calculate_advanced_score function in app.py.
Q: Where can I add new status rules?
Check the analyze_project_status function in app.py.

📄 License
Add your preferred license here (e.g. MIT, Apache-2.0, proprietary).

Happy hunting for alpha. 🐰⚡
