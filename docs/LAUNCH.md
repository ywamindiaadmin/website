# Launching the new ywamindia.org

WordPress at Hostinger keeps running until step 5, so nothing visible changes before then.
**Never paste a key or token into a chat or an email**: each one goes only into the box named here.

## 1. GitHub repository
1. Account `ywamindiaadmin` → public repository `website`; push this folder (`main`).
2. Repository → **Settings → Pages → Source: GitHub Actions**.
3. Repository variables (Settings → Secrets and variables → Actions → Variables): `SITE_BASE=/website/` and `INDEXING=0`,
   so the preview at https://ywamindiaadmin.github.io/website/ works and stays out of Google.

## 2. Sign-in service (Cloudflare)
1. Cloudflare (Admin@ywamindia.org) → My Profile → API Tokens → **Edit Cloudflare Workers** template + **Account · D1 · Edit**.
2. GitHub repository secrets: `CLOUDFLARE_API_TOKEN`, `CLOUDFLARE_ACCOUNT_ID`; also `SETUP_KEY` (a long made-up phrase) and
   `ADMIN_GITHUB_TOKEN` (fine-grained token on ywamindiaadmin, only the `website` repo, Contents read/write + Actions read).
3. Actions → **Deploy admin service** → Run workflow. Service: https://ywamindia-admin.ywamindia.workers.dev
4. Email for forms and invitations: Resend, domain ywamindia.org (`service/README.md` step 4; DNS records at Hostinger,
   never touch MX). Until then the admin shows invitation links to copy, and forms ask visitors to email.

## 3. First sign-in
Open https://ywamindiaadmin.github.io/website/admin/, enter the SETUP_KEY, create the first administrator, invite others
from **People**, and set **Settings → Form emails**.

## 4. Check the preview
Every page, the menu on a phone, the Financials PDFs, the contact form, the Donate page.

## 5. Move the domain (Hostinger DNS): done 7 Dec 2026
1. Repository → Settings → Pages → **Custom domain**: `ywamindia.org` → Save.
2. Hostinger → Domains → ywamindia.org → **DNS / Nameservers**:
   - Replace the `@` **A** records (now 147.79.120.42 / 77.37.76.46, Hostinger) with GitHub's:
     `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153`. Remove any `@` AAAA/ALIAS records.
   - `www` → **CNAME** `ywamindiaadmin.github.io`.
   - **Do not touch the MX records** (Google Workspace) or TXT records you don't recognise.
3. Delete the repository variables `SITE_BASE` and `INDEXING`, then Actions → Build site → Run workflow.
   In `service/wrangler.toml` remove `https://ywamindiaadmin.github.io` from ALLOWED_ORIGINS and set ADMIN_URL / SITE_URL to
   `https://ywamindia.org/admin/` and `https://ywamindia.org/` (pushing redeploys the service).
4. Pages settings: wait for the DNS check, then tick **Enforce HTTPS**.
5. GitHub account → Settings → Pages → **verify the domain** (one TXT record).

## 6. After launch
- Keep the WordPress hosting for a couple of weeks as a fallback (export anything you need first), then cancel the
  **hosting** plan only. Check the domain registration is separate so cancelling hosting doesn't take the domain.
- Reminder 11 months out to renew the GitHub token used by the service.
