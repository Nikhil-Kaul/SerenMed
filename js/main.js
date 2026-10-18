/* ============================================================
   SEREN MED LOUNGE — Main JavaScript
   ============================================================ */

document.documentElement.classList.add('js');

document.addEventListener('DOMContentLoaded', () => {

  /* -------- NAVBAR SCROLL EFFECT -------- */
  const navbar = document.querySelector('.navbar');
  if (navbar) {
    window.addEventListener('scroll', () => {
      navbar.classList.toggle('scrolled', window.scrollY > 40);
    }, { passive: true });
  }

  /* -------- MOBILE MENU -------- */
  const hamburger = document.querySelector('.hamburger');
  const mobileNav = document.querySelector('.mobile-nav');
  if (hamburger && mobileNav) {
    hamburger.addEventListener('click', () => {
      hamburger.classList.toggle('open');
      mobileNav.classList.toggle('open');
      document.body.style.overflow = mobileNav.classList.contains('open') ? 'hidden' : '';
    });

    const closeNav = () => {
      hamburger.classList.remove('open');
      mobileNav.classList.remove('open');
      document.body.style.overflow = '';
      const btn = mobileNav.querySelector('.mobile-treatments-btn');
      const sub = mobileNav.querySelector('.mobile-treatments-sub');
      if (btn) btn.classList.remove('open');
      if (sub) sub.classList.remove('open');
    };

    // Mobile treatments accordion
    const mobileBtn = mobileNav.querySelector('.mobile-treatments-btn');
    const mobileSub = mobileNav.querySelector('.mobile-treatments-sub');
    if (mobileBtn && mobileSub) {
      mobileBtn.addEventListener('click', () => {
        mobileBtn.classList.toggle('open');
        mobileSub.classList.toggle('open');
      });
    }

    // Close nav on any link click (but not the accordion button)
    mobileNav.querySelectorAll('a').forEach(link => {
      link.addEventListener('click', closeNav);
    });
  }

  /* -------- ACTIVE NAV LINK -------- */
  const currentPath = window.location.pathname.replace(/\/$/, '') || '/';
  document.querySelectorAll('.navbar-nav a, .mobile-nav a').forEach(link => {
    const href = link.getAttribute('href');
    if (!href) return;
    const linkPath = href.replace(/\/$/, '') || '/';
    if (linkPath === currentPath || (currentPath === '' && linkPath === '/')) {
      link.classList.add('active');
    }
  });

  /* -------- SCROLL REVEAL (Intersection Observer) -------- */
  const revealEls = document.querySelectorAll('.reveal, .reveal-left, .reveal-right');
  if (revealEls.length) {
    const revealObserver = new IntersectionObserver((entries) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          entry.target.classList.add('visible');
          revealObserver.unobserve(entry.target);
        }
      });
    }, { threshold: 0.12, rootMargin: '0px 0px -40px 0px' });

    revealEls.forEach(el => revealObserver.observe(el));
  }

  /* -------- ANIMATED STAT COUNTERS -------- */
  function animateCounter(el) {
    const target  = parseFloat(el.dataset.target || el.textContent.replace(/[^0-9.]/g, ''));
    const suffix  = el.dataset.suffix || '';
    const prefix  = el.dataset.prefix || '';
    const decimals = (el.dataset.target || '').includes('.') ? 1 : 0;
    const duration = 2000;
    const start = performance.now();

    function update(now) {
      const elapsed  = now - start;
      const progress = Math.min(elapsed / duration, 1);
      const eased    = 1 - Math.pow(1 - progress, 3);
      const current  = target * eased;
      el.textContent = prefix + current.toFixed(decimals) + suffix;
      if (progress < 1) requestAnimationFrame(update);
    }
    requestAnimationFrame(update);
  }

  const counterEls = document.querySelectorAll('.stat-number[data-target], .hero-stat-number[data-target]');
  if (counterEls.length) {
    const counterObserver = new IntersectionObserver((entries) => {
      entries.forEach(entry => {
        if (entry.isIntersecting && !entry.target.dataset.counted) {
          entry.target.dataset.counted = 'true';
          animateCounter(entry.target);
          counterObserver.unobserve(entry.target);
        }
      });
    }, { threshold: 0.5 });
    counterEls.forEach(el => counterObserver.observe(el));
  }

  /* -------- FAQ ACCORDION -------- */
  document.querySelectorAll('.faq-question').forEach(btn => {
    btn.addEventListener('click', () => {
      const item   = btn.closest('.faq-item');
      const isOpen = item.classList.contains('open');

      document.querySelectorAll('.faq-item.open').forEach(openItem => {
        openItem.classList.remove('open');
      });

      if (!isOpen) item.classList.add('open');
    });
  });

  /* -------- GENERIC TAB FILTER (works for any page) -------- */
  function initTabFilter(tabSelector, cardSelector) {
    const tabs  = document.querySelectorAll(tabSelector);
    const cards = document.querySelectorAll(cardSelector);
    if (!tabs.length || !cards.length) return;

    const apply = (filter) => {
      cards.forEach(card => {
        const show = filter === 'all' || card.dataset.type === filter;
        card.style.display = show ? '' : 'none';
      });
    };

    tabs.forEach(tab => {
      tab.addEventListener('click', () => {
        tabs.forEach(t => { t.classList.remove('active'); t.setAttribute('aria-pressed', 'false'); });
        tab.classList.add('active');
        tab.setAttribute('aria-pressed', 'true');
        apply(tab.dataset.filter);
      });
    });

    // apply the initially-active tab on load (so filtered categories start collapsed)
    const active = document.querySelector(tabSelector + '.active') || tabs[0];
    if (active) apply(active.dataset.filter);
  }

  /* Specialties (home page) */
  initTabFilter('.specialties-tabs .spec-tab', '.specialty-card');

  /* Treatments page */
  initTabFilter('.treatments-filter .spec-tab', '.treatment-card');

  /* Blog page */
  initTabFilter('.blog-filter .spec-tab', '.blog-card');

  /* -------- BACK TO TOP -------- */
  const backToTop = document.querySelector('.back-to-top');
  if (backToTop) {
    window.addEventListener('scroll', () => {
      backToTop.classList.toggle('visible', window.scrollY > 400);
    }, { passive: true });
    backToTop.addEventListener('click', () => {
      window.scrollTo({ top: 0, behavior: 'smooth' });
    });
  }

  /* -------- CONTACT FORM VALIDATION -------- */
  const contactForm = document.getElementById('contactForm');
  if (contactForm) {
    // send people back to the thank-you page on whichever domain this site is served from
    const nextField = contactForm.querySelector('input[name="_next"]');
    if (nextField && /^https?:$/.test(location.protocol)) nextField.value = location.origin + '/thank-you';
    contactForm.addEventListener('submit', function(e) {
      e.preventDefault();
      let valid = true;

      // Honeypot check
      const honeypot = this.querySelector('[name="website"]');
      if (honeypot && honeypot.value) return;

      const requiredFields = this.querySelectorAll('[required]');
      requiredFields.forEach(field => {
        const errEl = field.closest('.form-group')?.querySelector('.form-error');
        if (field.type === 'checkbox' ? !field.checked : !field.value.trim()) {
          valid = false;
          field.style.borderColor = 'var(--red)';
          if (errEl) { errEl.style.display = 'block'; errEl.textContent = field.type === 'checkbox' ? 'Please tick this box so we can contact you.' : 'This field is required.'; }
        } else if (field.type === 'email' && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(field.value)) {
          valid = false;
          field.style.borderColor = 'var(--red)';
          if (errEl) { errEl.style.display = 'block'; errEl.textContent = 'Please enter a valid email.'; }
        } else if (field.type === 'tel' && !/^(?:(?:\+?91|0)?[6-9]\d{9}|\+\d{8,15})$/.test(field.value.replace(/[\s-]/g, ''))) {
          valid = false;
          field.style.borderColor = 'var(--red)';
          if (errEl) { errEl.style.display = 'block'; errEl.textContent = 'Please enter a valid mobile number (international numbers: start with + and the country code).'; }
        } else {
          field.style.borderColor = '';
          if (errEl) errEl.style.display = 'none';
        }
      });

      if (valid) {
        const submitBtn = this.querySelector('[type="submit"]');
        if (submitBtn) { submitBtn.disabled = true; submitBtn.textContent = 'Sending...'; }
        this.submit();
      }
    });

    // Real-time validation clearing
    contactForm.querySelectorAll('input, select, textarea').forEach(field => {
      field.addEventListener(field.type === 'checkbox' ? 'change' : 'input', () => {
        field.style.borderColor = '';
        const errEl = field.closest('.form-group')?.querySelector('.form-error');
        if (errEl) errEl.style.display = 'none';
      });
    });
  }

  /* -------- SMOOTH SCROLL FOR ANCHOR LINKS -------- */
  document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function(e) {
      const target = document.querySelector(this.getAttribute('href'));
      if (target) {
        e.preventDefault();
        const offset = 80;
        window.scrollTo({ top: target.offsetTop - offset, behavior: 'smooth' });
      }
    });
  });

/* -------- HERO IMAGE LOAD -------- */
  const heroImg = document.querySelector('.hero-img');
  if (heroImg) {
    heroImg.addEventListener('load', () => heroImg.style.opacity = '1');
    if (heroImg.complete) heroImg.style.opacity = '1';
  }

  /* -------- LAZY LOAD IMAGES -------- */
  if ('IntersectionObserver' in window) {
    const imgObserver = new IntersectionObserver((entries) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          const img = entry.target;
          if (img.dataset.src) {
            img.src = img.dataset.src;
            img.removeAttribute('data-src');
          }
          imgObserver.unobserve(img);
        }
      });
    }, { rootMargin: '200px' });
    document.querySelectorAll('img[data-src]').forEach(img => imgObserver.observe(img));
  }

});

/* -------- SERVICE PAGE TOC SCROLLSPY -------- */
document.addEventListener('DOMContentLoaded', () => {
  const tocLinks = document.querySelectorAll('.svc-toc a[href^="#"]');
  const sections = document.querySelectorAll('.svc-section[id], .post-section[id]');
  if (tocLinks.length && sections.length && 'IntersectionObserver' in window) {
    const setActive = (id) => {
      tocLinks.forEach(a => a.classList.toggle('active', a.getAttribute('href') === '#' + id));
    };
    const spy = new IntersectionObserver((entries) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) setActive(entry.target.id);
      });
    }, { rootMargin: '-20% 0px -70% 0px' });
    sections.forEach(s => spy.observe(s));
    setActive(sections[0].id);
  }
});


/* -------- READING PROGRESS BAR (blog posts) -------- */
document.addEventListener('DOMContentLoaded', () => {
  const bar = document.querySelector('.read-progress span');
  if (bar) {
    const update = () => {
      const h = document.documentElement;
      const max = h.scrollHeight - h.clientHeight;
      bar.style.width = (max > 0 ? (h.scrollTop / max) * 100 : 0) + '%';
    };
    window.addEventListener('scroll', update, { passive: true });
    update();
  }
});

/* -------- FAQ V2 ACCORDION -------- */
document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('.faq2-question').forEach(btn => {
    btn.addEventListener('click', () => {
      const item = btn.closest('.faq2-item');
      const isOpen = item.classList.contains('open');
      document.querySelectorAll('.faq2-item.open').forEach(o => {
        o.classList.remove('open');
        o.querySelector('.faq2-question').setAttribute('aria-expanded', 'false');
      });
      if (!isOpen) {
        item.classList.add('open');
        btn.setAttribute('aria-expanded', 'true');
      }
    });
  });
});

/* -------- WHAT WE DO SHOWCASE (accordion + image swap) -------- */
document.addEventListener('DOMContentLoaded', () => {
  const items = document.querySelectorAll('.wwd-item');
  const mediaImg = document.querySelector('.wwd-media img');
  const mediaCap = document.querySelector('.wwd-media figcaption');
  if (!items.length) return;
  items.forEach(item => {
    const head = item.querySelector('.wwd-head');
    head.addEventListener('click', () => {
      if (item.classList.contains('open')) return;
      items.forEach(i => {
        i.classList.remove('open');
        i.querySelector('.wwd-head').setAttribute('aria-expanded', 'false');
      });
      item.classList.add('open');
      head.setAttribute('aria-expanded', 'true');
      if (mediaImg && item.dataset.img) {
        mediaImg.style.opacity = '0';
        setTimeout(() => {
          mediaImg.src = item.dataset.img;
          mediaImg.alt = item.dataset.alt || '';
          if (mediaCap) mediaCap.textContent = item.dataset.name || '';
          mediaImg.style.opacity = '1';
        }, 220);
      }
    });
  });
});

/* -------- COOKIE CONSENT -------- */
document.addEventListener('DOMContentLoaded', () => {
  const box = document.getElementById('cookieBox');
  if (!box) return;
  const KEY = 'seren-cookie-consent';
  let choice = null;
  try { choice = localStorage.getItem(KEY); } catch (e) {}
  if (!choice) {
    setTimeout(() => box.classList.add('show'), 900);
  }
  const decide = (value) => {
    try { localStorage.setItem(KEY, value); } catch (e) {}
    box.classList.remove('show');
    if (value === 'all') document.dispatchEvent(new Event('seren:consent-all'));
  };
  const accept = document.getElementById('cookieAccept');
  const essential = document.getElementById('cookieEssential');
  if (accept) accept.addEventListener('click', () => decide('all'));
  if (essential) essential.addEventListener('click', () => decide('essential'));
});

/* -------- HERO VIDEO: load after the page so it never delays first paint -------- */
window.addEventListener('load', () => {
  const v = document.querySelector('video[data-src]');
  if (!v) return;
  const start = () => {
    v.src = v.dataset.src;
    v.removeAttribute('data-src');
    v.play().catch(() => {});
  };
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  ('requestIdleCallback' in window) ? requestIdleCallback(start, { timeout: 1500 }) : setTimeout(start, 600);
});

/* -------- CONTACT BUTTON (Call / WhatsApp) -------- */
document.addEventListener('DOMContentLoaded', () => {
  const fab = document.getElementById('contactFab');
  if (!fab) return;
  const toggle = fab.querySelector('.contact-fab-toggle');
  const menu = fab.querySelector('.contact-fab-menu');
  const options = fab.querySelectorAll('.contact-fab-option');
  const setOpen = (open) => {
    fab.classList.toggle('open', open);
    toggle.setAttribute('aria-expanded', String(open));
    menu.setAttribute('aria-hidden', String(!open));
    options.forEach(o => o.tabIndex = open ? 0 : -1);
  };
  toggle.addEventListener('click', (e) => { e.stopPropagation(); setOpen(!fab.classList.contains('open')); });
  options.forEach(o => o.addEventListener('click', () => setOpen(false)));
  document.addEventListener('click', (e) => { if (!fab.contains(e.target)) setOpen(false); });
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape') { setOpen(false); toggle.focus(); } });
});

/* -------- GOOGLE MAP: only loads after consent or a tap on "Show map" -------- */
document.addEventListener('DOMContentLoaded', () => {
  const holders = document.querySelectorAll('.map-consent[data-map-src]');
  if (!holders.length) return;
  const load = (h) => {
    if (!h.dataset.mapSrc) return;
    const f = document.createElement('iframe');
    f.src = h.dataset.mapSrc;
    f.title = h.dataset.mapTitle || 'Map';
    f.loading = 'lazy';
    f.referrerPolicy = 'no-referrer-when-downgrade';
    f.allowFullscreen = true;
    h.replaceChildren(f);
    h.classList.add('loaded');
    delete h.dataset.mapSrc;
  };
  let consent = null;
  try { consent = localStorage.getItem('seren-cookie-consent'); } catch (e) {}
  holders.forEach(h => {
    if (consent === 'all') load(h);
    const btn = h.querySelector('[data-load-map]');
    if (btn) btn.addEventListener('click', () => load(h));
  });
  document.addEventListener('seren:consent-all', () => holders.forEach(load));
});
