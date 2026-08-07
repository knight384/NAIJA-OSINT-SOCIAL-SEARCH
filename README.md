# 🔍 NAIJA-OSINT-SOCIAL-SEARCH

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.8%2B-blue)
![Streamlit](https://img.shields.io/badge/streamlit-1.28%2B-red)

A powerful, production-ready OSINT (Open-Source Intelligence) tool for searching usernames across multiple social media platforms. Featuring AI-powered analysis, automated Google Dorking capabilities, and an interactive Streamlit dashboard.

---

## 📖 Project Overview

The **Unified Social Search Engine** is a comprehensive tool designed for digital investigators, cybersecurity professionals, and OSINT researchers. It allows you to rapidly search for a username across dozens of social media platforms simultaneously, providing a centralized, visual dashboard of a person's digital footprint.

This project offers two interfaces:
1. **Streamlit Web Dashboard:** A modern, interactive web application (Production Ready).
2. **Tkinter Desktop App:** The legacy desktop GUI.

---

## ✨ Features

- **Multi-Platform Search:** Simultaneously check social media platforms for username existence.
- **AI-Powered Analysis:** Generate intelligent insights about search results using OpenAI or OpenRouter LLMs.
- **Google Dorking Integration:** Automatically generate Advanced Google search queries for deeper investigation.
- **Interactive Visualizations:** Analyze results using interactive Plotly charts.
- **Export Data:** Download comprehensive search results to CSV format.
- **Robust Scraping:** Utilizes both `requests` and headless `Selenium` for robust verification.

---

## 🏗️ Architecture & Folder Structure

The application separates business logic from the UI layer to allow both the Streamlit web app and Tkinter desktop app to coexist.

```text
NAIJA-OSINT-SOCIAL-SEARCH/
├── app.py                   # Streamlit Web Application (Main Entry)
├── naijaosintsocial_search.py # Legacy Tkinter Desktop App
├── search_engine.py         # Search Orchestration & Callbacks
├── scraper.py               # Request & Selenium logic
├── browser.py               # Headless WebDriver configuration
├── ai_summary.py            # AI Integration (OpenAI/OpenRouter)
├── platforms.py             # Supported platforms definitions
├── google_dorks.py          # Dork generation logic
├── config.py                # Configuration & Env management
├── logger.py                # Safe logging setup
├── utils.py                 # Core utilities
├── .env.example             # Template for environment variables
└── requirements.txt         # Pinned production dependencies
```

---

## ⚙️ Installation & Local Setup

### 1. Prerequisites
- Python 3.8+
- Chrome browser (required for Selenium)

### 2. Clone the repository
```bash
git clone https://github.com/yourusername/NAIJA-OSINT-SOCIAL-SEARCH.git
cd NAIJA-OSINT-SOCIAL-SEARCH
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Environment Variables
Copy the `.env.example` file to create your own `.env` configuration file:
```bash
cp .env.example .env
```

| Variable | Description | Required | Default |
|----------|-------------|----------|---------|
| `OPENAI_API_KEY` | Your standard OpenAI API key | No | None |
| `OPENROUTER_API_KEY` | OpenRouter API Key for alternative LLMs | No | None |
| `SEARCH_DELAY` | Delay between requests to avoid rate limits | No | 0.5 |
| `DEBUG` | Enable advanced debug logging | No | False |
| `LOG_LEVEL` | Logging verbosity (INFO, DEBUG, ERROR) | No | INFO |

---

## 🚀 Usage

### Running the Streamlit Web Application
To run the modern web dashboard locally:
```bash
streamlit run app.py
```

### Running the Tkinter Desktop Application
To run the legacy desktop GUI:
```bash
python naijaosintsocial_search.py
```

---

## ☁️ Render Deployment

This application is configured and ready for 1-click deployment on [Render](https://render.com/).

### Deployment Checklist:
1. Create a new **Web Service** on Render connected to your GitHub repository.
2. Set the **Build Command**:
   ```bash
   pip install -r requirements.txt
   ```
3. Set the **Start Command**:
   ```bash
   streamlit run app.py --server.port=$PORT --server.address=0.0.0.0
   ```
4. **Environment Variables**: Add any required environment variables (e.g., `OPENAI_API_KEY`) in the Render dashboard.

Once deployed, the app will automatically bind to the port Render assigns it and expose it securely.

---

## 🛠️ Troubleshooting

- **Selenium Timeouts:** If searches fail on Selenium platforms, ensure Google Chrome is installed on the host machine.
- **Rate Limiting:** If all platforms return "Error", you may be IP-blocked. Increase the `SEARCH_DELAY` environment variable.
- **Streamlit Re-runs:** If the app freezes, ensure your terminal is not suspending the process.

---

## 📄 License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.
