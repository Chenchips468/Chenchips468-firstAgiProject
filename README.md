# 🚀 Chenchips468 — First AGI Project

A two-part project built with Python: a **real-time BigQuery Release Notes dashboard** and a **procedural orchestral audio synthesizer**.

---

## 📦 Projects at a Glance

| Project | Stack | Description |
|---|---|---|
| **BigQuery Release Hub** | Flask, HTML, CSS, JS | Live web dashboard tracking Google Cloud BigQuery release notes |
| **Birthday Audio Generator** | Python, NumPy | Procedural orchestral synthesizer that generates a stereo WAV from scratch |

---

## 🖥️ Project 1: BigQuery Release Hub

A single-page web dashboard that fetches Google Cloud BigQuery's official Atom release feed, parses it into individual categorized update cards, and lets you search, filter, and share them.

### Features

- 📡 **Live Feed** — Fetches BigQuery's official Atom XML feed from Google Cloud Docs
- ⚡ **In-Memory Caching** — First load fetches from Google; subsequent loads are instant
- 🔍 **Full-Text Search** — Client-side search by keyword, type, or date — no extra requests
- 🏷️ **Category Filters** — Filter by Features, Announcements, Changes, Fixes, or Deprecated
- 📊 **Live Metrics Bar** — Real-time counts of updates by category
- 🌙 **Dark / Light Theme** — Persistent theme via `localStorage`
- 💀 **Skeleton Loading UI** — Animated placeholder cards while data is fetching
- 🐦 **X / Twitter Composer** — Pre-filled tweet modal with hashtag helpers and 280-char counter

### Tech Stack

- **Backend**: Python 3, Flask
- **Frontend**: Vanilla HTML, CSS, JavaScript (no frameworks)
- **Fonts**: Plus Jakarta Sans (Google Fonts)
- **Data Source**: [Google Cloud BigQuery Release Notes Atom Feed](https://docs.cloud.google.com/feeds/bigquery-release-notes.xml)

### Project Structure

```
├── app.py                  # Flask server — routes & feed parser
├── templates/
│   └── index.html          # Single-page dashboard shell
├── static/
│   ├── style.css           # Full design system (dark/light themes, components)
│   └── script.js           # All client-side logic (fetch, parse, render, filter)
```

### Getting Started

#### Prerequisites

```bash
pip install flask
```

#### Run the App

```bash
python app.py
```

Then open [http://localhost:5001](http://localhost:5001) in your browser.

> **Note:** The app runs on port `5001` to avoid conflicts with macOS AirPlay Receiver on port `5000`.

### API Endpoints

| Endpoint | Method | Description |
|---|---|---|
| `/` | `GET` | Renders the dashboard UI |
| `/api/release-notes` | `GET` | Returns parsed feed entries as JSON |
| `/api/release-notes?refresh=true` | `GET` | Forces a fresh fetch, bypassing the cache |

### How It Works

```
Browser loads page
    → JS calls GET /api/release-notes
        → Flask fetches Google's Atom XML feed
        → Parses each <entry> (one per day) into structured dicts
        → Returns JSON array
    → JS splits each day's HTML blob into individual typed update objects
    → Cards rendered into the grid
    → Search & filtering handled 100% client-side
```

---

## 🎵 Project 2: Birthday Audio Generator

A standalone Python script that procedurally synthesizes a full orchestral rendition of **"Happy Birthday"** — with a JRPG battle music backdrop — using only `numpy` and `wave`. No audio libraries, no samples, pure math.

### Features

- 🎻 **9 layered instruments**: violin section, flute, string pad, harp, piano, distorted guitar, kick drum, snare, hi-hat, and timpani
- 🎼 **Diatonic harmonization**: Climax section adds a harmony voice in diatonic thirds (C minor scale)
- 🔊 **Stereo panning**: Each instrument placed in the stereo field
- 🏛️ **Concert hall reverb**: Multi-stage stereo delay network simulating real room acoustics
- 🎚️ **Full mix pipeline**: Attack/release envelopes, normalization, and 2-second fade-out
- 💾 **Outputs**: `happy_birthday.wav` (stereo, 44.1kHz, 16-bit PCM)

### Instrument Synthesis Techniques

| Instrument | Technique |
|---|---|
| Flute | Additive harmonics + sine-wave vibrato |
| Violin Section | Detuned ensemble voices + growing vibrato depth |
| String Pad | Soft detuned additive synthesis |
| Harp | Sine harmonics + exponential acoustic decay |
| Piano | Additive + high-pass differentiation for sparkle |
| Guitar | `tanh` waveshaping distortion + convolution cabinet sim |
| Kick Drum | Exponential pitch sweep + rapid amplitude decay |
| Snare | Fundamental tone + high-passed white noise snap |
| Hi-Hat | Ultra-short high-passed white noise burst |
| Timpani | Pitch sweep + noise transient |

### Prerequisites

```bash
pip install numpy
```

### Run the Generator

```bash
python generate_birthday.py
```

This will generate `happy_birthday.wav` in the project directory (~23 seconds of audio).

---

## 🛠️ Setup (Both Projects)

### 1. Clone the Repository

```bash
git clone https://github.com/Chenchips468/Chenchips468-firstAgiProject.git
cd Chenchips468-firstAgiProject
```

### 2. Install Dependencies

```bash
pip install flask numpy
```

### 3. Run the Web App

```bash
python app.py
```

### 4. (Optional) Generate Audio

```bash
python generate_birthday.py
```

---

## 📁 File Overview

```
├── app.py                    # Flask web server
├── generate_birthday.py      # Orchestral audio synthesizer
├── templates/
│   └── index.html            # Dashboard HTML
├── static/
│   ├── style.css             # Full CSS design system
│   └── script.js             # Client-side JS
├── .gitignore                # Ignores venvs, caches, audio files
└── README.md                 # This file
```

> **Note:** Generated audio files (`.wav`, `.mp3`) are excluded from version control via `.gitignore` due to their large size.

---

## 📄 License

This project is open source and available under the [MIT License](LICENSE).
