# Google Maps Business Extractor

A professional web application that extracts business info from Google Maps using the official Google Places API.

## Features

- 🔍 Search businesses by keyword + location
- 📊 Responsive data table with filtering
- 📥 Export to CSV and Excel (.xlsx)
- 📄 Save to Google Sheets (with email sharing)
- 🎨 Modern dark SaaS-style dashboard
- 🛡️ API key stored securely in environment variables
- ⏱️ Rate-limited: 2-3 sec delay between API calls

## Setup

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure API Key
Add your Google Places API key to the `.env` file:
```
GOOGLE_API_KEY=your_api_key_here
```

### 3. (Optional) Google Sheets
Place your `credentials.json` service account file in the project root.

### 4. Run
```bash
uvicorn main:app --reload
```

### 5. Open
Navigate to [http://127.0.0.1:8000](http://127.0.0.1:8000)

## Tech Stack

- **Backend:** Python 3, FastAPI, Requests, Pandas
- **Frontend:** HTML5, Tailwind CSS (CDN), Vanilla JS
- **APIs:** Google Places Text Search, Google Place Details
