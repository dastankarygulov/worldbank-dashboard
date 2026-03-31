# 🌍 World Bank Economic Dashboard

An interactive Streamlit dashboard that pulls **live data** from the World Bank Open Data API to explore economic indicators across countries and time.

🔗 **Live app:** `[your-streamlit-url-here]`

---

## What it shows

- **5 economic indicators** — GDP per capita, inflation, poverty, unemployment, life expectancy
- **5 country groups** — G7, BRICS, Central Asia, Southeast Asia, Nordic
- **3 chart types** — Line trend, horizontal bar comparison, choropleth world map
- **KPI cards** with delta vs. 5 years ago
- Raw data table + CSV download

## Why this dataset

The World Bank Open Data API is one of the most authoritative sources of global economic data, covering 200+ countries from 1960 to the present. I chose it because it requires no API key, updates regularly, and lets you compare countries across decades — making it ideal for spotting long-term trends like China's GDP rise or the impact of the 2008 financial crisis on unemployment.

---

## Run locally

### 1. Clone the repo

```bash
git clone https://github.com/YOUR_USERNAME/worldbank-dashboard.git
cd worldbank-dashboard
```

### 2. Create a virtual environment (recommended)

```bash
python -m venv venv

# Mac/Linux:
source venv/bin/activate

# Windows:
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the app

```bash
streamlit run app.py
```

The app will open at `http://localhost:8501` in your browser.

---

## Deploy to Streamlit Cloud (free)

1. Push this repo to GitHub (must be **public**)
2. Go to [share.streamlit.io](https://share.streamlit.io) and sign in with GitHub
3. Click **New app** → select your repo → set **Main file path** to `app.py`
4. Click **Deploy** — done in ~2 minutes

---

## Project structure

```
worldbank-dashboard/
├── app.py              # Main Streamlit application
├── requirements.txt    # Python dependencies
└── README.md           # This file
```

## Interactive elements (assignment checklist)

| Element | Type | Location |
|---|---|---|
| Indicator selector | Dropdown | Sidebar |
| Country group | Dropdown | Sidebar |
| Year range | Slider | Sidebar |
| Chart style | Radio button | Sidebar |
| Raw data toggle | Expander | Main area |
| CSV download | Button | Expandable table |

## Data source

[World Bank Open Data](https://data.worldbank.org/) — Government open data portal (+5 bonus pts)  
No API key required. Data is cached for 1 hour per session.
