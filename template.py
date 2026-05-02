# template.py — Website HTML/CSS/JS generator for SRE Pulse
# Returns a complete self-contained HTML page as a string


def _build_card(article: dict) -> str:
    cat_slug = article["category"].lower().replace(" ", "-")
    fav_html = ""
    if article.get("favicon"):
        fav_html = (
            f'<img class="fav" src="{article["favicon"]}" '
            f'onerror="this.style.display=\'none\'" alt="" />'
        )
    return f"""\
<article class="card" data-cat="{cat_slug}">
  <div class="card-top">
    <span class="cat-badge">{article["category"]}</span>
    <span class="card-date">{article["date"]}</span>
  </div>
  <h2 class="card-title">
    <a href="{article["url"]}" target="_blank" rel="noopener noreferrer">
      {article["title"]}
    </a>
  </h2>
  <p class="card-desc">{article["description"]}</p>
  <div class="card-foot">
    {fav_html}
    <span class="src-name">{article["source"]}</span>
    <a class="read-btn" href="{article["url"]}" target="_blank" rel="noopener noreferrer">
      Read →
    </a>
  </div>
</article>"""


def render(articles: list, last_updated: str, total: int) -> str:
    # Build cards HTML
    cards_html = "\n".join(_build_card(a) for a in articles)
    if not cards_html:
        cards_html = '<div class="empty">No articles found. Try again later.</div>'

    # Count per category for filter buttons
    counts: dict = {}
    for a in articles:
        counts[a["category"]] = counts.get(a["category"], 0) + 1

    def fbtn(label: str, slug: str, count: int) -> str:
        return (
            f'<button class="fbtn" data-filter="{slug}">'
            f'{label} <em>{count}</em></button>'
        )

    filter_html = (
        f'<button class="fbtn active" data-filter="all">All <em>{total}</em></button>\n'
        + fbtn("Google SRE", "google-sre", counts.get("Google SRE", 0)) + "\n"
        + fbtn("Engineering Blogs", "engineering-blogs", counts.get("Engineering Blogs", 0)) + "\n"
        + fbtn("Industry News", "industry-news", counts.get("Industry News", 0))
    )

    source_count = 12

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <meta name="description" content="SRE Pulse — hourly-updated Site Reliability Engineering news from top engineering blogs." />
  <title>SRE Pulse | SRE News &amp; Updates</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600;700&family=IBM+Plex+Sans:wght@300;400;500;600&display=swap" rel="stylesheet" />
  <style>
    /* ── Reset & tokens ────────────────────────────────────── */
    *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html {{ scroll-behavior: smooth; }}
    :root {{
      --bg:       #0d1117;
      --card:     #161b22;
      --card-h:   #1c2430;
      --border:   #21262d;
      --accent:   #00d4aa;
      --acc-a:    #00d4aa18;
      --acc-b:    #00d4aa44;
      --txt:      #e6edf3;
      --txt2:     #8b949e;
      --txt3:     #484f58;
      --nav-h:    60px;
      --radius:   4px;
    }}

    /* ── Base ──────────────────────────────────────────────── */
    body {{
      font-family: 'IBM Plex Sans', sans-serif;
      background: var(--bg);
      color: var(--txt);
      min-height: 100vh;
      overflow-x: hidden;
    }}

    /* subtle dot grid */
    body::before {{
      content: '';
      position: fixed; inset: 0;
      background-image: radial-gradient(var(--border) 1px, transparent 1px);
      background-size: 26px 26px;
      opacity: 0.5;
      pointer-events: none;
      z-index: 0;
    }}

    /* ── Navbar ────────────────────────────────────────────── */
    nav {{
      position: sticky; top: 0; z-index: 200;
      height: var(--nav-h);
      background: rgba(13,17,23,0.92);
      backdrop-filter: blur(16px);
      -webkit-backdrop-filter: blur(16px);
      border-bottom: 1px solid var(--border);
      display: flex; align-items: center;
      justify-content: space-between;
      padding: 0 1.75rem;
      gap: 1rem;
    }}
    .nav-left {{ display: flex; align-items: center; gap: 0.75rem; }}
    .logo {{
      font-family: 'IBM Plex Mono', monospace;
      font-size: 1.1rem; font-weight: 700;
      color: var(--accent); letter-spacing: 0.08em;
      text-decoration: none;
    }}
    .live-badge {{
      display: inline-flex; align-items: center; gap: 0.3rem;
      font-family: 'IBM Plex Mono', monospace;
      font-size: 0.58rem; font-weight: 700;
      letter-spacing: 0.15em; text-transform: uppercase;
      color: var(--accent);
      background: var(--acc-a);
      border: 1px solid var(--acc-b);
      padding: 0.15rem 0.45rem;
      border-radius: 2px;
    }}
    .live-dot {{
      width: 6px; height: 6px; border-radius: 50%;
      background: var(--accent);
      animation: pulse 2s ease-in-out infinite;
    }}
    @keyframes pulse {{
      0%, 100% {{ opacity: 1; transform: scale(1); }}
      50%       {{ opacity: 0.3; transform: scale(0.75); }}
    }}
    .nav-right {{ display: flex; align-items: center; gap: 1rem; flex-shrink: 0; }}
    .nav-ts {{
      font-family: 'IBM Plex Mono', monospace;
      font-size: 0.65rem; color: var(--txt3);
      white-space: nowrap;
    }}
    .nav-ts span {{ color: var(--txt2); }}
    .gh-link {{
      display: flex; align-items: center; gap: 0.35rem;
      font-family: 'IBM Plex Mono', monospace;
      font-size: 0.7rem; color: var(--txt2);
      text-decoration: none;
      border: 1px solid var(--border);
      padding: 0.3rem 0.65rem; border-radius: var(--radius);
      transition: all 0.2s;
      white-space: nowrap;
    }}
    .gh-link:hover {{ color: var(--accent); border-color: var(--acc-b); background: var(--acc-a); }}
    @media (max-width: 600px) {{
      .nav-ts {{ display: none; }}
      nav {{ padding: 0 1rem; }}
    }}

    /* ── Hero ──────────────────────────────────────────────── */
    .hero {{
      position: relative; z-index: 1;
      text-align: center;
      padding: 3.5rem 1.5rem 2rem;
      animation: fadeUp 0.5s ease both;
    }}
    .eyebrow {{
      font-family: 'IBM Plex Mono', monospace;
      font-size: 0.62rem; letter-spacing: 0.25em;
      text-transform: uppercase; color: var(--accent);
      margin-bottom: 0.85rem;
    }}
    .hero h1 {{
      font-family: 'IBM Plex Mono', monospace;
      font-size: clamp(1.8rem, 4.5vw, 3rem);
      font-weight: 700; line-height: 1.1;
      margin-bottom: 0.85rem;
    }}
    .hero h1 .hl {{ color: var(--accent); }}
    .hero-sub {{
      font-size: 0.92rem; color: var(--txt2);
      max-width: 480px; margin: 0 auto 1.6rem;
      line-height: 1.65;
    }}
    .stats {{
      display: flex; justify-content: center;
      gap: 2.5rem; flex-wrap: wrap;
    }}
    .stat-val {{
      font-family: 'IBM Plex Mono', monospace;
      font-size: 1.5rem; font-weight: 700;
      color: var(--accent);
    }}
    .stat-lbl {{
      font-size: 0.62rem; color: var(--txt3);
      letter-spacing: 0.1em; text-transform: uppercase;
      margin-top: 0.2rem;
    }}

    /* ── Filter bar ────────────────────────────────────────── */
    .filter-bar {{
      position: relative; z-index: 1;
      display: flex; justify-content: center; flex-wrap: wrap;
      gap: 0.4rem; padding: 1.2rem 1.5rem;
      animation: fadeUp 0.5s 0.1s ease both;
    }}
    .fbtn {{
      font-family: 'IBM Plex Mono', monospace;
      font-size: 0.68rem; font-weight: 600;
      letter-spacing: 0.04em;
      color: var(--txt2); background: transparent;
      border: 1px solid var(--border);
      padding: 0.4rem 0.9rem; border-radius: var(--radius);
      cursor: pointer; transition: all 0.18s;
      display: flex; align-items: center; gap: 0.4rem;
    }}
    .fbtn:hover {{ color: var(--txt); border-color: var(--txt3); }}
    .fbtn.active {{
      color: var(--accent);
      border-color: var(--accent);
      background: var(--acc-a);
    }}
    .fbtn em {{
      font-style: normal; font-size: 0.6rem;
      color: var(--txt3); background: var(--border);
      padding: 0.05rem 0.3rem; border-radius: 8px;
    }}
    .fbtn.active em {{ color: var(--accent); background: var(--acc-b); }}

    /* ── Grid ──────────────────────────────────────────────── */
    .grid-wrap {{
      position: relative; z-index: 1;
      max-width: 1360px; margin: 0 auto;
      padding: 0 1.25rem 4rem;
    }}
    .grid {{
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 1px;
      background: var(--border);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      overflow: hidden;
    }}
    @media (max-width: 1040px) {{ .grid {{ grid-template-columns: repeat(2, 1fr); }} }}
    @media (max-width: 640px)  {{
      .grid {{ grid-template-columns: 1fr; }}
      .grid-wrap {{ padding: 0 0 3rem; }}
    }}

    /* ── Card ──────────────────────────────────────────────── */
    .card {{
      background: var(--card);
      padding: 1.3rem;
      display: flex; flex-direction: column; gap: 0.65rem;
      transition: background 0.18s, transform 0.18s, box-shadow 0.18s;
      animation: fadeUp 0.45s ease both;
    }}
    .card:hover {{
      background: var(--card-h);
      transform: translateY(-2px);
      box-shadow: 0 6px 24px rgba(0,0,0,0.5), 0 0 0 1px var(--acc-b);
      position: relative; z-index: 2;
    }}
    .card.hidden {{ display: none !important; }}

    /* stagger animation */
    .card:nth-child(1)  {{ animation-delay: 0.04s; }}
    .card:nth-child(2)  {{ animation-delay: 0.08s; }}
    .card:nth-child(3)  {{ animation-delay: 0.12s; }}
    .card:nth-child(4)  {{ animation-delay: 0.16s; }}
    .card:nth-child(5)  {{ animation-delay: 0.20s; }}
    .card:nth-child(6)  {{ animation-delay: 0.24s; }}
    .card:nth-child(7)  {{ animation-delay: 0.28s; }}
    .card:nth-child(8)  {{ animation-delay: 0.32s; }}
    .card:nth-child(9)  {{ animation-delay: 0.36s; }}
    .card:nth-child(10) {{ animation-delay: 0.40s; }}
    .card:nth-child(n+11) {{ animation-delay: 0.44s; }}

    .card-top {{
      display: flex; align-items: center;
      justify-content: space-between; gap: 0.5rem;
    }}
    .cat-badge {{
      font-family: 'IBM Plex Mono', monospace;
      font-size: 0.56rem; font-weight: 700;
      letter-spacing: 0.14em; text-transform: uppercase;
      color: var(--accent); background: var(--acc-a);
      border: 1px solid var(--acc-b);
      padding: 0.12rem 0.42rem; border-radius: 2px;
      white-space: nowrap;
    }}
    .card-date {{
      font-family: 'IBM Plex Mono', monospace;
      font-size: 0.6rem; color: var(--txt3);
      white-space: nowrap;
    }}
    .card-title {{
      font-family: 'IBM Plex Mono', monospace;
      font-size: 0.85rem; font-weight: 600;
      line-height: 1.45;
    }}
    .card-title a {{
      color: var(--txt); text-decoration: none;
      transition: color 0.15s;
    }}
    .card-title a:hover {{ color: var(--accent); }}
    .card-desc {{
      font-size: 0.78rem; color: var(--txt2);
      line-height: 1.65; flex-grow: 1;
    }}
    .card-foot {{
      display: flex; align-items: center; gap: 0.4rem;
      padding-top: 0.65rem;
      border-top: 1px solid var(--border);
      margin-top: auto;
    }}
    .fav {{
      width: 13px; height: 13px;
      object-fit: contain; border-radius: 2px;
      opacity: 0.65; flex-shrink: 0;
    }}
    .src-name {{
      font-family: 'IBM Plex Mono', monospace;
      font-size: 0.67rem; color: var(--txt3);
      flex-grow: 1; overflow: hidden;
      text-overflow: ellipsis; white-space: nowrap;
    }}
    .read-btn {{
      font-family: 'IBM Plex Mono', monospace;
      font-size: 0.66rem; color: var(--accent);
      text-decoration: none; opacity: 0.65;
      transition: opacity 0.15s; white-space: nowrap;
      flex-shrink: 0;
    }}
    .read-btn:hover {{ opacity: 1; }}

    /* empty state */
    .empty {{
      grid-column: 1 / -1;
      padding: 3rem; text-align: center;
      font-family: 'IBM Plex Mono', monospace;
      font-size: 0.8rem; color: var(--txt3);
    }}

    /* ── Footer ────────────────────────────────────────────── */
    footer {{
      position: relative; z-index: 1;
      border-top: 1px solid var(--border);
      padding: 1.6rem 2rem; text-align: center;
      font-family: 'IBM Plex Mono', monospace;
      font-size: 0.65rem; color: var(--txt3);
      line-height: 2;
    }}
    footer a {{ color: var(--accent); text-decoration: none; }}
    footer a:hover {{ text-decoration: underline; }}

    /* ── Back to top ───────────────────────────────────────── */
    #top-btn {{
      position: fixed; bottom: 1.5rem; right: 1.5rem;
      z-index: 300;
      font-family: 'IBM Plex Mono', monospace;
      font-size: 0.66rem;
      color: var(--txt2); background: var(--card);
      border: 1px solid var(--border);
      padding: 0.42rem 0.65rem; border-radius: var(--radius);
      cursor: pointer;
      opacity: 0; pointer-events: none;
      transition: opacity 0.25s, color 0.2s, border-color 0.2s;
    }}
    #top-btn.visible {{ opacity: 1; pointer-events: all; }}
    #top-btn:hover {{ color: var(--accent); border-color: var(--acc-b); }}

    /* ── Animations ────────────────────────────────────────── */
    @keyframes fadeUp {{
      from {{ opacity: 0; transform: translateY(16px); }}
      to   {{ opacity: 1; transform: translateY(0); }}
    }}
  </style>
</head>
<body>

<!-- NAVBAR -->
<nav>
  <div class="nav-left">
    <a class="logo" href="#">SRE PULSE</a>
    <span class="live-badge">
      <span class="live-dot"></span>LIVE
    </span>
  </div>
  <div class="nav-right">
    <span class="nav-ts">Updated: <span>{last_updated}</span></span>
    <a class="gh-link"
       href="https://github.com/TejendraSinghDhiman/SRE-News-and-updates"
       target="_blank" rel="noopener noreferrer">
      <svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor">
        <path d="M12 0C5.37 0 0 5.37 0 12c0 5.31 3.435 9.795 8.205
          11.385.6.105.825-.255.825-.57 0-.285-.015-1.23-.015-2.235
          -3.015.555-3.795-.735-4.035-1.41-.135-.345-.72-1.41-1.23-1.695
          -.42-.225-1.02-.78-.015-.795.945-.015 1.62.87 1.845 1.23
          1.08 1.815 2.805 1.305 3.495.99.105-.78.42-1.305.765-1.605
          -2.67-.3-5.46-1.335-5.46-5.925 0-1.305.465-2.385 1.23-3.225
          -.12-.3-.54-1.53.12-3.18 0 0 1.005-.315 3.3 1.23.96-.27
          1.98-.405 3-.405s2.04.135 3 .405c2.295-1.56 3.3-1.23 3.3-1.23
          .66 1.65.24 2.88.12 3.18.765.84 1.23 1.905 1.23 3.225
          0 4.605-2.805 5.625-5.475 5.925.435.375.81 1.095.81 2.22
          0 1.605-.015 2.895-.015 3.3 0 .315.225.69.825.57
          A12.02 12.02 0 0024 12c0-6.63-5.37-12-12-12z"/>
      </svg>
      GitHub
    </a>
  </div>
</nav>

<!-- HERO -->
<header class="hero">
  <p class="eyebrow">// auto-updated every hour &nbsp;·&nbsp; {source_count} sources</p>
  <h1>SRE <span class="hl">News</span> &amp; Updates</h1>
  <p class="hero-sub">
    The latest Site Reliability Engineering articles, maturity updates,
    and best practices — collected automatically from top engineering blogs
    and updated every hour.
  </p>
  <div class="stats">
    <div>
      <div class="stat-val">{total}</div>
      <div class="stat-lbl">Articles</div>
    </div>
    <div>
      <div class="stat-val">{source_count}</div>
      <div class="stat-lbl">Sources</div>
    </div>
    <div>
      <div class="stat-val">1hr</div>
      <div class="stat-lbl">Refresh</div>
    </div>
  </div>
</header>

<!-- FILTER BAR -->
<div class="filter-bar">
  {filter_html}
</div>

<!-- ARTICLE GRID -->
<main class="grid-wrap">
  <div class="grid" id="grid">
    {cards_html}
  </div>
</main>

<!-- FOOTER -->
<footer>
  Auto-generated by SRE Pulse &nbsp;·&nbsp;
  Updated every hour &nbsp;·&nbsp;
  <a href="https://github.com/TejendraSinghDhiman/SRE-News-and-updates"
     target="_blank" rel="noopener noreferrer">GitHub</a>
  &nbsp;·&nbsp; {last_updated}
</footer>

<!-- BACK TO TOP -->
<button id="top-btn" onclick="window.scrollTo({{top:0,behavior:'smooth'}})">
  ↑ TOP
</button>

<script>
  // ── Filter buttons ──────────────────────────────────────────
  const btns  = document.querySelectorAll('.fbtn');
  const cards = document.querySelectorAll('.card');

  btns.forEach(btn => {{
    btn.addEventListener('click', () => {{
      btns.forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      const f = btn.dataset.filter;
      cards.forEach(c => {{
        c.classList.toggle('hidden', f !== 'all' && c.dataset.cat !== f);
      }});
    }});
  }});

  // ── Back to top ─────────────────────────────────────────────
  const topBtn = document.getElementById('top-btn');
  window.addEventListener('scroll', () => {{
    topBtn.classList.toggle('visible', window.scrollY > 380);
  }});
</script>

</body>
</html>"""
