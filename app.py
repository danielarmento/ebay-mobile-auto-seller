from __future__ import annotations

import json
import uuid
from pathlib import Path

from flask import Flask, flash, redirect, render_template, request, session, url_for

from config import Config
from db import get_listing, init_db, list_listings, save_listing, update_listing_after_publish
from services.ebay_client import EbayApiError, EbayClient

app = Flask(__name__)
app.config.from_object(Config())
UPLOADS = Path(__file__).resolve().parent / "uploads"
UPLOADS.mkdir(exist_ok=True)


def parse_image_urls(raw: str) -> list[str]:
    return [u.strip() for u in raw.splitlines() if u.strip()]


@app.route("/")
def index():
    stats = {"count": len(list_listings())}
    return render_template("index.html", stats=stats)


@app.route("/listings")
def listings():
    items = list_listings()
    for item in items:
        item["image_urls"] = json.loads(item["image_urls"] or "[]")
    return render_template("listings.html", items=items)


@app.route("/listings/new", methods=["GET", "POST"])
def new_listing():
    if request.method == "POST":
        sku = request.form.get("sku") or f"sku-{uuid.uuid4().hex[:12]}"
        payload = {
            "title": request.form["title"].strip(),
            "description": request.form["description"].strip(),
            "price": float(request.form["price"]),
            "quantity": int(request.form.get("quantity", 1)),
            "category_id": request.form.get("category_id") or app.config["DEFAULT_CATEGORY_ID"],
            "condition": request.form.get("condition") or "USED_EXCELLENT",
            "sku": sku,
            "image_urls": parse_image_urls(request.form.get("image_urls", "")),
            "status": "draft",
        }
        listing_id = save_listing(payload)
        flash(f"Draft saved as listing #{listing_id}.", "success")
        if request.form.get("submit_action") == "save_and_publish":
            return redirect(url_for("publish_listing", listing_id=listing_id))
        return redirect(url_for("listings"))
    return render_template("new_listing.html")


@app.route("/connect/ebay")
def connect_ebay():
    client = EbayClient()
    return redirect(client.connect_url())


@app.route("/oauth/ebay/callback")
def ebay_callback():
    if request.args.get("state") != session.get("ebay_oauth_state"):
        flash("OAuth state mismatch. Try connecting again.", "danger")
        return redirect(url_for("index"))
    code = request.args.get("code")
    if not code:
        flash("Missing authorization code from eBay.", "danger")
        return redirect(url_for("index"))
    try:
        EbayClient().exchange_code(code)
        flash("eBay account connected.", "success")
    except EbayApiError as exc:
        flash(f"Could not connect eBay: {exc}", "danger")
    return redirect(url_for("index"))


@app.route("/publish/<int:listing_id>")
def publish_listing(listing_id: int):
    item = get_listing(listing_id)
    if not item:
        flash("Listing not found.", "warning")
        return redirect(url_for("listings"))
    item["image_urls"] = json.loads(item["image_urls"] or "[]")
    try:
        client = EbayClient()
        client.create_or_replace_inventory_item(item)
        offer_id = client.create_offer(item)
        result = client.publish_offer(offer_id)
        update_listing_after_publish(listing_id, result.offer_id, result.listing_id, "published")
        flash(f"Published to eBay. Offer {result.offer_id} listing {result.listing_id or 'created'}.", "success")
    except EbayApiError as exc:
        flash(f"Publish failed: {exc}", "danger")
    return redirect(url_for("listings"))


@app.route("/health")
def health():
    return {"ok": True}


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
