import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.getenv("FLASK_SECRET_KEY", "dev-secret")
    EBAY_ENV = os.getenv("EBAY_ENV", "sandbox").lower()
    EBAY_CLIENT_ID = os.getenv("EBAY_CLIENT_ID", "")
    EBAY_CLIENT_SECRET = os.getenv("EBAY_CLIENT_SECRET", "")
    EBAY_REDIRECT_URI_NAME = os.getenv("EBAY_REDIRECT_URI_NAME", "")
    EBAY_SCOPES = os.getenv(
        "EBAY_SCOPES",
        "https://api.ebay.com/oauth/api_scope/sell.inventory https://api.ebay.com/oauth/api_scope/sell.account",
    )
    EBAY_MARKETPLACE_ID = os.getenv("EBAY_MARKETPLACE_ID", "EBAY_US")
    EBAY_MERCHANT_LOCATION_KEY = os.getenv("EBAY_MERCHANT_LOCATION_KEY", "main-warehouse")
    EBAY_FULFILLMENT_POLICY_ID = os.getenv("EBAY_FULFILLMENT_POLICY_ID", "")
    EBAY_PAYMENT_POLICY_ID = os.getenv("EBAY_PAYMENT_POLICY_ID", "")
    EBAY_RETURN_POLICY_ID = os.getenv("EBAY_RETURN_POLICY_ID", "")
    DEFAULT_CURRENCY = os.getenv("DEFAULT_CURRENCY", "USD")
    DEFAULT_COUNTRY = os.getenv("DEFAULT_COUNTRY", "US")
    DEFAULT_CATEGORY_ID = os.getenv("DEFAULT_CATEGORY_ID", "15032")

    @property
    def auth_base(self):
        if self.EBAY_ENV == "production":
            return "https://auth.ebay.com"
        return "https://auth.sandbox.ebay.com"

    @property
    def api_base(self):
        if self.EBAY_ENV == "production":
            return "https://api.ebay.com"
        return "https://api.sandbox.ebay.com"
