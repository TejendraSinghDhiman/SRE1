# SRE News & Updates

[![Update SRE News Site](https://github.com/TejendraSinghDhiman/SRE-News-and-updates/actions/workflows/deploy.yml/badge.svg)](https://github.com/TejendraSinghDhiman/SRE-News-and-updates/actions/workflows/deploy.yml)

**🌐 Live site → https://tejendraSinghDhiman.github.io/SRE-News-and-updates**

Automatically collects the latest Site Reliability Engineering news from
12 curated sources and updates the website every hour via GitHub Actions.
No server required — runs on GitHub Pages for free.

---

## Run On Your Windows PC

**Step 1** — Install Python (if not already installed)
- Download from https://www.python.org/downloads/
- During installation, tick **"Add Python to PATH"** ✅

**Step 2** — Double-click `run.bat`
- It installs dependencies, fetches the news, and opens the site automatically

**Step 3** — The website opens in your browser
- To refresh the news, just double-click `run.bat` again

---

## Run Manually (Command Prompt)

```cmd
cd SRE-News-and-updates
pip install -r requirements.txt
python fetch_news.py
```

Then open `index.html` in your browser.

---

## Publish to GitHub Pages (One-Time Setup)

**Step 1** — Push all files to your GitHub repo (see upload guide below)

**Step 2** — Enable GitHub Pages
```
Your repo → Settings → Pages
  Source : Deploy from a branch
  Branch : main
  Folder : / (root)
→ Save
```

**Step 3** — Trigger the first run
```
Your repo → Actions → Update SRE News Site → Run workflow
```

**Step 4** — View your live site
```
https://tejendraSinghDhiman.github.io/SRE-News-and-updates
```

After this, the site updates automatically every hour. No action needed.

---

## How Often It Updates

| Trigger | When |
|---|---|
| Automatic | Every hour (00:00, 01:00, 02:00 … UTC) |
| On push | Whenever you push changes to main |
| Manual | Actions → Update SRE News Site → Run workflow |

---

## Add More News Sources

Edit `sources.py` — add a new entry to `RSS_FEEDS`:

```python
{
    "name": "Your Source Name",
    "url": "https://example.com/feed/",
    "category": "Engineering Blogs",   # or "Google SRE" or "Industry News"
    "favicon": "https://example.com/favicon.ico",
},
```

Then run `run.bat` or push the change — done.

---

## File Structure

| File | Purpose |
|---|---|
| `fetch_news.py` | Fetches news and builds `index.html` |
| `sources.py` | List of RSS feeds and keywords |
| `template.py` | Website HTML/CSS/JS design |
| `requirements.txt` | Python dependencies |
| `run.bat` | Windows launcher (double-click to run) |
| `index.html` | Generated website (do not edit manually) |
| `.nojekyll` | Tells GitHub Pages not to process files |
| `.github/workflows/deploy.yml` | Hourly automation |

---

## Troubleshooting

| Problem | Fix |
|---|---|
| `ModuleNotFoundError` | Run: `pip install -r requirements.txt` |
| `python` not recognised | Reinstall Python and tick "Add to PATH" |
| `index.html` not opening | Find it in File Explorer and double-click it |
| Website shows README on GitHub | Pages must be set to `main` branch, `/ (root)` |
| No articles showing | Check internet connection and run again |
| GitHub Actions failing | Click the red ❌ step in Actions to read the error |
| Site not updating on GitHub | Check Actions tab — workflow may have failed |
