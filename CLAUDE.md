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
- Until launch the site is previewed at https://ywamindiaadmin.github.io/website/ (docs/LAUNCH.md).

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

From the old Divi site: Open Sans; red #c3402e, orange #efa30c, sand #d9d5ca; black top bar with phone and email; white logo
and white menu over a full-width photo header on every page, a red Donate button; the header turns dark navy when you
scroll; dark grey footer (#292a2a) with three columns and orange headings, and a darker copyright bar.
The Divi theme's code was **not** copied; the CSS is written from scratch.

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
