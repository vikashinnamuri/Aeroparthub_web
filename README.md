# AeroPartHub website

Corporate site for AeroPartHub: a scroll-driven 3D story from battery to assembled drone, industry scenes, product
categories and an enquiry form. Next.js (static export), Tailwind CSS, React Three Fiber, GSAP.

```
npm install
npm run dev         # http://localhost:3000
npm run typecheck
npm run build       # static site in out/
```

## Deploy to GitHub Pages

1. Repository **Settings > Pages > Source: GitHub Actions**.
2. Merge to `main`. `.github/workflows/deploy.yml` builds and publishes.

## Configure

Add these under **Settings > Secrets and variables > Actions > Variables** (for local work copy `.env.example` to
`.env.local`), then run the deploy workflow again.

| Variable | Effect while empty |
|---|---|
| `SHOP_URL`: the online store address | Shop links open a placeholder page |
| `ENQUIRY_ENDPOINT`: form service that accepts a JSON POST | Form falls back to `CONTACT_EMAIL` |
| `CONTACT_EMAIL`: enquiry inbox, opened in the visitor's email app | With neither set, the form is disabled and says so |
| `SITE_URL`: final public address | Search engines are asked not to index the site |

`CONTACT_EMAIL` is visible to anyone who views the site, so use a business address.

## Edit content

| What | Where |
|---|---|
| Navigation, store category paths, contact and social links | `content/site.ts` |
| Products, ecosystem groups, assembly steps, industries, battery facts | `content/hardware.ts` |
| Labels on the 3D models | `content/callouts.ts` |
| Headlines and body text | `components/sections/` |
| Privacy policy | `app/privacy/page.tsx` (placeholder) |

## Documentation

- [Technical plan](docs/PLAN.md)
- [Animation and responsive design](docs/ANIMATION.md)
- [Asset manifest, licences and how to rebuild models](docs/ASSETS.md)
- [Renders compared with real hardware](docs/COMPARISON.md)
- [What is needed from the client](docs/CLIENT-ASSETS.md)
- [Test results and limits](docs/QA.md)
- [Research summary](docs/RESEARCH.md)

The aircraft is an **illustrative configuration**, not an AeroPartHub product: parts of it are licensed models of other
makers' development hardware, and others (including the battery) are stand-ins. The industry photographs do not show
AeroPartHub deployments.
