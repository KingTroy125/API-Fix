import urllib.request
import urllib.parse
import json
import ssl

# SSL workaround for testing (consistent with fetch_offers1.py style)
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

BASE_URL = "http://localhost:3000/products"

continuation_token = None
total_products = 0
page = 1

seen_tokens = set()  # Prevent duplicate tokens

print(f"Starting fetch from {BASE_URL}...")

while True:
    # Ensure original parameters are always present
    params = {
        "limit": 5
    }

    if continuation_token:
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
            "Accept": "application/json",
            "User-Agent": "Mozilla/5.0"
        }
    )

    try:
        with urllib.request.urlopen(req, context=ctx) as response:
            data = json.loads(response.read().decode())

            products = data.get("products", [])
            total_products += len(products)

            print(f"[Page {page}] Fetched {len(products)} products. Total so far: {total_products}")

            for product in products:
                print(f"  id={product.get('id')} name={product.get('name')}")
                
            continuation_token = data.get("continuation_token")

            if not continuation_token:
                print("No continuation token returned. Pagination finished.")
                break

            page += 1

    except urllib.error.URLError as e:
        print(f"URL Error: {e.reason}")
        print("Is the server running? (npm start in continuation-token-demo)")
        break
    except Exception as e:
        print(f"An error occurred: {e}")
        break

print(f"\nDone. Total fetched: {total_products}")
