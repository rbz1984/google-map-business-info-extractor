# Google Maps Business Extractor -- Antigravity Master Prompt

## 🧠 PROJECT TITLE

Google Maps Business Extractor (Category-based Google Sheet Export Tool)

------------------------------------------------------------------------

## 🎯 PROJECT GOAL

Create a responsive, professional web application that:

1.  Accepts:
    -   Business Keyword (e.g., Indian Grocery Store)
    -   Location (e.g., Australia)
2.  Fetches business listings from Google Maps using:
    -   Google Places Text Search API
    -   Google Place Details API (for phone + website)
3.  Displays results in:
    -   Paginated responsive data table
    -   Search + filter enabled
    -   Clean professional UI
4.  Allows user to:
    -   Download results as CSV
    -   Download as Excel
    -   Save data into Google Sheet
    -   Automatically create tab named same as searched keyword

------------------------------------------------------------------------

## ⚖️ COMPLIANCE

Must NOT scrape Google Maps HTML.\
Use ONLY official Google Places API.

------------------------------------------------------------------------

## 🛠️ TECH STACK

### Backend:

-   Python 3.x
-   FastAPI
-   Requests
-   Pandas
-   Uvicorn
-   gspread
-   OAuth2client

### Frontend:

-   HTML5
-   Tailwind CSS (CDN)
-   Vanilla JS
-   Responsive design
-   Clean dashboard layout

No database required (temporary memory storage is fine).

------------------------------------------------------------------------

## 📁 PROJECT STRUCTURE

    google_maps_extractor/
    │
    ├── main.py
    ├── requirements.txt
    ├── credentials.json (placeholder)
    │
    ├── templates/
    │     └── index.html
    │
    ├── static/
    │     ├── css/
    │     └── js/
    │
    └── README.md

------------------------------------------------------------------------

## 🔑 USER FLOW

1.  User opens homepage
2.  Enters Keyword and Location
3.  Clicks "Search"
4.  System:
    -   Calls Google Places API
    -   Fetches results
    -   Fetches phone + website using Place Details API
5.  Display results in dynamic table
6.  Show total count
7.  Provide:
    -   Download CSV button
    -   Save to Google Sheet button

------------------------------------------------------------------------

## 📊 DATA FIELDS TO EXTRACT

-   Business Name
-   Address
-   Phone Number
-   Website
-   Rating
-   Total Reviews
-   Google Maps Link
-   Business Type (Keyword used)
-   Latitude
-   Longitude

------------------------------------------------------------------------

## 🔁 PAGINATION REQUIREMENT

-   Implement next_page_token logic
-   Wait handling (2 seconds delay if needed)
-   Combine multiple pages (up to 60 results max)

------------------------------------------------------------------------

## 📄 GOOGLE SHEETS LOGIC

When user clicks "Save to Google Sheet":

1.  Use Service Account credentials
2.  Create Spreadsheet named: Google Maps Business Data
3.  Create Worksheet named: {Keyword}
4.  If worksheet exists:
    -   Append data
5.  Insert headers if first time
6.  Share sheet with user email (input field required)

------------------------------------------------------------------------

## 🖥️ UI DESIGN REQUIREMENTS

Professional SaaS-style dashboard layout:

### Header:

-   App Name
-   Small subtitle

### Search Section:

-   Two input fields
-   One primary button

### Results Section:

-   Card container
-   Responsive table
-   Sticky header
-   Scrollable body
-   Total records badge

### Buttons:

-   Green → Save to Google Sheet
-   Blue → Download CSV
-   Gray → Clear Results

### Loading State:

-   Spinner while fetching data

Mobile responsive layout required.

Use Tailwind CSS CDN only.

------------------------------------------------------------------------

## 🔐 SECURITY

-   Store API key in environment variable
-   Do not expose API key in frontend
-   Use backend-only API calls

------------------------------------------------------------------------

## 📦 REQUIREMENTS.TXT

    fastapi
    uvicorn
    requests
    pandas
    gspread
    oauth2client
    python-multipart
    jinja2

------------------------------------------------------------------------

## 🧪 LOCAL RUN INSTRUCTIONS

1.  Install requirements
2.  Add Google API key
3.  Add credentials.json
4.  Run: uvicorn main:app --reload
5.  Open: http://127.0.0.1:8000

------------------------------------------------------------------------

## 🎨 UX ENHANCEMENTS

-   Error messages if API fails
-   No results message
-   Disable button while loading
-   Success alert after saving sheet
-   Clean notification banners

------------------------------------------------------------------------

## 📈 SCALABILITY PREP

Structure code to allow future upgrades: - Add login system - Add
database - Add export to CRM - Add bulk search

Keep modular function design.

------------------------------------------------------------------------

## 🧠 BONUS (IF POSSIBLE)

-   Export as Excel (.xlsx)
-   Copy emails from websites (if available)
-   Remove duplicate businesses
-   Show rating color-coded

------------------------------------------------------------------------

## 📌 ENV VARIABLES FORMAT

    GOOGLE_API_KEY=your_api_key_here

------------------------------------------------------------------------

## 🎯 FINAL OUTPUT REQUIREMENT

Antigravity must generate: - Complete working project - Clean structured
code - Responsive frontend - Commented backend code - Ready to run
locally - No paid libraries - No Docker required
