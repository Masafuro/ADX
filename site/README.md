<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ARLE.cc Official Website

Official website for **[ARLE.cc](https://arle.cc)** — an applied hardware lab backed by Furukawa Kikaku (Sasebo, Nagasaki, Japan). Built with **Astro 5** as a pure static site and deployed on **Cloudflare Pages** (zero runtime secrets or backend functions required).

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
| `/about/` (`/ja/about/`) | Practice, open philosophy, operator (`Furukawa Kikaku` logo & links) |
| `/contact/` (`/ja/contact/`) | Hands off to `https://furukawakikaku.jp/contact/?subject=ARLE.cc` with Furukawa Kikaku logo & English-inquiry note |

## 3. Structure

```text
site/
├── astro.config.mjs          # Astro 5 static config (EN default / JA /ja/)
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

Configure the `adx` Cloudflare Pages project (**Settings → Build**):

| Setting | Value |
| :--- | :--- |
| **Root directory** | `site` |
| **Build command** | `npm run build` |
| **Build output directory** | `dist` |
| **Environment variable** | `NODE_VERSION = 22` |
