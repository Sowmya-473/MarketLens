MarketLens — Figma Design Prompt
App type: Financial data dashboard (web, desktop-first)
Vibe: Clean fintech — think Robinhood meets Linear. Light, airy, confident. Not corporate.

Design System

Background: #FAFAF9 warm off-white, never pure white
Cards: #FFFFFF with 1px border #EBEBEB, 16px radius, subtle shadow 0 2px 12px rgba(0,0,0,0.06)
Primary accent: #6366F1 indigo
Bullish green: #10B981 with #F0FDF4 background tint
Bearish red: #F43F5E with #FFF1F2 background tint
Text primary: #111827, Text muted: #9CA3AF
Font: DM Sans (headers bold 600-700, body 400-500) — clean, modern, not robotic


Sidebar — 240px fixed

Logo top left: "MarketLens" in bold #111827 + small ✦ in indigo
Tagline: "Sentiment Intelligence" in 10px uppercase muted
Nav items: icon + label, selected state = indigo left border + indigo text + very light indigo bg
Nav items: Overview, News Feed, Sentiment Trends, Predictions, Try It Yourself
Bottom section: coverage stats (17,571 articles, date range) + model badge ("XGBoost · 55.1%")


Page 1 — Overview
Top row — 4 metric cards, full width, generous padding:

Each card: large number (32px bold), label below in muted, small delta badge (green/red pill)
Cards: Articles Analyzed 17,571 · CV Accuracy 55.1% · Features 46 · Tickers 7

Sentiment Heatmap section:

Section title 24px bold + muted subtitle
Heatmap: clean cells, NO NaN — fill missing days with neutral gray #F3F4F6
Colors: #10B981 green for positive → #F3F4F6 neutral → #F43F5E rose for negative
Enough cell padding that numbers are readable, only show values on hover tooltip

Today's Signals — 7 stock cards in a row:

Each card: ticker name bold 18px, company name muted below
Big directional arrow ↑ or ↓ in green/red, 40px
Confidence % below in colored pill
Card border-top 3px in green or red for instant visual scan

How It Works — 5 pipeline steps horizontal:

Icon (emoji or outlined icon) + step name bold + 1 line description
Connected by subtle dotted arrow between steps


Page 2 — News Feed

Filter bar: Ticker dropdown + Sentiment dropdown, clean and minimal
Summary pills row: ✓ 142 Positive ✗ 67 Negative ~ 89 Neutral
Article cards:

Left colored border (3px) matching sentiment
Ticker chip top left (indigo bg), sentiment pill + score, date top right
Headline in 15px medium weight, source in muted below
Generous padding, clear hierarchy




Page 3 — Sentiment Trends

Ticker selector as a segmented tab control (not dropdown) — all 7 tickers visible
3-panel stacked chart:

Panel 1 (50%): price line chart, area fill with ticker's accent color at 10% opacity
Panel 2 (30%): sentiment bar chart, green/red bars + dotted 7-day rolling average line
Panel 3 (20%): article volume bars in soft indigo


Correlation card below: big number + direction label


Page 4 — Predictions

Market mood bar at top: full-width gradient bar showing bullish/bearish split
2-column grid of prediction cards (large, breathing room):

Ticker + company name
Big ↑ UP or ↓ DOWN badge in colored pill, right side
3 mini stats below: Confidence · Sentiment Score · RSI
Thin progress bar for signal strength


Disclaimer banner at bottom in soft purple tint


Page 5 — Try It Yourself

Large textarea, placeholder text in muted
Big primary CTA button: indigo gradient, Analyze Sentiment
Result card (appears after submit):

Huge label: Positive / Negative / Neutral in 48px serif font
Confidence percentage below
3-bar chart showing probability breakdown
Trading signal card: Bullish Signal ↑ with score


Right column: example headlines list in soft indigo text


General rules:

Lots of whitespace — content should breathe
No dark backgrounds anywhere
Rounded corners everywhere (12-20px)
Charts have no border, just float on the white card
Every number should be large and easy to scan at a glance
Mobile-friendly layout is a bonus but desktop-first


Once you're done in Figma, share the design and I'll convert it directly into Streamlit code that matches it pixel-for-pixel. 🌸