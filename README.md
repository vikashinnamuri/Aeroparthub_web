# AeroPartHub website

Corporate site for AeroPartHub, built with Next.js, Tailwind CSS, React Three Fiber and GSAP. It builds to static files.

```
npm install
npm run dev      # http://localhost:3000
npm run build    # static site in out/
```

## Settings

Copy `.env.example` to `.env.local` for local work. On GitHub, add `SHOP_URL`, `ENQUIRY_ENDPOINT` and `SITE_URL`
under Settings > Secrets and variables > Actions > Variables.

## Hosting on GitHub Pages

1. Settings > Pages > Source: **GitHub Actions**.
2. Merge to `main`. `.github/workflows/deploy.yml` builds and publishes the site.

## Where things are

- `content/site.ts`: all copy, links and lists
- `components/scene/`: the 3D scene. `Battery.tsx` is a **prototype** modelled from one reference image
- `animation/`: scroll timeline and battery poses

The drone parts and assembly animation are not built yet.
