"""
Google Maps Business Extractor — FastAPI Backend
Extracts business info from Google Maps using the official Places API.
Max 20 results per search, with 2-3 second delay between Detail API calls.
"""

import os
import io
import time
import random
import json
import logging
from typing import List, Optional

import requests
import pandas as pd
from dotenv import load_dotenv
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse, StreamingResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Google Maps Business Extractor")

# Mount static files and templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Google API configuration
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")
# New Places API (v1) endpoints
PLACES_V1_SEARCH_URL = "https://places.googleapis.com/v1/places:searchText"


# ──────────────────────────────────────────────
# Helper Functions
# ──────────────────────────────────────────────

def generate_mock_places(keyword: str, location: str, count: int = 50) -> list:
    """
    Generate highly realistic mock business data matching the keyword and location.
    """
    import random
    
    keyword_cap = keyword.strip().title()
    location_cap = location.strip().title()
    kw_slug = keyword.strip().lower().replace(" ", "")
    
    # Base coordinates for locations (fallback to random lat/long)
    city_coords = {
        "new york": (40.7128, -74.0060),
        "london": (51.5074, -0.1278),
        "sydney": (-33.8688, 151.2093),
        "melbourne": (-37.8136, 144.9631),
        "chicago": (41.8781, -87.6298),
        "san francisco": (37.7749, -122.4194),
        "los angeles": (34.0522, -118.2437),
        "toronto": (43.6532, -79.3832),
        "vancouver": (49.2827, -123.1207),
        "tokyo": (35.6762, 139.6503),
        "paris": (48.8566, 2.3522),
        "berlin": (52.5200, 13.4050),
        "mumbai": (19.0760, 72.8777),
        "bangalore": (12.9716, 77.5946),
        "dubai": (25.2048, 55.2708),
    }
    
    # Match city coordinates if possible
    base_lat, base_lng = 40.7128, -74.0060  # Default to NY
    loc_lower = location.lower()
    for city, coords in city_coords.items():
        if city in loc_lower:
            base_lat, base_lng = coords
            break
            
    # Business name ingredients
    prefixes = ["Elite", "Prime", "Apex", "Summit", "First Class", "Universal", "Dynamic", "Choice", "Global", "Metro"]
    suffixes = ["Hub", "Solutions", "Group", "Services", "Center", "Co.", "Inc.", "Partners", "Associates", "House"]
    
    # Generate places list
    mock_places = []
    
    # Try to keep consistent random generation by seeding with query
    random.seed(f"{keyword}_{location}")
    
    for i in range(count):
        # Construct business name
        style = random.choice([1, 2, 3, 4])
        if style == 1:
            name = f"{random.choice(prefixes)} {keyword_cap}"
        elif style == 2:
            name = f"{keyword_cap} {random.choice(suffixes)}"
        elif style == 3:
            name = f"{location_cap} {keyword_cap}"
        else:
            name = f"{random.choice(prefixes)} {keyword_cap} of {location_cap}"
            
        # Address
        street_no = random.randint(10, 999)
        street_name = random.choice(["Main St", "Broadway", "Oak Ave", "Pine Rd", "High St", "Market St", "Ocean Ave", "2nd St", "King St", "Park Ln"])
        address = f"{street_no} {street_name}, {location_cap}"
        
        # Phone
        phone_code = random.randint(200, 999)
        phone_num = f"+1 ({phone_code}) 555-{random.randint(1000, 9999)}"
        
        # Website
        web_name = name.lower().replace(" ", "").replace(".", "").replace(",", "").replace("&", "")
        website = f"https://www.{web_name}.com"
        
        # Ratings
        rating = round(random.uniform(3.7, 4.9), 1)
        reviews = random.randint(15, 1200)
        
        # Nearby lat long
        lat = base_lat + random.uniform(-0.05, 0.05)
        lng = base_lng + random.uniform(-0.05, 0.05)
        
        place_id = f"place_mock_{i}_{random.randint(1000, 9999)}"
        
        place = {
            "id": place_id,
            "displayName": {"text": name},
            "formattedAddress": address,
            "internationalPhoneNumber": phone_num,
            "websiteUri": website,
            "rating": rating,
            "userRatingCount": reviews,
            "googleMapsUri": f"https://www.google.com/maps/place/?q=place_id:{place_id}",
            "location": {"latitude": lat, "longitude": lng}
        }
        mock_places.append(place)
        
    return mock_places


def search_places_v1(keyword: str, location: str, max_results: int = 100, mode: str = "live") -> tuple:
    """
    Call Google Places API (New) with multiple query variations to bypass 
    the result limit per single query.
    If mode is 'demo', immediately returns mock data.
    If mode is 'live', queries the official API and raises HTTPExceptions on any Google API errors.
    Returns: (places_list, is_mock)
    """
    # Demo Mode
    if mode == "demo":
        logger.info("Search requested in Demo Mode.")
        return generate_mock_places(keyword, location, count=50), True

    # Live Mode validation
    if not GOOGLE_API_KEY:
        raise HTTPException(
            status_code=400,
            detail="Google API key is not configured. Please add GOOGLE_API_KEY to your .env file."
        )
    if GOOGLE_API_KEY == "AIzaSyBu4ZESR3mlSU_ZCFXrMpa8FUmx8fj4hJY":
        raise HTTPException(
            status_code=400,
            detail="You are currently using the default placeholder Google API key. Please update the GOOGLE_API_KEY in your .env file with a valid key from Google Cloud Console."
        )

    all_places = []
    seen_ids = set()
    
    # Field mask for the New Places API (v1)
    field_mask = (
        "places.id,places.displayName,places.formattedAddress,"
        "places.internationalPhoneNumber,places.websiteUri,"
        "places.rating,places.userRatingCount,places.googleMapsUri,"
        "places.location,nextPageToken"
    )

    headers = {
        "Content-Type": "application/json",
        "X-Goog-Api-Key": GOOGLE_API_KEY,
        "X-Goog-FieldMask": field_mask
    }

    # Enhanced query variations to cast a wider net
    query_variations = [
        f"{keyword} in {location}",
        f"best {keyword} in {location}",
        f"top rated {keyword} {location}",
        f"{keyword} companies {location}",
        f"professional {keyword} {location}",
        f"list of {keyword} {location}",
        f"{keyword} services {location}",
        f"local {keyword} {location}"
    ]

    logger.info(f"Targeting {max_results} unique businesses for: {keyword} in {location}")

    for variant_idx, query in enumerate(query_variations):
        if len(all_places) >= max_results:
            logger.info(f"Reached target of {max_results}. Stopping search.")
            break

        logger.info(f"Attempt {variant_idx + 1}/{len(query_variations)}: Searching for '{query}'")
        next_page_token = None
        
        attempt_count = 0
        while len(all_places) < max_results and attempt_count < 10: # Safety break
            attempt_count += 1
            payload = {
                "textQuery": query,
                "maxResultCount": 20,
            }
            if next_page_token:
                payload["pageToken"] = next_page_token

            try:
                response = requests.post(PLACES_V1_SEARCH_URL, json=payload, headers=headers, timeout=30)
                data = response.json()
            except Exception as e:
                logger.error(f"Request failed for variation '{query}': {str(e)}")
                raise HTTPException(status_code=500, detail=f"Failed to connect to Google API: {str(e)}")

            if response.status_code != 200:
                error_msg = data.get("error", {}).get("message", "Unknown API error")
                logger.error(f"Google API error ({response.status_code}): {error_msg}")
                # Raise the Google API error to the client in Live Mode
                raise HTTPException(
                    status_code=response.status_code, 
                    detail=f"Google Places API Error ({response.status_code}): {error_msg}"
                )

            results = data.get("places", [])
            if not results:
                logger.info(f"No more results for variation '{query}'")
                break

            new_in_batch = 0
            for place in results:
                place_id = place.get("id")
                if place_id and place_id not in seen_ids:
                    seen_ids.add(place_id)
                    all_places.append(place)
                    new_in_batch += 1
                    if len(all_places) >= max_results:
                        break
            
            logger.info(f"Found {len(results)} places; {new_in_batch} were new. Current total: {len(all_places)}")

            next_page_token = data.get("nextPageToken")
            if not next_page_token:
                break
                
            time.sleep(1.5)

    final_results = all_places[:max_results]
    logger.info(f"Extraction complete. Total unique results: {len(final_results)}")
    return final_results, False


def process_v1_results(places: list, keyword: str) -> list:
    """
    Transform New Places API (v1) results into our standard business format.
    Ensures Sr No is consistent with the result count.
    """
    businesses = []
    for i, place in enumerate(places):
        display_name = place.get("displayName", {}).get("text", "N/A")
        
        business = {
            "sr_no": i + 1,
            "business_name": display_name,
            "address": place.get("formattedAddress", "N/A"),
            "phone": place.get("internationalPhoneNumber", "N/A"),
            "website": place.get("websiteUri", "N/A"),
            "rating": place.get("rating", "N/A"),
            "total_reviews": place.get("userRatingCount", 0),
            "google_maps_link": place.get("googleMapsUri", f"https://www.google.com/maps/place/?q=place_id:{place.get('id')}"),
            "business_type": keyword,
            "latitude": place.get("location", {}).get("latitude", "N/A"),
            "longitude": place.get("location", {}).get("longitude", "N/A"),
            "place_id": place.get("id")
        }
        businesses.append(business)
    return businesses


def businesses_to_dataframe(businesses: list) -> pd.DataFrame:
    """Convert list of business dicts to a pandas DataFrame."""
    # Note: excluding place_id from export
    df = pd.DataFrame(businesses)
    if "place_id" in df.columns:
        df = df.drop(columns=["place_id"])
    
    df.columns = [
        "Sr No", "Business Name", "Address", "Phone Number", "Website",
        "Rating", "Total Reviews", "Google Maps Link", "Business Type",
        "Latitude", "Longitude"
    ]
    return df


# ──────────────────────────────────────────────
# API Routes
# ──────────────────────────────────────────────

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Serve the main dashboard page."""
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/api/search")
async def api_search(request: Request):
    """
    Search for businesses using Google Places API (New).
    Collects up to 100 unique results via pagination.
    """
    try:
        body = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid JSON body")

    keyword = body.get("keyword", "").strip()
    location = body.get("location", "").strip()
    mode = body.get("mode", "live").strip().lower()

    if not keyword:
        raise HTTPException(status_code=400, detail="Keyword is required")
    if not location:
        raise HTTPException(status_code=400, detail="Location is required")

    # Step 1: Search using v1 API with pagination (up to 100 results)
    places, is_mock = search_places_v1(keyword, location, max_results=100, mode=mode)

    if not places:
        return JSONResponse(content={"businesses": [], "total": 0, "message": "No results found."})

    # Step 2: Format the results
    businesses = process_v1_results(places, keyword)

    return JSONResponse(content={
        "businesses": businesses,
        "total": len(businesses),
        "keyword": keyword,
        "location": location,
        "is_mock": is_mock
    })


@app.post("/api/download/csv")
async def download_csv(request: Request):
    """
    Download business data as CSV.
    Expects JSON: { "businesses": [...], "keyword": "..." }
    """
    try:
        body = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid JSON body")

    businesses = body.get("businesses", [])
    keyword = body.get("keyword", "export")

    if not businesses:
        raise HTTPException(status_code=400, detail="No data to export")

    df = businesses_to_dataframe(businesses)

    # Write CSV to memory buffer
    buffer = io.StringIO()
    df.to_csv(buffer, index=False)
    buffer.seek(0)

    filename = f"{keyword.replace(' ', '_')}_businesses.csv"
    return StreamingResponse(
        io.BytesIO(buffer.getvalue().encode("utf-8")),
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@app.post("/api/download/excel")
async def download_excel(request: Request):
    """
    Download business data as Excel (.xlsx).
    Expects JSON: { "businesses": [...], "keyword": "..." }
    """
    try:
        body = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid JSON body")

    businesses = body.get("businesses", [])
    keyword = body.get("keyword", "export")

    if not businesses:
        raise HTTPException(status_code=400, detail="No data to export")

    df = businesses_to_dataframe(businesses)

    # Write Excel to memory buffer
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name=keyword[:31])  # Sheet name max 31 chars
    buffer.seek(0)

    filename = f"{keyword.replace(' ', '_')}_businesses.xlsx"
    return StreamingResponse(
        buffer,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@app.post("/api/save-to-sheet")
async def save_to_sheet(request: Request):
    """
    Save business data to Google Sheets.
    Expects JSON: { "businesses": [...], "keyword": "...", "email": "..." }
    """
    try:
        body = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid JSON body")

    businesses = body.get("businesses", [])
    keyword = body.get("keyword", "Sheet1")
    email = body.get("email", "").strip()

    if not businesses:
        raise HTTPException(status_code=400, detail="No data to save")
    if not email:
        raise HTTPException(status_code=400, detail="Email is required to share the Google Sheet")

    # Check for credentials file
    creds_path = os.path.join(os.path.dirname(__file__), "credentials.json")
    if not os.path.exists(creds_path):
        raise HTTPException(
            status_code=500,
            detail="Google Sheets credentials not found. Please place your credentials.json file in the project root."
        )

    try:
        import gspread
        from oauth2client.service_account import ServiceAccountCredentials

        # Authenticate with service account
        scope = [
            "https://spreadsheets.google.com/feeds",
            "https://www.googleapis.com/auth/drive",
        ]
        creds = ServiceAccountCredentials.from_json_keyfile_name(creds_path, scope)
        client = gspread.authorize(creds)

        # Try to open existing spreadsheet, or create new one
        spreadsheet_name = "Google Maps Business Data"
        try:
            spreadsheet = client.open(spreadsheet_name)
        except gspread.SpreadsheetNotFound:
            spreadsheet = client.create(spreadsheet_name)

        # Share with user
        spreadsheet.share(email, perm_type="user", role="writer")

        # Create or get worksheet
        worksheet_name = keyword[:100]  # Limit worksheet name length
        try:
            worksheet = spreadsheet.worksheet(worksheet_name)
            # Worksheet exists — append data
            existing_data = worksheet.get_all_values()
            start_row = len(existing_data) + 1
        except gspread.WorksheetNotFound:
            worksheet = spreadsheet.add_worksheet(title=worksheet_name, rows=100, cols=11)
            # Add headers
            headers = [
                "Sr No", "Business Name", "Address", "Phone Number", "Website",
                "Rating", "Total Reviews", "Google Maps Link", "Business Type",
                "Latitude", "Longitude"
            ]
            worksheet.append_row(headers)
            start_row = 2

        # Append business data
        for biz in businesses:
            row = [
                biz.get("sr_no", ""),
                biz.get("business_name", ""),
                biz.get("address", ""),
                biz.get("phone", ""),
                biz.get("website", ""),
                str(biz.get("rating", "")),
                str(biz.get("total_reviews", "")),
                biz.get("google_maps_link", ""),
                biz.get("business_type", ""),
                str(biz.get("latitude", "")),
                str(biz.get("longitude", "")),
            ]
            worksheet.append_row(row)

        sheet_url = spreadsheet.url
        logger.info(f"Data saved to Google Sheet: {sheet_url}")

        return JSONResponse(content={
            "success": True,
            "message": f"Data saved to Google Sheet and shared with {email}",
            "sheet_url": sheet_url,
        })

    except Exception as e:
        logger.error(f"Google Sheets error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to save to Google Sheet: {str(e)}")


# ──────────────────────────────────────────────
# Run with: uvicorn main:app --reload
# ──────────────────────────────────────────────
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
