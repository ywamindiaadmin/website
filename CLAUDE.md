# ywamindia.org: guide for Claude (and anyone taking over)

The website of Youth With A Mission India, moved off WordPress (Divi theme, hosted at Hostinger) in Dec 2026 to plain
static pages on **GitHub Pages**, with its **own /admin/** page so the team can edit text and photos without code.
Built the same way as ywamsfbayarea.org, but it is a **completely separate website**: its own GitHub account, repo, admin,
Cloudflare account, Worker, database and email. Never change, push to, or reuse anything belonging to ywamsfbayarea.org or
ywamsanfrancisco.org, and never use anyone's personal GitHub account for it.

- GitHub: account `ywamindiaadmin`, repo `ywamindiaadmin/website` (public: GitHub Pages is free only for public repos).
  Sign in from the **ywamindia** Chrome profile. Locally, git pushes with this account only (see "Pushing" below).
- Cloudflare: account Admin@ywamindia.org (ywamindia Chrome profile), workers.dev subdomain `ywamindia`.
  Admin sign-in service: Worker `ywamindia-admin` + D1 database `ywamindia-admin` (setup in `service/README.md`).
- Domain ywamindia.org: DNS at Hostinger (nameservers dns-parking.com). Email is Google Workspace: **never touch the MX records.**
- Live at https://ywamindia.org on GitHub Pages since 7 Dec 2026 (DNS at Hostinger: GitHub A records + www CNAME; MX untouched). Launch steps in docs/LAUNCH.md.

## Layout

| Path | What |
|---|---|
| `content/settings.json` | Menu, red Donate button (`donate_label`/`donate_url`), top bar phone/email, logo, footer columns, form email, analytics IDs |
| `content/pages/<name>.json` | One file per page. The address comes from the file name (`/` → `--`; home = `home.json`) |
| `content/redirects.json` | Old WordPress addresses → new pages |
| `content/uploads/` | Photos (originals; the build makes 800/1600px copies in `_cache/`) and `uploads/files/` (Financials PDFs) |
| `build.py` | The generator: content → `_site/` (HTML, sitemap, robots, 404, redirect pages) |
| `assets/site.css`, `assets/site.js` | All styles; phone menu, contact forms, motion (reveals, parallax, 3D tilt, sticky header) |
| `admin/` | The admin page (pure JS), from the ywamsfbayarea.org admin |
| `service/` | Sign-in/approval service (Cloudflare Worker + D1) and the contact-form mailer (`POST /form`) |
| `tools/fetch_wordpress.sh` | Saves the old WordPress pages into `design-src/wordpress/` (only while the domain still points at Hostinger) |
| `tools/import_wordpress.py` | One-time import of the saved pages (don't re-run after editing starts: it overwrites content/) |
| `tools/check_links.py` | Every internal link/image in `_site/` must exist |
| `.github/workflows/build.yml` | Builds and publishes on every push to `content/`, `assets/`, `admin/`, `build.py` |
| `.github/workflows/deploy-service.yml` | Tests and deploys `service/` to Cloudflare |

## Page format

Same as ywamsfbayarea.org (`{"path","title","description","type","sections":[{"id","background?","tone?","items":[...]}]}`),
blocks `text`, `image`, `button`, `spacer`, `line`, `quote`, `map`, `form`, `code`, and `row` (columns). Additions for this site:
- `section.tone`: `sand` (#d9d5ca), `red`, `dark`; the first section (`id: intro`) with a background photo is the page's photo header.
- `text.tone`: `orange` / `red` / `sand` / `dark` makes a coloured tile (the Projects page's "Our Projects" and "Get Involved").
- `button.style: outline`: white button with a red outline (default is solid red).
- `image.layout`: `card` (photo with a dark band of words at the bottom: the home page's four "Our Work" boxes) and `poster`
  (tall photo with only a title in the middle: the Projects page).
- `type: list` + `posts` (the COVID-19 relief projects grid).
- `line` is the short orange/red bar the old site used under headings.

## Look

Colours from the old Divi site (red #c3402e, orange #efa30c, sand #d9d5ca), redone as a modern design in Dec 2026
(the Divi theme's code was **not** copied; the CSS is written from scratch):
- Fonts: Plus Jakarta Sans for headings, Inter for text (Google Fonts, allowed in `csp()`).
- Black top bar with phone and email. A white logo and menu sit over a full-width photo header on every page.
  The red Donate button is a gradient pill. When you scroll, the header becomes a floating glass bar.
  Phones get a full-screen dark menu.
- Page headers: the subtitle sits in a glass pill. COVID-19 stats are glass boxes that count up (always ending on the real text).
- 3D: the home header has a rotating wireframe globe that follows the mouse. Other headers have glowing orbs.
  Photos, cards, posters and tiles tilt in 3D under the mouse. Photos beside text get a layered frame.
  Content rises in as you scroll. All motion is off for `prefers-reduced-motion` (`.motion` class in site.js).
- Rows of only photos become a photo grid (`.row.gallery`, 2 across on phones). Rows of only buttons stay side by side.
  PDF links show as file chips.
- Dark footer with glows, glass columns and orange headings.
- Breakpoints 1180 / 1024 (menu button) / 860 (rows stack) / 640. Checked at 1440, 1024, 768 and 390 px.

## Build and preview

```bash
python3 build.py                       # -> _site/
python3 -m http.server -d _site 8791   # http://localhost:8791  (port 8765 is used by another app on this PC)
python3 tools/check_links.py
BASE=/website/ python3 build.py        # as served from ywamindiaadmin.github.io/website/ before launch
```
Needs Python 3 + Pillow; BeautifulSoup only for the importer.

## Pushing

This folder pushes as `ywamindiaadmin` only, using its own GitHub CLI login kept apart from the computer's other GitHub
accounts: `GH_CONFIG_DIR=~/.config/gh-ywamindia`. The repo's git config has
`credential.https://github.com.helper = !GH_CONFIG_DIR=$HOME/.config/gh-ywamindia gh auth git-credential`.
To sign in again: `GH_CONFIG_DIR=~/.config/gh-ywamindia gh auth login --web` and finish in the ywamindia Chrome profile.

## Rules

- Never invent facts about the ministry. Copy only changes when the team asks.
- Never put tokens or keys in the repo, a chat or an email. They live only in the Cloudflare dashboard / GitHub secrets.
- The repo is public: nothing private goes in `content/`.
- Keep the strict Content-Security-Policy (`csp()` in build.py): add any new outside service there or it will be blocked.
- Known broken links carried over from WordPress (404 there too): the 2021–2022 FCRA quarterly reports and the 2020–2021
  audited report on Financials still point at the old ywamindia.org files, which don't exist. The Disclaimer page's header
  photo (DSCN7424.jpg) was missing on the old site too.
- The old Donate page was a GiveWP form left in **test mode** (no real donations). The new Donate page asks people to contact
  the Chennai office until the team decides how to take gifts online.
