'use strict';

/*
 * ineedtohirethisguy.com — progressive enhancement only.
 * Every section is readable without this file; it adds navigation polish,
 * reveal-on-scroll, opposing-depth parallax on artwork and the CV dialog.
 */
(() => {
    const root = document.documentElement;
    const header = document.querySelector('[data-header]');

    /* Motion preference ---------------------------------------------------- */
    const reduceQuery = matchMedia('(prefers-reduced-motion: reduce)');
    const readSaved = () => { try { return localStorage.getItem('vg-motion'); } catch (e) { return null; } };
    const save = (value) => { try { localStorage.setItem('vg-motion', value); } catch (e) { /* private mode */ } };
    let motion = root.classList.contains('motion');
    const motionButtons = document.querySelectorAll('[data-motion-toggle]');

    const applyMotion = () => {
        root.classList.toggle('motion', motion);
        root.classList.toggle('no-motion', !motion);
        motionButtons.forEach((button) => {
            button.hidden = false;
            button.setAttribute('aria-pressed', String(motion));
            const label = button.querySelector('[data-motion-label]');
            if (label) label.textContent = motion ? 'on' : 'off';
        });
        if (!motion) {
            layers.forEach(({ el }) => { el.style.translate = ''; });
            if (tilt) {
                tilt.style.removeProperty('--rx');
                tilt.style.removeProperty('--ry');
            }
        }
        requestRender();
    };
    motionButtons.forEach((button) => button.addEventListener('click', () => {
        motion = !motion;
        save(motion ? 'on' : 'off');
        applyMotion();
    }));
    reduceQuery.addEventListener('change', () => {
        if (readSaved()) return; // an explicit choice wins over the system setting
        motion = !reduceQuery.matches;
        applyMotion();
    });

    /* Mobile navigation ---------------------------------------------------- */
    const toggle = document.querySelector('.nav-toggle');
    const menu = document.getElementById('nav-menu');
    const compact = matchMedia('(max-width: 920px)');
    const setMenu = (open) => {
        header.classList.toggle('nav-open', open);
        document.body.classList.toggle('nav-locked', open);
        toggle.setAttribute('aria-expanded', String(open));
        toggle.querySelector('.nav-toggle-label').textContent = open ? 'Close' : 'Menu';
        toggle.querySelector('use')?.setAttribute('href', open ? '#i-close' : '#i-menu');
        if (open) menu.querySelector('a')?.focus({ preventScroll: true });
    };
    if (header && toggle && menu) {
        header.classList.add('nav-ready');
        const adapt = () => { toggle.hidden = !compact.matches; setMenu(false); };
        adapt();
        compact.addEventListener('change', adapt);
        toggle.addEventListener('click', () => setMenu(!header.classList.contains('nav-open')));
        menu.querySelectorAll('a').forEach((link) => link.addEventListener('click', () => {
            if (header.classList.contains('nav-open')) setMenu(false);
        }));
        document.addEventListener('keydown', (event) => {
            if (event.key === 'Escape' && header.classList.contains('nav-open')) {
                setMenu(false);
                toggle.focus();
            }
        });
    }

    /* Active section in the navigation ------------------------------------ */
    const navLinks = [...document.querySelectorAll('.nav-links a[href^="#"]')];
    if ('IntersectionObserver' in window && navLinks.length) {
        const byId = new Map(navLinks.map((link) => [link.hash.slice(1), link]));
        const spy = new IntersectionObserver((entries) => {
            entries.forEach((entry) => {
                if (!entry.isIntersecting) return;
                navLinks.forEach((link) => {
                    const active = link === byId.get(entry.target.id);
                    link.classList.toggle('is-active', active);
                    if (active) link.setAttribute('aria-current', 'location');
                    else link.removeAttribute('aria-current');
                });
            });
        }, { rootMargin: '-40% 0px -55% 0px' });
        byId.forEach((_, id) => { const section = document.getElementById(id); if (section) spy.observe(section); });
    }

    /* Reveal on scroll ------------------------------------------------------ */
    const revealables = document.querySelectorAll('[data-reveal]');
    if ('IntersectionObserver' in window) {
        const reveal = new IntersectionObserver((entries) => {
            entries.forEach((entry) => {
                if (!entry.isIntersecting) return;
                entry.target.classList.add('is-visible');
                reveal.unobserve(entry.target);
            });
        }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
        revealables.forEach((el) => reveal.observe(el));
    } else {
        revealables.forEach((el) => el.classList.add('is-visible'));
    }

    /* Opposing-depth parallax ---------------------------------------------
     * Positive depth lags behind the scroll (background); negative depth
     * moves ahead of it (foreground mascots). Artwork only — never text. */
    const layers = [...document.querySelectorAll('[data-depth]')].map((el) => ({
        el,
        depth: parseFloat(el.dataset.depth) || 0,
        pointer: parseFloat(el.dataset.pointer) || 0,
        host: el.closest('section') || el.parentElement,
    }));
    const tilt = document.querySelector('[data-tilt]');
    const pointerHost = document.querySelector('[data-pointer-host]');
    const finePointer = matchMedia('(hover: hover) and (pointer: fine)');
    let pointerX = 0;
    let pointerY = 0;
    let queued = false;

    const render = () => {
        queued = false;
        const viewport = innerHeight;
        const scrollable = root.scrollHeight - viewport;
        root.style.setProperty('--progress', scrollable > 0 ? (scrollY / scrollable).toFixed(4) : '0');
        header?.classList.toggle('is-scrolled', scrollY > 24);
        if (!motion) return;

        const limit = innerWidth < 760 ? 30 : 70;
        layers.forEach((layer) => {
            const box = layer.host.getBoundingClientRect();
            if (box.bottom < -200 || box.top > viewport + 200) return;
            const fromCentre = box.top + box.height / 2 - viewport / 2;
            let y = Math.max(-limit, Math.min(limit, -fromCentre * layer.depth));
            let x = 0;
            if (layer.pointer) {
                x = pointerX * layer.pointer * 14;
                y += pointerY * layer.pointer * 10;
            }
            layer.el.style.translate = `${x.toFixed(1)}px ${y.toFixed(1)}px`;
        });
        if (tilt) {
            tilt.style.setProperty('--rx', `${(-pointerY * 4).toFixed(2)}deg`);
            tilt.style.setProperty('--ry', `${(pointerX * 5).toFixed(2)}deg`);
        }
    };
    const requestRender = () => {
        if (queued) return;
        queued = true;
        requestAnimationFrame(render);
    };
    addEventListener('scroll', requestRender, { passive: true });
    addEventListener('resize', requestRender, { passive: true });

    if (pointerHost) {
        pointerHost.addEventListener('pointermove', (event) => {
            if (!motion || !finePointer.matches) return;
            const box = pointerHost.getBoundingClientRect();
            pointerX = ((event.clientX - box.left) / box.width - 0.5) * 2;
            pointerY = ((event.clientY - box.top) / box.height - 0.5) * 2;
            requestRender();
        });
        pointerHost.addEventListener('pointerleave', () => { pointerX = 0; pointerY = 0; requestRender(); });
    }

    const stage = document.querySelector('.stage');
    const startStage = () => requestAnimationFrame(() => stage?.classList.add('is-ready'));
    if (document.readyState === 'complete') startStage();
    else addEventListener('load', startStage, { once: true });
    setTimeout(startStage, 1200); // never leave the artwork hidden on a slow image

    applyMotion();

    /* CV dialog ---------------------------------------------------------------- */
    const dialog = document.getElementById('resumePrivacyModal');
    let opener = null;
    if (dialog && typeof dialog.showModal === 'function') {
        document.querySelectorAll('[data-open-cv]').forEach((trigger) => trigger.addEventListener('click', (event) => {
            event.preventDefault();
            opener = trigger;
            dialog.showModal();
            document.body.classList.add('dialog-open');
        }));
        dialog.querySelectorAll('[data-close-cv]').forEach((button) => button.addEventListener('click', () => dialog.close()));
        dialog.addEventListener('click', (event) => {
            if (event.target === dialog) dialog.close(); // backdrop click
        });
        dialog.addEventListener('close', () => {
            document.body.classList.remove('dialog-open');
            if (opener) opener.focus({ preventScroll: true });
        });
        document.getElementById('resumeContactButton')?.addEventListener('click', () => {
            opener = null;
            dialog.close();
            const subject = document.getElementById('id_subject');
            if (subject && !subject.value.trim()) subject.value = 'CV request';
            const contact = document.getElementById('contact');
            contact?.scrollIntoView({ behavior: motion ? 'smooth' : 'auto', block: 'start' });
            history.replaceState(null, '', '#contact');
            document.getElementById('id_name')?.focus({ preventScroll: true });
        });
    }

    /* Privacy details & form feedback ------------------------------------- */
    const privacy = document.getElementById('privacy');
    const openPrivacy = () => { if (privacy && location.hash === '#privacy') privacy.open = true; };
    openPrivacy();
    addEventListener('hashchange', openPrivacy);
    document.querySelectorAll('a[href="#privacy"]').forEach((link) => link.addEventListener('click', () => { if (privacy) privacy.open = true; }));
    document.querySelector('.form-feedback')?.focus({ preventScroll: true });
})();
