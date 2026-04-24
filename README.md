# AI Web Scraper — Flask + React + ChromaDB RAG

## Project Structure

```
web_scraper_v2/
├── app.py               # Flask backend
├── scraper.py           # Core scraping + AI extraction
├── rag_store.py         # ChromaDB RAG storage
├── exporter.py          # CSV / JSON export
├── .env                 # Your API key
├── requirements.txt     # Python dependencies
└── frontend/            # React app
    ├── package.json
    ├── public/
    │   └── index.html
    └── src/
        ├── index.js
        ├── App.js
        └── components/
            ├── ScrapeForm.js
            ├── LogPanel.js
            ├── ResultsPanel.js
            └── RagPanel.js
```

---

## Setup

### Step 1 — Add your Groq API key

Open `.env` and paste your key:
```
GROQ_API_KEY=gsk_your_key_here
```

### Step 2 — Install Python dependencies

```bash
pip install -r requirements.txt
```

### Step 3 — Install and build React frontend

```bash
cd frontend
npm install
npm run build
cd ..
```

### Step 4 — Run the Flask server

```bash
python app.py
```

### Step 5 — Open browser

```
http://localhost:5000
```

---

## How to use

1. Paste a URL
2. Describe fields one per line
3. Click Start Extraction
4. After scraping, scroll down to the RAG section
5. Ask questions about your scraped data

---

## Test URLs

| URL | Fields |
|---|---|
| https://books.toscrape.com | Book title, Price, Star rating, Availability |
| https://quotes.toscrape.com | Quote text, Author, Tags |
| https://realpython.github.io/fake-jobs | Job title, Company, Location |
