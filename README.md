# ◈ CallIQ — AI Sales Call Intelligence Platform

> Transform every sales call into actionable intelligence. Upload audio, get instant AI-powered insights.

---

## What is CallIQ?

CallIQ is an AI-powered sales intelligence platform that analyzes sales call recordings and extracts deep insights — objections, buying signals, win probability, rep performance, competitor mentions, and personalized coaching recommendations.

Built for sales teams, managers, and founders who want data-driven decisions — not gut feelings.

---

## Features

| Feature | Description |
|---------|-------------|
| **Speech to Text** | Whisper AI transcribes audio in English, Hindi, and Hinglish |
| **AI Analysis** | LLaMA 3.3 70B extracts deep sales insights |
| **Sales Score** | 1-10 overall call quality score |
| **Win Probability** | 0-100% chance of closing the deal |
| **Deal Risk Level** | Low / Medium / High risk assessment |
| **Sentiment Analysis** | Customer mood detection and scoring |
| **Talk Ratio** | Rep vs Customer speaking time breakdown |
| **Objection Detection** | Auto-detects all customer objections |
| **Buying Signals** | Identifies positive purchase intent signals |
| **Competitor Mentions** | Alerts when competitors are mentioned |
| **Rep Performance** | Listening, Empathy, Product Knowledge, Closing scores |
| **Decision Analysis** | Why customer agreed or did not agree |
| **Key Turning Point** | The exact moment that changed the call direction |
| **Next Best Action** | Single most important step to close the deal |
| **AI Follow-up Email** | Personalized email generated from the call |
| **PDF Export** | Professional report download |
| **CSV Export** | Full call history export |
| **Multi-Rep Tracking** | Track performance across multiple sales reps |
| **Search & Filter** | Filter by rep, sentiment, outcome, risk level |
| **Call History Dashboard** | Complete database of all analyzed calls |

---

## Tech Stack

| Component | Technology |
|-----------|------------|
| **Frontend** | Streamlit |
| **Speech Recognition** | OpenAI Whisper (Medium model) |
| **AI Analysis** | Groq API — LLaMA 3.3 70B Versatile |
| **Database** | SQLite |
| **PDF Generation** | ReportLab |
| **Language** | Python 3.11 |

---

## Supported Languages

- English
- Hindi
- Hinglish (Hindi + English mixed)

---

## Project Structure

```
ai-sales-call-intelligence/
│
├── app.py                  # Main Streamlit UI
├── analyzer.py             # AI analysis engine (Groq + LLaMA)
├── transcriber.py          # Audio transcription (Whisper)
├── database.py             # SQLite database layer
├── models.py               # Pydantic data models
├── pdf_report.py           # PDF report generator
│
├── uploads/                # Uploaded audio files (temp)
├── temp/                   # Temporary processing files
├── data/                   # SQLite database storage
│   └── calls.db
│
├── .streamlit/
│   └── config.toml         # Streamlit theme config
│
├── .env                    # API keys (never commit this)
├── requirements.txt        # Python dependencies
└── README.md
```

---

## Installation

### Prerequisites

- Python 3.11+
- FFmpeg (required by Whisper)
- Groq API key (free at console.groq.com)

### Step 1 — Clone & Setup

```bash
git clone https://github.com/yourusername/ai-sales-call-intelligence.git
cd ai-sales-call-intelligence
python -m venv venv
source venv/bin/activate        # Mac/Linux
venv\Scripts\activate           # Windows
```

### Step 2 — Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 3 — Install FFmpeg (Mac)

```bash
brew install ffmpeg
```

### Step 4 — Configure API Keys

Create a `.env` file in the root directory:

```env
GROQ_API_KEY=your_groq_api_key_here
```

Get your free Groq API key at: https://console.groq.com

### Step 5 — Initialize Database

```bash
python database.py
```

### Step 6 — Run the App

```bash
python -m streamlit run app.py
```

Open your browser at: `http://localhost:8501`

---

## Usage

### Analyzing a Call

1. Enter the sales rep's name
2. Upload an audio file (MP3, WAV, M4A, OGG)
3. Click **Run Analysis**
4. View complete AI-powered insights
5. Download the PDF report

### Dashboard

- View all analyzed calls in one table
- Search by rep name
- Filter by sentiment, outcome, or risk level
- Export all data to CSV

---

## API Keys Required

| Service | Purpose | Cost |
|---------|---------|------|
| **Groq API** | AI analysis (LLaMA 3.3) | Free tier available |
| **Whisper** | Speech to text | Free (runs locally) |

> To use Claude API instead of Groq, add `ANTHROPIC_API_KEY` to your `.env` and update `analyzer.py`.

---

## Requirements

```
streamlit
groq
openai-whisper
python-dotenv
pydantic
reportlab
pandas
gtts
```

---

## Output Example

```json
{
  "language": "english",
  "sentiment": "negative",
  "sentiment_score": 4,
  "sales_score": 5,
  "win_probability": 35,
  "deal_risk_level": "medium",
  "objections": ["price too high", "tight budget"],
  "buying_signals": ["interested in product"],
  "competitor_mentions": ["Salesforce"],
  "call_outcome": "follow_up_needed",
  "next_best_action": "Send ROI breakdown and offer a 2-week free trial",
  "rep_performance": {
    "listening_score": 6,
    "empathy_score": 5,
    "product_knowledge": 8,
    "closing_attempt": false
  },
  "outcome_reason": {
    "agreed": "N/A",
    "not_agreed": "Price concern — customer feels product is too expensive for their budget",
    "key_turning_point": "When pricing was mentioned, customer tone shifted negatively"
  },
  "follow_up_email": {
    "subject": "Exclusive Offer — Addressing Your Budget Concern",
    "body": "Dear [Name], I wanted to follow up on our conversation..."
  }
}
```

---

## Roadmap

- [ ] Claude API integration (switch from Groq)
- [ ] Real-time transcription during live calls
- [ ] Webhook integration with CRMs (Salesforce, HubSpot)
- [ ] REST API endpoint for third-party integrations
- [ ] Multi-user login system
- [ ] Manager vs Rep role-based dashboards
- [ ] Streamlit Cloud deployment

---

## Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## License

MIT License — see `LICENSE` file for details.

---

## Built With

- [Streamlit](https://streamlit.io) — UI framework
- [OpenAI Whisper](https://github.com/openai/whisper) — Speech recognition
- [Groq](https://groq.com) — Ultra-fast LLM inference
- [LLaMA 3.3](https://ai.meta.com) — Language model by Meta
- [ReportLab](https://www.reportlab.com) — PDF generation

---

*Built by Mohit — AI Sales Intelligence Platform*
