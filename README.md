# DropClock: multilingual launch site

Static multilingual site generator for game launch preparation: unlock countdowns, storage calculators, download help and PS5 SSD guidance.

Currently focused on a featured title (GTA 6) with a growing multi-game catalog foundation.

Languages: English (root), German, French, Spanish, Italian, Polish, Dutch and Arabic (RTL).  
No server, no dependencies beyond Python 3.

## Go live (about 15 minutes)

1. **Buy a domain** with a neutral name. Do not put game trademarks in it.
2. **Open `build.py`** and edit the CONFIG block at the top:
   - `SITE_URL`: your domain, e.g. `https://yourdomain.com` (no trailing slash)
   - `AFFILIATE_TAGS`: your Amazon Associates tracking ID for each store
3. **Run** `python3 build.py`. It writes a `dist/` folder.
4. **Upload `dist/`** to a free static host: Cloudflare Pages (Direct Upload) or Netlify Drop. Point your domain at it.
5. **Submit `https://yourdomain.com/sitemap.xml`** in Google Search Console and Bing Webmaster Tools.

## Affiliate setup

All links use the Amazon Associates store ID `dropclock-21` (or your own tags).  
German, French, Spanish, Italian, Dutch and Polish pages link to their local store.  
English picks .co.uk / .ca / .de / .com from visitor timezone.  
Arabic has no buy links until an `amazon.ae` tag is set.

Each guide page carries the required affiliate disclosure. Do not remove it.

## Game data: games.json

Everything about featured and catalog games lives in `games.json`:

- `featured`: slug of the game that gets the full deep pages (countdown, storage calculator, help, etc.)
- `games[]`: list of titles with slug, name, release_date, platforms, unlock rules, storage_gb, status (`upcoming` / `launched` / …), facts_checked date and sources.

Changing the data and re-running `python3 build.py` updates all language pages.

### Adding another game

1. Add an entry to the `games` array in `games.json`.
2. Set `"featured"` to its slug if you want it to receive the full set of deep pages.
3. Review and extend the copy in `build.py` / `texts4.py` (many strings are still written for the previous featured title).
4. Rebuild.

The **Releases** page (`/releases/` and language variants) already lists every game in the catalog with status, date, platforms, storage size and links to available tools.

## What was built (Recommended Next Steps – Phase 1)

From the product research prioritization:

1. **Multi-game catalog foundation** – Done
   - `games.json` now holds a proper list of games + featured pointer.
   - New multilingual **Releases** page that acts as a living calendar/catalog.
   - Deep pages (storage, help, SSD, etc.) still generate for the featured title; the structure is ready to expand per-game later.

2. **High-intent pages & SEO structure** – Strengthened
   - Existing storage / unlock / SSD pages remain the primary acquisition surfaces.
   - Releases page + sitemap entries improve discoverability of the catalog.

3. **Instrumentation** – Placeholder added
   - Privacy-respecting analytics snippet (Plausible-style) is present in the layout, commented out. Uncomment and set your domain when ready.

4. **Trust contract** – Reinforced
   - Sources remain mandatory and dated.
   - Footer continues to state independence from publishers.
   - Affiliate disclosure stays on commercial pages.

## Recommended Next Steps (Prioritized Roadmap)

### Immediate (next 1–2 weeks)
- [ ] Replace the example “Example Upcoming Title” with real upcoming / recent titles (verify storage sizes and unlock rules from primary sources).
- [ ] Expand deep-page generation so every game in the catalog can receive its own `/[slug]/storage/` and `/[slug]/help/` when data quality is high enough.
- [ ] Add a simple download-time estimator (speed input + size → ETA) to the storage/help pages.
- [ ] Measure which existing pages get organic traffic and double down on the winning query patterns.

### Short-term (1–2 months)
- [ ] Personalized calendar / wishlist (lightweight accounts or localStorage + optional email digest).
- [ ] Push / email notifications for preload open and unlock (start with email).
- [ ] More languages or better native-speaker review of Arabic and Polish.
- [ ] Structured data (JSON-LD) for release events and FAQ.

### Medium-term
- [ ] Thin backend (or Cloudflare Workers + KV) for user preferences and live status.
- [ ] Automated or semi-automated ingestion from Steam / IGDB / official support pages (with human review gate).
- [ ] SSD compatibility checker that takes model + heatsink constraints.
- [ ] Group / shareable “we launch together” countdown links.

### Principles to keep
- Every factual claim must have a dated source.
- Never put publisher trademarks in the domain or brand.
- Affiliates only where they help the user (storage, connectivity, peripherals) and always with clear disclosure.
- Prefer static or near-static generation for speed and cost until real personalization is required.

## Before you promote it

- Translations were machine-written. Have a native speaker skim Arabic and Polish if possible.
- Check current prices and product specs on Amazon before relying on specific recommendations.
- Keep the “independent fan site, not affiliated with Rockstar / publishers” footer.

## License & contribution

Open for improvement. Keep the data accurate and the tone neutral.
