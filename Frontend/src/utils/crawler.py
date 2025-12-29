import json
import requests

KFC_COUPONS_API_URL = "https://olo-api.kfcclub.com.tw/menu/v1/QueryCoupons"

HEADERS = {
    "accept": "application/json, text/plain, */*",
    "content-type": "application/json",
    "user-agent": "Mozilla/5.0",
    "referer": "https://www.kfcclub.com.tw/",
    "origin": "https://www.kfcclub.com.tw",
}

def fetch_raw() -> dict:
    # Fetch raw payload from KFC API
    r = requests.post(KFC_COUPONS_API_URL, headers=HEADERS, json={}, timeout=20)
    r.raise_for_status()
    return r.json()

def to_coupons_schema(payload: dict) -> list[dict]:
    # Convert API payload to simplified schema
    rows = payload.get("Data") or []
    out = []
    for x in rows:
        out.append({
            "code": x.get("CouponCode"),
            "fcode": x.get("Fcode"),
            "price": int(x.get("Price") or 0),
            "items_raw": (x.get("Intro") or "").strip(),
            "category": x.get("Category") or "",
            "img": "https://kfcoosfs.kfcclub.com.tw/" + x.get("ImgNameNew") or "",
        })
    return out

def get_raw_coupons():
    payload = fetch_raw()

    if not payload.get("Success", False):
        raise RuntimeError(f"API error: {payload.get('Message')}")

    coupons = to_coupons_schema(payload)

    # Save to file
    with open("data/raw.json", "w", encoding="utf-8") as f:
        json.dump(coupons, f, ensure_ascii=False, indent=2)

    # print("saved -> coupons.json")

