'use strict';

/*
 * ineedtohirethisguy.com — progressive enhancement only.
 * Every section is readable and every action works without this file:
 * "Request my CV" links fall back to #contact, the privacy panel is a <details>,
 * and the navigation wraps under the name on small screens.
 */
(() => {
    const root = document.documentElement;
    const header = document.querySelector('[data-header]');

    /* Motion preference ---------------------------------------------------
     * Honours prefers-reduced-motion and the visitor's saved choice ('vg-motion'). */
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
        if (!motion) revealAll();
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

    /* Reveal on scroll ------------------------------------------------------ */
    const revealables = [...document.querySelectorAll('[data-reveal]')];
    function revealAll() { revealables.forEach((el) => el.classList.add('is-visible')); }
    if ('IntersectionObserver' in window) {
        const reveal = new IntersectionObserver((entries) => {
            entries.forEach((entry) => {
                if (!entry.isIntersecting) return;
                entry.target.classList.add('is-visible');
                reveal.unobserve(entry.target);
            });
        }, { rootMargin: '0px 0px -6% 0px', threshold: 0.05 });
        revealables.forEach((el) => reveal.observe(el));
    } else {
        revealAll();
    }
    applyMotion();

    /* Header border once the page scrolls -------------------------------- */
    const onScroll = () => header?.classList.toggle('is-scrolled', scrollY > 8);
    addEventListener('scroll', onScroll, { passive: true });
    onScroll();

    /* Mobile navigation ---------------------------------------------------- */
    const toggle = header?.querySelector('.nav-toggle');
    const menu = document.getElementById('site-nav');
    const compact = matchMedia('(max-width: 939px)'); /* keep in step with site.css section 16 */
    const setMenu = (open, { focusFirst = true } = {}) => {
        header.classList.toggle('nav-open', open);
        document.body.classList.toggle('nav-locked', open);
        toggle.setAttribute('aria-expanded', String(open));
        toggle.querySelector('.nav-toggle-label').textContent = open ? 'Close' : 'Menu';
        toggle.querySelector('use')?.setAttribute('href', open ? '#i-close' : '#i-menu');
        if (open && focusFirst) menu.querySelector('a')?.focus({ preventScroll: true });
    };
    if (header && toggle && menu) {
        header.classList.add('nav-ready');
        const adapt = () => { toggle.hidden = !compact.matches; setMenu(false, { focusFirst: false }); };
        adapt();
        compact.addEventListener('change', adapt);
        toggle.addEventListener('click', () => setMenu(!header.classList.contains('nav-open')));
        menu.querySelectorAll('a').forEach((link) => link.addEventListener('click', () => {
            if (header.classList.contains('nav-open')) setMenu(false, { focusFirst: false });
        }));
        document.addEventListener('keydown', (event) => {
            if (event.key === 'Escape' && header.classList.contains('nav-open')) {
                setMenu(false, { focusFirst: false });
                toggle.focus();
            }
        });
        document.addEventListener('click', (event) => {
            if (header.classList.contains('nav-open') && !header.contains(event.target)) setMenu(false, { focusFirst: false });
        });
    }

    /* Current section in the navigation ----------------------------------- */
    const navLinks = [...document.querySelectorAll('.nav-links a[href^="#"]')];
    if ('IntersectionObserver' in window && navLinks.length) {
        const byId = new Map(navLinks.map((link) => [link.hash.slice(1), link]));
        const spy = new IntersectionObserver((entries) => {
            entries.forEach((entry) => {
                if (!entry.isIntersecting) return;
                // The hero (#top) has no navigation link, so reaching it clears the marker.
                navLinks.forEach((link) => {
                    if (link === byId.get(entry.target.id)) link.setAttribute('aria-current', 'location');
                    else link.removeAttribute('aria-current');
                });
            });
        }, { rootMargin: '-45% 0px -50% 0px' });
        ['top', ...byId.keys()].forEach((id) => { const section = document.getElementById(id); if (section) spy.observe(section); });
    }

    /* CV dialog --------------------------------------------------------------
     * The CV itself is never on this site. The dialog explains why and routes
     * the visitor to the contact form with the subject pre-filled. */
    const dialog = document.getElementById('resumePrivacyModal');
    let opener = null;
    if (dialog && typeof dialog.showModal === 'function') {
        document.querySelectorAll('[data-open-cv]').forEach((trigger) => trigger.addEventListener('click', (event) => {
            event.preventDefault();
            opener = trigger;
            if (header?.classList.contains('nav-open')) setMenu(false, { focusFirst: false });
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
            document.getElementById('contact')?.scrollIntoView({ behavior: motion ? 'smooth' : 'auto', block: 'start' });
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
    // After a submission the page reloads at #contact; the fragment navigation can move focus to
    // the section, so focus the feedback again once loading finishes.
    const feedback = document.querySelector('.form-feedback');
    if (feedback) {
        feedback.focus({ preventScroll: true });
        addEventListener('load', () => setTimeout(() => feedback.focus({ preventScroll: true }), 0), { once: true });
    }
})();
