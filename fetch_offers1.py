import urllib.request
import urllib.parse
import json
import ssl #Import the ssl module only for testing

# SSL workaround note for corporate proxy ONLY for testing
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

API_KEY = "" # API Key
BASE_URL = "https://marketplace-api.takealot.com/v1/offers"

continuation_token = None
total_offers = 0
item_count = None
page = 1

seen_tokens = set()  # Prevent duplicate tokens

while True:
    # Ensure original parameters are always present
    params = {
        "limit": 100,
        "include_count": "true"
    }

    if continuation_token:
        if continuation_token in seen_tokens:
            print("Duplicate token detected. Possible loop.")
            break

        seen_tokens.add(continuation_token)
        params["continuation_token"] = continuation_token

    # add the continuation token if it exists instead of overwriting
    #if continuation_token:
        #params["continuation_token"] = continuation_token
    
    url = BASE_URL + "?" + urllib.parse.urlencode(params) + "&expands=takealot_warehouse_stock"

    print(f"\n[Page {page}] GET {url}")

    req = urllib.request.Request(
        url,
        headers={
            "X-API-Key": API_KEY,
            "Accept": "application/json",
            "User-Agent": "Mozilla/5.0"
        }
    )

    try:
        # with urllib.request.urlopen(req) as response: # Note only used this for the ssl for python for testing only
        with urllib.request.urlopen(req, context=ctx) as response:
            data = json.loads(response.read().decode())

            if item_count is None:
                item_count = data.get("count")
                print(f"Total offers available: {item_count}")

            items = data.get("items", [])
            total_offers += len(items)

            print(f"[Page {page}] Fetched {len(items)} offers. Total so far: {total_offers}")

            for offer in items:
                print(
                    f"  offer_id={offer.get('offer_id')} "
                    f"sku={offer.get('sku')} "
                    f"status={offer.get('status')} "
                    f"title={offer.get('title', '')[:50]}"
                )
                
            continuation_token = data.get("continuation_token")

            # Detect pagination bug
            if not continuation_token: # If no continuation token is returned
                if item_count and total_offers < item_count: # If the total number of items is less than the number of items returned
                    print("Pagination ended early! Possible API bug detected.") # Print that the pagination ended early
                break # Breaks out of the retry loop

            page += 1 # Increment the page number

    except urllib.error.HTTPError as e: # Handle HTTP errors
        print(f"HTTP Error {e.code}") # Print the HTTP error code
        print(e.read().decode()) # Print the HTTP error message
        break # Breaks out of the retry loop

print(f"\nDone. item_count from API: {item_count}, total fetched: {total_offers}")