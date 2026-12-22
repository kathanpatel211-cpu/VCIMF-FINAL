# VanDrishti Sabarkantha Forest Division: deployment package

This is the complete VanDrishti portal for the whole Sabarkantha Forest Division (seven ranges: Poshina, RDF Poshina, RDF Khedbrahma and Vadali in Sub-division 2; Dholwani, Raigadh and Vijaynagar in Sub-division 1), packaged to run on any server.

- **Design and behaviour are final.** Please do not edit `public/index.html`, the data files or the styling.
- It needs only **Node.js 18 or newer**. There are no packages to install, no database to set up and no build step.
- The register is a JSON file, so it needs no database server.

---

## 1. Run it (5 minutes)

```bash
node server.js
```

Open http://localhost:8080 in a browser.

To use another port, or to put a password on the whole site (recommended on the internet):

```bash
PORT=80 VD_PASSWORD=choose-a-strong-password node server.js
```

With `VD_PASSWORD` set, the browser asks for a password before the portal opens. The user name is `vandrishti` (change it with `VD_USER`).

### With Docker

```bash
docker build -t vandrishti-sd2 .
docker run -d --name vandrishti -p 80:8080 -e VD_PASSWORD=choose-a-strong-password -v vandrishti-data:/app/data --restart unless-stopped vandrishti-sd2
```

### Keep it running on a Linux VM, without Docker

```bash
sudo npm install -g pm2
VD_PASSWORD=choose-a-strong-password pm2 start server.js --name vandrishti
pm2 save && pm2 startup
```

Put Nginx or Caddy in front for HTTPS, as for any Node app. A plain reverse proxy to port 8080 is enough.

**Hosting options:** any small VM (AWS Lightsail, DigitalOcean, Azure or a department server), or Render or Railway with a persistent disk mounted at `/app/data`.

**Do not use static-only hosting** (GitHub Pages, Netlify static, Vercel static). The officers share one register through the server, so on static hosting the RFO → ACF → DCF flow would not reach the other officers.

---

## 2. How it works

| Part | What it is |
|---|---|
| `public/index.html` | The portal itself: a single page with all design, logic and the FRPIM check. Identical to the approved version. |
| `public/blocks.json`, `ranges.json`, `samples.json` | FRPIM v2.2 results: 5,089 blocks with phase, RNI and RFI, plus range summaries. The KML check runs in the browser against these. |
| `public/campa.json` | CAMPA land bank: 30 plots (1,306 ha) already identified for CAMPA plantation. They are drawn as magenta outlines on every map, and a KML on CAMPA land under a non-CAMPA plantation model is flagged; the RFO must record a reason before submitting. To update the list, replace this file (same format). |
| `public/lib/` | three.js 0.160.0, Leaflet 1.9.4, Turf 6.5.0 and JSZip 3.10.1, bundled locally so nothing depends on a CDN. |
| `public/vd-server.js` | A small connector. The page asks for a shared "db" and a "downloads" service; this file provides both, using the server API below. |
| `public/example_kml/` | Example KML files for training (Green and Red cases for each range). |
| `server.js` | A plain Node server with no dependencies. It serves `public/` and the register API. |
| `seed/works.json` | The 8 real RDF Khedbrahma 2027-28 works as they stood in the live portal. They are copied into `data/` on the first start. |
| `data/works.json` | **The live register.** Every proposal, remark and approval is stored here. |
| `data/backups/` | One automatic copy per day. |

**API** (used only by `vd-server.js`):

- `GET /api/works`: all works.
- `PUT /api/works/:id`: save one work.
- `DELETE /api/works/:id`: remove one work.

Each browser checks for changes every 4 seconds, so an RFO's submission appears in the ACF's inbox within a few seconds.

**Map tiles and fonts** load from the internet (OpenStreetMap or Esri tiles via Leaflet, and Google Fonts), so users need normal internet access.

---

## 3. Back up the data

Back up the `data/` folder; it holds everything. To move the portal to another server, copy the whole folder including `data/`.

To start with an empty register, stop the server, delete `data/works.json` and `seed/works.json`, and start it again.

---

## 4. Logins and security

- The portal has ten mock-drill accounts:
  - One RFO for each of the seven ranges (`rfo.poshina`, `rfo.rdfposhina`, `rfo.rdfkhedbrahma`, `rfo.vadali`, `rfo.dholwani`, `rfo.raigadh`, `rfo.vijaynagar`)
  - One ACF for each sub-division (`acf.subdivision1`, `acf.subdivision2`); each sees only the ranges of their sub-division
  - The DCF (`dcf.sabarkantha`), who sees the whole division
- All ten use the password `demo@123`. This password is checked in the browser only; it is a role picker, not real security.
- **Before putting the portal on the internet, set `VD_PASSWORD`.** This puts real password protection, checked by the server, on the whole site and the API.
- Use HTTPS (Nginx, Caddy or the hosting platform's TLS), so the password is not sent in clear text.
- Proper per-officer accounts would need a login system added to `server.js`. That is a future step; it is not needed for a pilot.

---

## 5. Quick check after deployment

1. Open the site and sign in as **RFO, RDF Khedbrahma**. Go to **Register**: it should list 8 works (RKB/2027-28/001 to 008).
2. On a second device, sign in as **ACF**. Go to **Inbox**: it should show the works waiting with the ACF.
3. Submit a draft as the RFO. It should appear in the ACF inbox on the other device within about 5 seconds.

This test was run on this package before it was handed over, and it passed.
