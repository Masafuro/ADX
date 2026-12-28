<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ARLE.cc Official Website

Official website for **[ARLE.cc](https://arle.cc)** — an applied hardware lab backed by Furukawa Kikaku (Sasebo, Nagasaki, Japan). Built with **Astro 5** and deployed on **Cloudflare Pages**.

## 1. Local Development

Requires **Node.js `>= 20.3.0`**.

```bash
cd site
npm install
npm run dev      # Start local dev server (http://localhost:4321)
npm run build    # Build static site into dist/
npm run preview  # Preview the production dist/ build locally
```

## 2. Routes (English Default / Japanese `/ja/`)

| Route | Description |
| :--- | :--- |
| `/` (`/ja/`) | Entrance foyer (`D3 + ARLE.cc`, link to `ADX` on GitHub, link to `/gallery/`) |
| `/gallery/` (`/ja/gallery/`) | External links: `VERSO` (GitHub), `YouTube (@arle_dot_cc)`, `Off the Breadboard` (Spotify) |
| `/about/` (`/ja/about/`) | Practice, open philosophy, operator (`Furukawa Kikaku`), external links |
| `/contact/` (`/ja/contact/`) | Inquiry form protected by Cloudflare Turnstile + honeypot (`POST /api/contact`) |

## 3. Structure

```text
site/
├── astro.config.mjs          # Astro 5 static config (EN default / JA /ja/)
├── .env.example              # Cloudflare Pages Turnstile & GAS env template
├── functions/api/contact.ts  # Cloudflare Pages Function (Turnstile + GAS relay)
├── public/
│   ├── favicon.svg           # D3 corner mark SVG favicon
│   └── assets/               # D3 + ARLE.cc SVG lockups, ADX/Furukawa logos, foyer artwork
└── src/
    ├── data/site.ts          # EN/JA copy and external links (SSOT)
    ├── layouts/BaseLayout.astro
    ├── components/           # HomePage, GalleryPage, AboutPage, ContactPage
    ├── pages/                # EN (/) & JA (/ja/) route entrypoints
    └── styles/site.css       # Matte gunmetal + Ver.Ka tricolor theme
```

## 4. Cloudflare Pages Deployment

Configure the `arle.cc` Cloudflare Pages project (**Settings → Build**):

| Setting | Value |
| :--- | :--- |
| **Root directory** | `site` |
| **Build command** | `npm run build` |
| **Build output directory** | `dist` |
| **Environment variable** | `NODE_VERSION = 22` |

### Contact Form Variables (Settings → Variables and Secrets)

| Variable | Scope | Notes |
| :--- | :--- | :--- |
| `PUBLIC_TURNSTILE_SITE_KEY` | Build (Plaintext) | Cloudflare Turnstile Site Key (`arle.cc` allowed) |
| `TURNSTILE_SECRET_KEY` | Secret | Cloudflare Turnstile Secret Key |
| `GAS_WEBHOOK_URL` | Secret | Existing Furukawa Kikaku GAS webhook URL |
| `GAS_WEBHOOK_SECRET` | Secret | Shared secret matching the GAS webhook |

Inquiries submitted via `/contact/` are prefixed with `[ARLE.cc]` in the email subject so they can be distinguished without modifying the existing GAS script.
