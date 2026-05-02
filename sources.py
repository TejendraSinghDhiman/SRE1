# sources.py — News sources configuration for SRE Pulse
# Edit RSS_FEEDS to add or remove news sources

RSS_FEEDS = [
    {
        "name": "Google SRE Blog",
        "url": "https://sre.google/feeds/posts/default",
        "category": "Google SRE",
        "favicon": "https://sre.google/favicon.ico",
    },
    {
        "name": "InfoQ",
        "url": "https://www.infoq.com/feed/",
        "category": "Industry News",
        "favicon": "https://www.infoq.com/favicon.ico",
    },
    {
        "name": "Medium — SRE",
        "url": "https://medium.com/feed/tag/site-reliability-engineering",
        "category": "Industry News",
        "favicon": "https://medium.com/favicon.ico",
    },
    {
        "name": "The New Stack",
        "url": "https://thenewstack.io/feed/",
        "category": "Industry News",
        "favicon": "https://thenewstack.io/favicon.ico",
    },
    {
        "name": "AWS DevOps Blog",
        "url": "https://aws.amazon.com/blogs/devops/feed/",
        "category": "Engineering Blogs",
        "favicon": "https://aws.amazon.com/favicon.ico",
    },
    {
        "name": "Spotify Engineering",
        "url": "https://engineering.atspotify.com/feed/",
        "category": "Engineering Blogs",
        "favicon": "https://engineering.atspotify.com/favicon.ico",
    },
    {
        "name": "Netflix Tech Blog",
        "url": "https://netflixtechblog.com/feed",
        "category": "Engineering Blogs",
        "favicon": "https://netflixtechblog.com/favicon.ico",
    },
    {
        "name": "SRE Weekly",
        "url": "https://sreweekly.com/feed/",
        "category": "Industry News",
        "favicon": "https://sreweekly.com/favicon.ico",
    },
    {
        "name": "PagerDuty Blog",
        "url": "https://www.pagerduty.com/blog/feed/",
        "category": "Industry News",
        "favicon": "https://www.pagerduty.com/favicon.ico",
    },
    {
        "name": "Datadog Blog",
        "url": "https://www.datadoghq.com/blog/feed/",
        "category": "Engineering Blogs",
        "favicon": "https://www.datadoghq.com/favicon.ico",
    },
    {
        "name": "Grafana Blog",
        "url": "https://grafana.com/blog/index.xml",
        "category": "Engineering Blogs",
        "favicon": "https://grafana.com/favicon.ico",
    },
    {
        "name": "Honeycomb Blog",
        "url": "https://www.honeycomb.io/blog/feed/",
        "category": "Engineering Blogs",
        "favicon": "https://www.honeycomb.io/favicon.ico",
    },
]

SCRAPED_SOURCES = [
    {
        "name": "Google SRE Resources",
        "url": "https://sre.google/resources/",
        "category": "Google SRE",
        "favicon": "https://sre.google/favicon.ico",
        "base_url": "https://sre.google",
    },
]

# Keywords — article must contain at least one (case-insensitive)
RELEVANCE_KEYWORDS = [
    "sre",
    "site reliability",
    "error budget",
    "slo",
    "sli",
    "toil",
    "observability",
    "incident",
    "on-call",
    "runbook",
    "chaos engineering",
    "platform engineering",
    "postmortem",
    "golden signals",
    "resilience",
    "devops",
    "monitoring",
    "alerting",
    "kubernetes",
    "reliability",
    "availability",
]

MAX_ARTICLES = 60
MAX_DESCRIPTION_LENGTH = 250
REQUEST_TIMEOUT = 10
BOT_UA = "SRE-News-Bot/1.0 (+https://github.com/TejendraSinghDhiman/SRE-News-and-updates)"
