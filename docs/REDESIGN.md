# Portfolio redesign — consultant positioning (2026)

Branch: `redesign/consultant-portfolio`. Production (`main`) is untouched until this branch is reviewed and merged.

## Why

The site still presented Victor as a business analyst and junior developer. He now works as an
**Intelligent Automation & AI Consultant at TQA**. Business analysis is a core part of that job, but it is not the job title.
The redesign updates the positioning, the career history and the front end. It keeps the parts of the old site that
still worked: the mascots, the humour, the projects, the values and the CV privacy gate.

Brief, in short:
- serious and professional, with small touches of humour;
- one page;
- easy-to-read colours;
- mascots with depth and inverse parallax;
- the portrait moved out of the hero and into a profile card ("ficha");
- no invented experience;
- no client information.

## Information architecture

| # | Section | Template | Notes |
|---|---------|----------|-------|
| — | Hero | `sections/hero.html` | Positioning statement; layered "stage" with a process-map card, the AI Hub screenshot and the laptop dog |
| 01 | About | `sections/about.html` | "Candidate file" dossier: portrait, facts, CV request. Story, approach, original core values |
| 02 | Consulting | `sections/consulting.html` | Current role, engagement lifecycle (Discover → Assess → Define → Hand off), sectors without client names, "Barkend Security" card |
| 03 | Work | `sections/work.html` | Private consulting prototypes (described only, no screenshots), XemiJobs, LimonXemo, DreamsReader |
| 04 | Lab | `sections/lab.html` | Dev Bakery: AI Hub, Derby, Jumpstart Archive, Themes, Xemi AI Installer |
| 05 | Toolkit | `sections/toolkit.html` | Eight skill groups, deliberately without percentage bars |
| 06 | Journey | `sections/journey.html` | Experience timeline and education |
| 07 | Credentials | `sections/credentials.html` | AZ-900 and AWS Cloud Practitioner, with the "championship belts" dog |
| 08 | Contact | `sections/contact.html` | Contact options, form, privacy notice and the CV dialog |

`sections/expertise.html` and `sections/skills.html` were replaced by Consulting and Toolkit.

## Content rules

- **Facts.** All facts come from the existing site, the CV and LinkedIn. No metrics, clients or capabilities were added.
- **Client confidentiality.**
  - Sectors are described generically: US healthcare, financial services and payments.
  - The consulting prototypes are shown as a CSS mock-up with placeholder labels, never as screenshots.
- **Corrections.** XemiJobs' stack was corrected to Flask, MongoDB and Bootstrap.
- **Humour budget.** The humour is limited to one line or one image per section:
  - the security dog;
  - "Nobody is honestly 87% at Python";
  - the coffee aside;
  - "Two championship belts. Zero wrestling experience";
  - the footer joke.

## Design system

- **Colours.** Deep ink (`#0b1320` / `#0f1a2b`) and warm paper (`#f5f0e6`) alternate as "sheets".
  - The accent orange `#f39a45` is taken from the mascot's hoodie. On paper, text uses `#a84f0b` or `#8f4309` instead.
  - The secondary blue `#93b2f5` / `#2f55b8` is taken from the mascot's glasses.
  - Every text and background pair passes WCAG AA.
- **Type.** Instrument Serif for headings and Manrope for body text. Both are self-hosted as woff2 files in `static/fonts/`.
- **Sheets.** Each section has rounded top corners and overlaps the previous one by `--sheet-r`.
- **Icons.** One inline SVG sprite, in `partials/icons.html`.

## Motion

- **Inverse parallax.** Elements with `data-depth` move with the scroll.
  - A positive depth is a background layer: it lags behind the scroll.
  - A negative depth is a foreground mascot: it moves ahead of the scroll.
- **Pointer and tilt.** `data-pointer` adds an offset that follows the mouse pointer. `[data-tilt]` tilts the hero stage.
- **Avoid the `translate` property on parallax elements.** The JS writes to the CSS `translate` property, so any element that also needs centring must sit inside a wrapper.
- **Scroll reveal.** Elements marked `data-reveal` get `.is-visible` from an IntersectionObserver.
- **Reduced motion.**
  - The site respects `prefers-reduced-motion`.
  - The "Motion" button in the footer lets visitors override that setting. Their choice is stored in `localStorage` under `vg-motion`.
  - An inline script in `<head>` applies the choice before first paint.

## Kept as before

- Turnstile, CSRF and the contact form fields.
- The analytics middleware and the staff-only Dashboard link.
- The privacy notice.
- The CV privacy dialog. The CV is never published; visitors are sent to the contact form instead.
- Security settings and environment variables were not changed.

## Back-end fix (separate commit)

The contact form used to report success even when the email failed to send. It now:
- reports success only after `send_mail` succeeds;
- keeps the visitor's text if sending fails;
- refuses to send if the Turnstile secret is missing or Cloudflare cannot be reached.

`main/tests.py` covers these cases.

## Verification

Run the tests:

```bash
cd portfolio
venv/bin/python manage.py test main analytics --settings=_core.test_settings
```

Result: 31 tests, all OK.

The following checks were run with headless Chromium:
- **Broken images.** None.
- **Horizontal overflow.** None at widths from 320 to 1440 px.
- **axe-core.** 0 violations on:
  - desktop;
  - mobile;
  - the open mobile menu;
  - the CV dialog.
- **Behaviour.**
  - The mobile menu opens, closes with Escape, closes after a link is chosen and returns focus to the toggle.
  - In the CV dialog, "Contact Victor" fills the subject with "CV request" and focuses the name field.
  - The motion toggle is saved and restored.
  - All 68 reveal elements become visible with motion on.

`_core/preview_settings.py` runs a local preview with a throwaway SQLite database. Analytics, real email and Turnstile keys are off in that preview.

## Known limitations / open questions

- **Blog.** The blog still uses the old `templates/base.html` and is hidden from the navigation.
- **Unused images.** The redesign no longer uses some old images (about 7 MB):
  - `cloud-champion.png`
  - `projs/*-pic.png`
  - `blue-lilbot-01.png`
  - `lapdog*`
  - `portrait-me.jpeg`
  - `sprout.gif`

  They are kept for now because outside pages or caches may link to them. Remove them in a separate cleanup if wanted.
- **Social preview image.** The OG image uses `cloud-champion.webp`. A dedicated 1200×630 social card would look better in link previews.
- **Deploy steps.** Deploying needs:
  - `collectstatic`;
  - a gunicorn restart;
  - a Cloudflare cache purge, so visitors get the new CSS and JS.
