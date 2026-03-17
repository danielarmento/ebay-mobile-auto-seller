# eBay Mobile Auto Seller

A mobile-friendly Flask app for creating eBay listing drafts locally and publishing them to eBay with the Inventory API.

## What it does
- Create listing drafts from a phone-friendly dashboard
- Save drafts in local SQLite
- Connect your eBay seller account with OAuth
- Publish fixed-price listings through eBay's Inventory API
- Keep draft and publish status visible in one place

## Stack
- Python 3.11+
- Flask
- SQLite
- eBay Inventory API
- Bootstrap-based responsive templates

## Repository structure
```text
.
├── app.py
├── config.py
├── db.py
├── requirements.txt
├── services/
│   └── ebay_client.py
├── static/
│   └── styles.css
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── listings.html
│   └── new_listing.html
├── uploads/
│   └── .gitkeep
├── .env.example
├── .gitignore
└── README.md
```

## 1) Clone and enter the repo
```bash
git clone https://github.com/YOUR_USERNAME/ebay-mobile-auto-seller.git
cd ebay-mobile-auto-seller
```

## 2) Create a virtual environment
### macOS / Linux
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Windows PowerShell
```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

## 3) Install dependencies
```bash
pip install -r requirements.txt
```

## 4) Add your environment variables
Copy the example file and fill in your real eBay values.

### macOS / Linux
```bash
cp .env.example .env
```

### Windows PowerShell
```powershell
Copy-Item .env.example .env
```

Then edit `.env`.

## 5) Run the app
```bash
python app.py
```

Open `http://127.0.0.1:5000`

## First-time eBay setup checklist
Before publishing works, your eBay developer account needs:
- OAuth app credentials
- A valid RuName / redirect URI
- An inventory location key
- Fulfillment, payment, and return business policy IDs
- At least one HTTPS image URL on each listing

## Suggested first commit
```bash
git init
git add .
git commit -m "Initial commit: mobile-friendly eBay auto seller"
```

## Suggested GitHub push
```bash
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/ebay-mobile-auto-seller.git
git push -u origin main
```

## Notes
- `.env` is ignored by git so your secrets stay local.
- `app.db` is ignored by git so your local drafts do not get committed.
- `uploads/` keeps a `.gitkeep` file so the folder exists in GitHub.

## Next good upgrades
- AI title and description generation
- Bulk draft import from CSV
- Image hosting integration for HTTPS image URLs
- Background job queue for publish retries
