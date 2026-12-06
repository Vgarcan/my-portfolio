# Homepage: visual identity iteration (December 2026)

**Branch:** `redesign/visual-identity`, from `main` at `df8ca3a` (the "pre-CV" redesign).

**Brief:** "Personal Website — Visual Identity & Creative Enhancement". It keeps the honest,
humble copy of the pre-CV version and brings back the personality and visual richness of
earlier versions.

## Audit of earlier versions

| Version | What worked | What didn't |
|---|---|---|
| Consultant portfolio (`eeb5750`) | Navy and paper colours, serif italic accents, a layered hero, the process-map sketch ("always ask about the exceptions"), the laptop dog, the security dog, screenshots on colour blocks, the coffee and "87% at Python" asides | About 16,500 px long, slogans, a mocked-up prototype UI, repeated cards |
| July 2026 (`883c80e`) | — | A generic dark hero, gradient timeline cards, "turn ambitious ideas" marketing |
| Pre-CV (`e1bea7e`) | Honest copy, compact, accessible | Flat and text-heavy, with almost no imagery or identity |

This version keeps the pre-CV copy rules. It brings back the good ideas from the consultant
version, but drops the slogans and the fabricated UI.

## Page structure

1. **Hero.** "Hi, I'm Victor." with a hand-drawn orange underline, the tagline, two short
   paragraphs and three actions (projects, experience, CV).
   - A layered "stage" on the right: a navy panel, an orange sun, a slowly turning orbit with
     the Python, Django and Ollama logos, a polaroid of the real portrait ("the human"), the
     laptop dog ("the mascot") and a "Now building Dev Bakery" chip.
2. **What I do.** Two contrasting panels, joined by an amber "same curiosity, different hours" tag.
   - The day-job panel is light, with a generic process-map sketch.
   - The after-hours panel is navy, with a blueprint grid and an agent-graph sketch.
   - Both sketches are generic line art, not client material.
3. **Featured projects.** A rounded navy slab.
   - Dev Bakery ("My current project"): a browser frame showing the public entrance, plus
     Baker the robot.
   - A three-layer strip: Dev Bakery → AI Hub Core → model providers.
   - AI Hub Core ("The engine"): two overlapping demo screenshots from the repository README.
   - Smaller and earlier projects: a 3-column grid on desktop and a swipeable row on mobile.
     The diploma projects are greyed until hover.
4. **My journey.** A 4-step timeline on a sage background. The current step is orange and
   "Ongoing" is dashed. It is followed by a toolbox in a bento grid with recognisable logos
   and no proficiency levels.
5. **Credentials.** An amber band. The belt-holding mascot stands on the band's lower edge
   on desktop and peeks over the top edge on mobile. It shows the AZ-900 and AWS CCP badges,
   then education.
6. **Contact.** "That's a little about me." with LinkedIn, GitHub and CV rows, the security
   dog's CV note, the form and the privacy panel.

About 430 words of visible editorial copy (headings, labels, form and privacy text excluded).

## Design decisions

| Decision | Choice | Reason |
|---|---|---|
| Palette | Ivory `#F7F4ED`, navy `#192A3D`, orange `#F28C28`, amber `#F4BD73`, sage `#DDE4D8`, blue `#527DA3`, ink `#20242A` | From the brief. It is the mascot's colours: orange hoodie and blue glasses. |
| Text colours | Orange text is `#A8450F` and blue text is `#3F6A90` on light backgrounds. `#F28C28` and `#527DA3` are decorative or used on navy only. | `#F28C28` on ivory is 2.5:1 and `#527DA3` is 4.0:1, so neither passes AA as text on light. All ratios are noted next to the tokens in `site.css`. |
| Section rhythm | Ivory → navy slab → sage → amber → ivory, with a navy footer | Each section has its own character inside one system, and the page alternates light and dark. |
| Type | Manrope (variable, 200–800) for everything. Instrument Serif italic for a few accent words and captions. Monospace for small labels. | The serif brings back the hand-written warmth of the consultant version without a second body font. |
| Mascots | Laptop dog in the hero, security dog in the CV note and dialog, champion dog in Credentials | Three appearances, not in every section, as the brief asks. Only transparent cut-outs are used. |
| Brand logos | Simple Icons v16.40.0 (CC0) paths in an inline sprite (`partials/tech_icons.html`) | No external requests. Names are always shown next to the logos. The trademarks belong to their owners. |
| Motion | A drawn underline, a slow orbit, a gentle dog bob, a pulse on "in active development", a flowing agent graph and fade-up reveals | Everything is off with `prefers-reduced-motion` or the footer toggle. Nothing is hidden without JavaScript. |
| Mobile | The hero stage sits below the copy, with full-width actions. The panels stack under the bridge tag. The layer strip turns vertical. The gallery becomes a swipeable row. The timeline turns vertical. The menu opens below 940 px. | A deliberate mobile layout rather than a squeezed desktop one. |
| Theme | Light page with dark sections | This gives the brief's light/dark contrast without a theme switch. |

## Assets

- **New**
  - `imgs/projects/dev-bakery-door*.webp` (1200 and 720 px): the public dev-bakery.com entrance
    as any visitor sees it. The workspace needs authorised access, so there is no workspace
    screenshot.
  - `imgs/projects/aihub-graph*.webp` and `aihub-agents.webp`: crops of screenshots published in
    the public `ai_hub-academy_app` README (demo data only).
  - `partials/tech_icons.html`: the logo sprite.
- **Reused:** `lapdog-alpha.webp`, `portrait-me.webp`, `privacy-pup-cutout.webp`,
  `cloud-champion-640.webp`, the badge images, `lab/*`, `projs/*` and `dev-bakery-card*`.
- **Not used:** `lapdog.png` (no transparency), `blue-lilbot`, `sprout.gif` (stock).
- **Removed templates:** `sections/about.html` and `sections/background.html`.
  `journey.html` and `credentials.html` replace them.

## Link verification (6 December 2026, unchanged)

| Link | Result | Decision |
|---|---|---|
| https://dev-bakery.com/ | 200 (a Turnstile human check at the entrance) | Linked |
| https://github.com/Vgarcan/ai_hub-academy_app | 200, public | AI Hub Core link |
| https://aihub.dev-bakery.com/ | No site configured | Not linked |
| https://github.com/Vgarcan/aihub-ui | 404 (private or missing) | Not linked |
| https://github.com/Vgarcan/xemi-ai-installer | 200 | Linked |
| https://mtg.dev-bakery.com/, https://derby.dev-bakery.com/ | 403 from Cloudflare to automated clients | Kept. **Needs a manual check in a browser.** |
| XemiJobs Heroku demo | 404 | Linked to the repository instead |

## Security and privacy

These are unchanged: the view, the form, CSRF, Turnstile (fails closed), email handling, the
analytics middleware, the staff-only Dashboard link, the privacy text (word for word) and the
no-JavaScript LinkedIn fallback.

The CV is never published. Every "Get my CV" link opens the Barkend Security dialog, or jumps
to the contact section without JavaScript. JSON-LD has no email, phone number or date of birth.

No client names, client material or employer-owned code appear anywhere. The "day job" sketch
is generic.

## Verification

- `manage.py test main analytics blog --settings=_core.test_settings`: **36 tests, OK.**
  - The structure test now covers the new sections.
  - A new test checks the brief's banned phrases and that no skill percentages appear (only the
    "87%" joke is allowed).
- **Headless Chromium** on the local preview at 360, 390, 768, 1024 and 1440 px:
  - no page-level horizontal overflow (the mobile gallery scrolls inside its own row);
  - no broken images;
  - no script errors apart from Turnstile's "empty sitekey" warning (the preview has no keys).
- **Behaviour:** the CV dialog (header, hero, contact and mobile menu; Escape returns focus);
  "Contact Victor" fills in the subject; the footer Privacy link opens the panel; the mobile
  menu (focus, Escape, closes on a link); reduced motion; and no JavaScript at 360 px.
- **axe-core 4.14** (WCAG 2.0, 2.1 and 2.2 A/AA plus best practice): **0 violations** on
  desktop, on mobile, with the mobile menu open, in the CV dialog on desktop and mobile, and in
  the form error state.
- **Form:** without a Turnstile secret, a POST fails closed ("temporarily unavailable"), keeps
  the visitor's text and moves focus to the message. Real Turnstile and real email were
  **not** tested.
- **Static files:** `collectstatic` with `CompressedManifestStaticFilesStorage` succeeds. The page
  renders with every hashed reference present. `site.css` is about 10 KB gzipped.
- **Screenshots:** `docs/screenshots/visual-identity/` (not tracked by git).

## Limitations and open items

1. **Dev Bakery workspace screenshots.** The entrance has a Turnstile check, which was not
   bypassed. If you want to show the Command Centre, provide screenshots that are safe to
   publish.
2. **Jumpstart Archive and The Ridiculous Derby.** Confirm both sites work in a browser.
3. **AWS Cloud Practitioner.** Confirm it is still valid (it lasts 3 years). No dates are shown.
4. **Social preview image.** `og:image` is still the belt mascot (900×900). A 1200×630 card
   would show better in link previews.
5. **Fonts.** The monospace labels use the visitor's system monospace font. It looks best on
   macOS and Windows, and plainer on some Linux systems.
6. **Turnstile placeholder.** The preview shows an empty 65 px gap where the widget renders
   in production.

## Preview and deploy

```bash
cd portfolio
/home/ineedto/public_html/portfolio/venv/bin/python manage.py runserver 127.0.0.1:8047 --settings=_core.preview_settings
```

To deploy:
1. Merge into `main`.
2. Run `collectstatic --noinput`.
3. Restart `gunicorn_portfolio`.

HTML is not cached by Cloudflare, and static names are hashed, so no purge is needed.
