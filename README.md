# AccelPro Academy

Lean production website for AccelPro Academy.

## Structure

- `public/index.html`, `public/privacy.html` — the website (revamp, Dec 2026)
- `public/styles.css`, `public/script.js` — styling and behaviour (hero network, finder, tabs, enquiry form)
- `public/img/`, `public/fonts/` — logo, founder photo and self-hosted fonts (no third-party requests)
- Enquiry form: posts to `/api/enquiries` (Vercel Blob storage, needs `BLOB_READ_WRITE_TOKEN`).
- `api/enquiries.js` — Vercel enquiry-form endpoint using private Blob storage
- `vercel.json` — security headers

## Deploy to Vercel

Connect this GitHub repository to Vercel. No build command or output directory is required. Add a Vercel Blob store so `BLOB_READ_WRITE_TOKEN` is available to the enquiry endpoint.

## Deploy to conventional hosting

Upload the contents of `public/` as the site root. The static site will load normally, but its enquiry form needs a compatible server endpoint at `/api/enquiries`.
