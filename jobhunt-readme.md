# 🔍 JobHunt — Job Search & Application Tracker

> A smart desktop job search tool that finds relevant positions across multiple platforms, scores them against your skill profile, and tracks your applications through the entire hiring pipeline.

![Python](https://img.shields.io/badge/Python-3.10+-blue?style=flat-square&logo=python)
![Flet](https://img.shields.io/badge/UI-Flet-purple?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)

---

## What is JobHunt?

JobHunt is a Flutter-like desktop application built with Python and Flet. It searches multiple job platforms simultaneously, scores each result based on your personal skill profile, and gives you a clean interface to save, track, and export your job applications.

Built specifically for developers targeting game development, Python, and AI roles — but fully customizable for any field.

---

## Features

### 🏠 Dashboard
- Live stats: saved jobs, applications sent, interviews scheduled
- Quick search profile buttons — one click searches for Game Developer, Python Dev, Unity Dev, etc.
- Recent activity feed
- Search all profiles at once button

### 🔍 Multi-Source Search
Searches 3 sources simultaneously:
- **RemoteOK API** — dedicated remote developer job platform
- **Adzuna API** — structured job listings for Cairo + worldwide
- **DuckDuckGo Fallback** — web search targeting LinkedIn, Indeed, Glassdoor

### 📊 Smart Match Scoring
Every job gets a match score (0-100%) based on your skill keywords:
- Python, Unity, C#, Game Design → high value keywords
- Junior, Entry Level, Remote, Cairo → preference keywords
- Color coded: 🟢 70%+ · 🟡 40-70% · 🔴 Under 40%

### 🗂️ Filter Tabs
- All results
- High Match (60%+)
- Remote only
- Cairo only

### 🔖 Application Tracker
Save jobs and track them through a full pipeline:
- **Saved** → **Applied** → **Interview** → **Rejected** → **Offer**
- Status badges color-coded per stage
- Change status with one click

### 📤 Export
- Export saved jobs to **Excel (.xlsx)** — color-coded status column
- Export to **PDF** — dark themed, professional layout

### ⚙️ Settings
- Customize default search keywords
- Your skills displayed as reference

---

## Tech Stack

| Component | Technology |
|---|---|
| UI | Flet (Flutter-based Python UI) |
| Job Sources | RemoteOK API, Adzuna API, DuckDuckGo |
| HTTP | Requests |
| Match Scoring | Custom keyword scoring algorithm |
| Excel Export | OpenPyXL |
| PDF Export | ReportLab |
| Data Storage | JSON |
| Packaging | Flet Pack / PyInstaller |

---

## Installation

### Install Dependencies
```bash
pip install flet requests duckduckgo-search openpyxl reportlab
```

### Run
```bash
python jobhunt.py
```

### Package as .exe
```bash
flet pack jobhunt.py
```

---

## Project Structure

```
jobhunt/
├── jobhunt.py      # Main app — UI + navigation + state
├── searcher.py     # Search engine — all 3 sources + scoring
├── exporter.py     # Excel and PDF export
└── jobs.json       # Saved jobs (auto-created)
```

---

## Search Profiles

Pre-configured search profiles out of the box:

| Profile | Keywords | Remote | Cairo |
|---|---|---|---|
| Game Developer | game developer unity | ✅ | ✅ |
| Python Developer | python developer junior | ✅ | ✅ |
| Unity Developer | unity developer c# junior | ✅ | ❌ |
| Game Designer | game designer entry level | ✅ | ✅ |
| Junior Dev | junior developer entry level | ✅ | ✅ |

---

## Screenshots

> Home dashboard with stats and search bar, results view with match score badges, saved jobs tracker

---

## Roadmap

- [ ] Email alerts for new high-match jobs
- [ ] Auto daily search in background
- [ ] LinkedIn API integration
- [ ] CV tailoring suggestions per job

---

## Author

**Yussef Bashir** — Computer Science Graduate, Digital Media Technology
Cairo, Egypt | yussefbasheir1912@gmail.com

---

## License

MIT License — free to use, modify, and distribute.
