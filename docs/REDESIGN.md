# Homepage redesign: personal "pre-CV" (December 2026)

**Branch:** `redesign/pre-cv`. `main` and production are unchanged until the owner approves the branch.

**Brief:** "Personal website: redesign and content specification" (6 December 2026). It replaces the
consultant-portfolio redesign that was merged in `eeb5750`.

## What changed

- **Structure.** Nine sections became one compact page: Hero, About me, My work, Projects,
  Background & credentials, Get in touch.
  - About 490 words of visible editorial copy, inside the brief's target of 400–550.
  - Removed: the skill ticker, values cards, "what to expect", the lifecycle diagram, the toolkit,
    the career timeline, the "candidate file" dossier, the stamp and the slogans.
- **Copy.** The public text is the brief's approved copy. Only line breaks and accessibility details differ.
  - The visually hidden "Key activities" list name.
  - "Explore AI Hub" became "Explore AI Hub on GitHub", because it now points to the repository (see links).
  - Two small group labels, "Education" and "Cloud certifications", separate training from certification.
  - The CV dialog keeps its existing Barkend Security copy. It is the mascot's moment of humour.
- **Positioning.** The title, meta description, Open Graph tags and JSON-LD now say
  "Business Analyst & Software Developer".
  - JSON-LD has no email address, phone number or date of birth.
- **Projects.** Dev Bakery / AI Hub Command Centre is the large feature. AI Hub Core is a separate
  secondary block that describes the engine.
  - The three smaller projects are a list of rows.
  - The diploma projects sit in a collapsed "Earlier development projects" list.
  - Removed: the private consulting-prototype mock-up, the Dev Bakery Themes card and the fake terminal.
- **Front end.**
  - New `static/css/site.css` and `static/js/site.js`. The old `portfolio.css` and `portfolio.js` were deleted.
  - Parallax, pointer tilt and the progress bar were removed.
  - The motion setting now only controls a short fade-up reveal.

## Design decisions

| Decision | Choice | Reason |
|---|---|---|
| Palette | `--bg #f7f5f0`, `--ink #20242a`, `--muted #5c6570`, accent fill `#b84d12`, accent text `#a8450f`, decorative orange `#f39a45` | Brief's starting tokens. Accent *text* moved to `#a8450f`, because `#b84d12` drops to 4.3:1 on the tinted contact band. `#f39a45` is the mascot's hoodie and is never used for text. Focus ring `#2f55b8` is the mascot's glasses. |
| Feature panel | `--night #16171a`, text `#f3f1ec`, muted `#a7acb4`, red `#ff6b5e` | Matches Dev Bakery's own dark and red identity, and only in that panel, so the rest of the page doesn't take on its look. |
| Type | Manrope only: the self-hosted variable woff2, weights 200–800 | One family with a heavy display weight (800) for the name. Instrument Serif was dropped. |
| Width and measure | 1104 px content width, text at 64ch or less | Inside the brief's 1040–1120 px. |
| Layout rhythm | Label column plus content column (4/8) for About, Work and Projects; a full-width dark feature; a bordered engine card; list rows; a badge row with the mascot; a tinted contact band | Varies the sections without repeating a card grid. Hairlines between sections instead of full-screen blocks. |
| Mascots | Belt dog in Background, security dog next to the CV note and in the CV dialog | Secondary identity. No mascot in the hero. The real portrait is used there. |
| Motion | A 0.55 s fade-up on section blocks, only when motion is allowed | Respects `prefers-reduced-motion` and the saved `vg-motion` choice. The footer toggle remains. Without JavaScript nothing is hidden. |
| Theme | Light only | The brief allows dark only if it is "the same quality". Not worth the complexity here. |

The contrast ratios are listed next to the tokens in `site.css`. axe-core found no colour-contrast violations.

## Assets

- **New**
  - `imgs/projects/dev-bakery-card*.webp`: Dev Bakery's own public social card (`/static/main/img/brand/og-card.jpg`, "Baker, the Dev Bakery robot"), converted to WebP. It is the project's identity image, not a screenshot, so it shows no workspace and claims no features.
  - `imgs/badges/{az900,aws-ccp}.webp`: 192 px versions of the existing badge PNGs, alpha kept.
  - `imgs/cloud-champion-640.webp`: a 640 px version of the belt mascot, alpha kept.
- **No longer used, but kept** because outside pages may link to them:
  - `lab/*`, `projs/*`, `lapdog*`, `cloud-champion.png`, `portrait-me.jpeg`, `blue-lilbot-01.png`, `sprout.gif`
  - the Instrument Serif fonts
  - Remove them in a separate clean-up if wanted.
- `lab/aihub.webp` was **not** reused. It shows the old AI Hub Academy landing page, with demo counters, at an address that no longer serves it.

## Link verification (6 December 2026)

| Link | Result | Decision |
|---|---|---|
| https://dev-bakery.com/ | 200 | Primary Dev Bakery link |
| https://aihub.dev-bakery.com/ | 200, but a default "No website is configured at this address" page | **Not linked** |
| https://aihub.dev-bakery.com/docs/ | 404 | Not linked |
| https://github.com/Vgarcan/ai_hub-academy_app | 200, public | AI Hub link. The README describes `ai_hub/` as the reusable core, with an Ollama provider. |
| https://github.com/Vgarcan/aihub-ui | 404 (private or missing) | Not linked |
| https://github.com/Vgarcan/xemi-ai-installer | 200 | The README confirms Ollama and Open WebUI. |
| https://mtg.dev-bakery.com/, https://derby.dev-bakery.com/ | 403 from Cloudflare to automated clients | Kept (the same URLs as the live site). **Needs a manual check in a browser.** |
| XemiJobs Heroku demo | 404 | Linked to the GitHub repository instead |
| LimonXemo and DreamsReader demos | 200 | The list links to the repositories, as the brief suggests |
| CodeInstitute-proj01/02/03-v002 repositories | 200 | Linked |
| LinkedIn | 999 (LinkedIn blocks bots) | Kept |

## Security and privacy

These were not changed:
- the view and the form, CSRF and the Turnstile checks (which fail closed);
- the email handling and the analytics middleware;
- the staff-only Dashboard link and the privacy text (reproduced word for word);
- the no-JavaScript LinkedIn fallback.

The CV is still never published. Every "Request my CV" link opens the Barkend Security dialog.
Without JavaScript it jumps to the contact section. "Contact Victor" fills in the subject
"CV request" and focuses the form.

## Verification

- `manage.py test main analytics blog --settings=_core.test_settings`: **35 tests, OK.**
  - The old copy test was replaced by tests for:
    - the structure;
    - the contact, CV and privacy controls;
    - no CV and no personal contact details in the page or JSON-LD;
    - retired slogans and links;
    - the staff Dashboard link.
- **Headless Chromium** on the local preview, at 360, 390, 768, 1024 and 1440 px:
  - no horizontal overflow;
  - no broken images;
  - no script errors, apart from Turnstile's "empty sitekey" warning (the preview has no keys).
- **Behaviour**
  - The mobile menu opens with focus on the first link, closes with Escape (focus goes back to the toggle) and closes after a link is chosen.
  - The CV dialog opens from the header, the hero, the contact section and the mobile menu, and closes with Escape (focus goes back).
  - "Contact Victor" fills in the subject.
  - The footer Privacy link opens the panel.
  - The earlier-projects list expands.
  - With reduced motion, no content is hidden.
  - Without JavaScript, all content and navigation are visible at 360 px.
- **axe-core 4.14** (WCAG 2.0, 2.1 and 2.2 A/AA plus best practice): **0 violations** in each of these states:
  - desktop;
  - mobile;
  - the open mobile menu;
  - the CV dialog on desktop and on mobile;
  - the form error state.
- **Form**
  - A POST in the preview, which has no Turnstile secret, fails closed: "temporarily unavailable". The visitor's text is kept and the feedback receives focus.
  - Real Turnstile and real email were **not** tested. That needs production keys.
- `collectstatic` with `CompressedManifestStaticFilesStorage` succeeds (167 files).
- **Screenshots** are in `docs/screenshots/`.

## Open items for the owner

1. **AI Hub link.** It goes to the public `ai_hub-academy_app` repository, because `aihub.dev-bakery.com` is not serving a site. Change it back once that domain is live again.
2. **Jumpstart Archive and The Ridiculous Derby.** Cloudflare blocked the automated checks. Confirm that both sites work and that "real-time multiplayer" describes Derby.
3. **Dev Bakery image.** It uses the project's public social card. Replace it with a real Command Centre screenshot if you want one that is safe to show.
4. **Certifications.** No dates or "active" wording are shown. Confirm that the AWS Cloud Practitioner certification is still valid (it expires after 3 years). AZ-900 does not expire.
5. **Employer name.** "TQA" appears in the Work section and in the JSON-LD `worksFor`, as in the brief and on the current site.
6. **Social preview image.** `og:image` is still the belt mascot (900×900). A 1200×630 card would show better in link previews.
7. **Blog.** The blog templates (`templates/base.html`) are untouched and not linked from the homepage.

## Preview and deploy (owner approval required)

```bash
cd portfolio
/home/ineedto/public_html/portfolio/venv/bin/python manage.py runserver 127.0.0.1:8047 --settings=_core.preview_settings
```

To deploy after approval:
1. Merge into `main`.
2. Run `collectstatic`.
3. Restart gunicorn.
4. Purge the Cloudflare cache.
