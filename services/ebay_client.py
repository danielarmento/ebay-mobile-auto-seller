from __future__ import annotations

import base64
import json
import secrets
import urllib.parse
from dataclasses import dataclass
from typing import Any

import requests
from flask import session

from config import Config
from db import get_setting, set_setting

cfg = Config()


class EbayApiError(Exception):
    pass


@dataclass
class PublishResult:
    offer_id: str
    listing_id: str | None
    response: dict[str, Any]


class EbayClient:
    def __init__(self):
        self.api_base = cfg.api_base
        self.auth_base = cfg.auth_base

    def _basic_auth_header(self) -> dict[str, str]:
        creds = f"{cfg.EBAY_CLIENT_ID}:{cfg.EBAY_CLIENT_SECRET}".encode()
        return {"Authorization": f"Basic {base64.b64encode(creds).decode()}"}

    def connect_url(self) -> str:
        state = secrets.token_urlsafe(24)
        session["ebay_oauth_state"] = state
        params = {
            "client_id": cfg.EBAY_CLIENT_ID,
            "redirect_uri": cfg.EBAY_REDIRECT_URI_NAME,
            "response_type": "code",
            "scope": cfg.EBAY_SCOPES,
            "state": state,
        }
        return f"{self.auth_base}/oauth2/authorize?{urllib.parse.urlencode(params)}"

    def exchange_code(self, code: str) -> dict[str, Any]:
        res = requests.post(
            f"{self.auth_base}/identity/v1/oauth2/token",
            headers={
                **self._basic_auth_header(),
                "Content-Type": "application/x-www-form-urlencoded",
            },
            data={
                "grant_type": "authorization_code",
                "code": code,
                "redirect_uri": cfg.EBAY_REDIRECT_URI_NAME,
            },
            timeout=30,
        )
        data = self._handle_response(res)
        if "refresh_token" in data:
            set_setting("ebay_refresh_token", data["refresh_token"])
        set_setting("ebay_access_token", data["access_token"])
        return data

    def refresh_user_token(self) -> str:
        refresh_token = get_setting("ebay_refresh_token")
        if not refresh_token:
            raise EbayApiError("No stored refresh token. Connect your eBay account first.")
        res = requests.post(
            f"{self.auth_base}/identity/v1/oauth2/token",
            headers={
                **self._basic_auth_header(),
                "Content-Type": "application/x-www-form-urlencoded",
            },
            data={
                "grant_type": "refresh_token",
                "refresh_token": refresh_token,
                "scope": cfg.EBAY_SCOPES,
            },
            timeout=30,
        )
        data = self._handle_response(res)
        set_setting("ebay_access_token", data["access_token"])
        return data["access_token"]

    def _user_headers(self) -> dict[str, str]:
        access_token = get_setting("ebay_access_token")
        if not access_token:
            access_token = self.refresh_user_token()
        return {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
            "Accept": "application/json",
            "Content-Language": "en-US",
        }

    def _handle_response(self, response: requests.Response) -> dict[str, Any]:
        try:
            data = response.json() if response.text else {}
        except Exception:
            data = {"raw": response.text}
        if response.status_code >= 400:
            raise EbayApiError(json.dumps(data, indent=2))
        return data

    def create_or_replace_inventory_item(self, listing: dict[str, Any]) -> None:
        sku = listing["sku"]
        payload = {
            "availability": {"shipToLocationAvailability": {"quantity": int(listing["quantity"])}},
            "condition": listing.get("condition") or "USED_EXCELLENT",
            "product": {
                "title": listing["title"],
                "description": listing["description"],
                "imageUrls": listing.get("image_urls", []),
            },
        }
        res = requests.put(
            f"{self.api_base}/sell/inventory/v1/inventory_item/{urllib.parse.quote(sku)}",
            headers=self._user_headers(),
            json=payload,
            timeout=30,
        )
        self._handle_response(res)

    def create_offer(self, listing: dict[str, Any]) -> str:
        payload = {
            "sku": listing["sku"],
            "marketplaceId": cfg.EBAY_MARKETPLACE_ID,
            "format": "FIXED_PRICE",
            "availableQuantity": int(listing["quantity"]),
            "categoryId": str(listing.get("category_id") or cfg.DEFAULT_CATEGORY_ID),
            "merchantLocationKey": cfg.EBAY_MERCHANT_LOCATION_KEY,
            "listingDescription": listing["description"],
            "pricingSummary": {
                "price": {
                    "value": str(listing["price"]),
                    "currency": cfg.DEFAULT_CURRENCY,
                }
            },
            "listingPolicies": {
                "fulfillmentPolicyId": cfg.EBAY_FULFILLMENT_POLICY_ID,
                "paymentPolicyId": cfg.EBAY_PAYMENT_POLICY_ID,
                "returnPolicyId": cfg.EBAY_RETURN_POLICY_ID,
            },
        }
        res = requests.post(
            f"{self.api_base}/sell/inventory/v1/offer",
            headers={**self._user_headers(), "Content-Language": "en-US"},
            json=payload,
            timeout=30,
        )
        data = self._handle_response(res)
        return data["offerId"]

    def publish_offer(self, offer_id: str) -> PublishResult:
        res = requests.post(
            f"{self.api_base}/sell/inventory/v1/offer/{offer_id}/publish",
            headers=self._user_headers(),
            timeout=30,
        )
        data = self._handle_response(res)
        return PublishResult(offer_id=offer_id, listing_id=data.get("listingId"), response=data)
