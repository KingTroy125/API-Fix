import urllib.request
import urllib.parse
import json
import ssl #Import the ssl module only for testing for the corporate proxy certs, not needed for production

API_KEY = "" # API Key
BASE_URL = "https://marketplace-api.takealot.com/v1/returns"

date_from = "2026-03-26"
date_to = "2026-04-14"

continuation_token = None
total_items = 0 # Added total items tracking for debugging
page = 1 # Added page tracking for debugging
max_retries = 3 # Added retry logic for 500 errors

seen_tokens = set() # Prevent infinite loops for duplicate tokens

#SSL workaround note for corporate proxy ONLY for testing
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

while True:
    params = {
        "return_date__gte": date_from,
        "return_date__lte": date_to,
        "limit": 50
    }
    # if continuation_token:
        # params["continuation_token"] = continuation_token

    if continuation_token:
        # Detect duplicate token
        if continuation_token in seen_tokens:
            print("Duplicate token detected. Possible loop.")
            break

        seen_tokens.add(continuation_token)

        params["continuation_token"] = continuation_token

    url = BASE_URL + "?" + urllib.parse.urlencode(params)
    print(f"\n[Page {page}] GET {url}")

    req = urllib.request.Request(
        url,
        headers={
            "X-API-Key": API_KEY,
            "Accept": "application/json",
            "User-Agent": "Mozilla/5.0"
        }
    )

    retries = 0 # Added retry logic

    while retries < max_retries:
        try:
            # with urllib.request.urlopen(req) as response: // Note only used this for the ssl for python for testing only
            with urllib.request.urlopen(req, context=ctx) as response:
                data = json.loads(response.read().decode()) # Decode the response and load the JSON data

                items = data.get("items", []) # Get the items from the response
                print(f"Fetched {len(items)} items")
                
                # Get next continuation token
                continuation_token = data.get("continuation_token")

                if not continuation_token:
                    print("No continuation token returned.")
                    break # Breaks out of the retry loop

                #page += 1
                #break # Breaks out of the retry loop

        except urllib.error.HTTPError as e:
            print("HTTP error:", e.code)
            print(e.read().decode())
            break

    if retries == max_retries:
        print("Max retries reached. Stopping.")
        break

    if not continuation_token:
        break

print("Done")