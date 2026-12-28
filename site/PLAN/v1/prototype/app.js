/* ARLE.cc — Minimal Release Router (EN / JA) */

(function () {
  const COPY = window.PROTOTYPE_COPY;
  const app = document.getElementById('app');

  const LINKS = {
    adxGithub: 'https://github.com/Masafuro/ADX',
    furukawa: 'https://furukawakikaku.jp',
    hackaday: 'https://hackaday.io/project/205547-adx-enclosure-native-modular-hardware-standard',
    youtube: 'https://www.youtube.com/@arle_dot_cc',
    spotify: 'https://open.spotify.com/show/79cvRtpnEFaMkGB9mDjPpd',
    verso: 'https://github.com/Masafuro/VERSO',
  };

  const PROJECTS = [
    { id: 'p1', href: LINKS.verso, badgeClass: 'badge-blue' },
    { id: 'p2', href: LINKS.youtube, badgeClass: 'badge-red' },
    { id: 'p3', href: LINKS.spotify, badgeClass: 'badge-yellow' },
  ];

  const state = {
    lang: localStorage.getItem('arle_proto_lang') === 'ja' ? 'ja' : 'en',
    route: normalizeRoute(location.hash),
  };

  function normalizeRoute(hash) {
    const clean = (hash || '#/').replace(/^#/, '');
    if (clean.startsWith('/projects')) return '/projects';
    if (clean.startsWith('/about')) return '/about';
    return '/';
  }

  function t(key) {
    return (COPY[state.lang] && COPY[state.lang][key]) || COPY.en[key] || key;
  }

  function triBar() {
    return `
      <div class="tri-bar" aria-hidden="true">
        <span class="seg-base"></span>
        <span class="seg-blue"></span>
        <span class="seg-red"></span>
        <span class="seg-yellow"></span>
      </div>
    `;
  }

  function renderHeader() {
    return `
      <header class="site-header" data-section="arle.header">
        ${triBar()}
        <div class="container header-inner">
          <div class="brand-group">
            <a href="#/" class="brand-logo-link" aria-label="ARLE.cc Home">
              <img src="./assets/arle_d3_cc_lockup_white.svg" alt="ARLE.cc" class="brand-logo-arle" />
            </a>
          </div>
          <nav class="header-nav" aria-label="ARLE Navigation">
            <a href="${LINKS.adxGithub}" target="_blank" rel="noopener">${t('common.nav.arle.adx')}</a>
            <a href="#/projects" class="${state.route === '/projects' ? 'active' : ''}">${t('common.nav.arle.projects')}</a>
            <a href="#/about" class="${state.route === '/about' ? 'active' : ''}">${t('common.nav.arle.about')}</a>
            <div class="lang-switch" role="group" aria-label="Language">
              <button type="button" data-set-lang="en" class="${state.lang === 'en' ? 'active' : ''}">EN</button>
              <button type="button" data-set-lang="ja" class="${state.lang === 'ja' ? 'active' : ''}">JA</button>
            </div>
          </nav>
        </div>
      </header>
    `;
  }

  function renderArleHome() {
    return `
      <main class="entrance-main" data-section="arle.home.entrance">
        <section class="entrance-hero">
          <div class="container entrance-inner">
            <div class="entrance-eyebrow">
              <span class="entrance-mark" aria-hidden="true">
                <i class="m-blue"></i><i class="m-red"></i><i class="m-yellow"></i>
              </span>
              <span>${t('arle.home.eyebrow')}</span>
            </div>

            <div class="entrance-logo">
              <img src="./assets/arle_d3_cc_lockup_white.svg" alt="ARLE.cc" />
            </div>

            <p class="entrance-lead">${t('arle.home.lead')}</p>

            <figure class="foyer-artwork" data-section="arle.home.artwork">
              <div class="artwork-frame">
                <img src="./assets/paintings/painting_i_workbench_pcb.jpg" alt="${t('arle.home.artwork.i.title')}" />
              </div>
              <figcaption class="artwork-plaque">
                <div class="artwork-plaque-text">
                  <strong>${t('arle.home.artwork.i.title')}</strong>
                  <span>${t('arle.home.artwork.i.note')}</span>
                </div>
              </figcaption>
            </figure>

            <div class="doors-grid" data-section="arle.home.doors">
              <!-- Door 01: ADX GitHub Repository -->
              <a href="${LINKS.adxGithub}" target="_blank" rel="noopener" class="door door-lab">
                <div class="door-top">
                  <span class="door-code">${t('arle.home.door1.code')}</span>
                  <span class="door-role">${t('arle.home.door1.role')}</span>
                </div>
                <div class="door-center">
                  <img src="./assets/adx_v5_logo_3.png" alt="ADX" class="door-adx-logo logo-invert" />
                  <p class="door-desc">${t('arle.home.door1.desc')}</p>
                </div>
                <div class="door-bottom">
                  <span class="door-path">github.com/Masafuro/ADX</span>
                  <span class="door-cta">${t('arle.home.door1.cta')}</span>
                </div>
              </a>

              <!-- Door 02: Other Projects -->
              <a href="#/projects" class="door door-exhibition">
                <div class="door-top">
                  <span class="door-code">${t('arle.home.door2.code')}</span>
                  <span class="door-role">${t('arle.home.door2.role')}</span>
                </div>
                <div class="door-center">
                  <h2 class="door-title">${t('arle.home.door2.title')}</h2>
                  <p class="door-desc">${t('arle.home.door2.desc')}</p>
                </div>
                <div class="door-bottom">
                  <span class="door-path">/projects/</span>
                  <span class="door-cta">${t('arle.home.door2.cta')}</span>
                </div>
              </a>
            </div>

            <p class="entrance-caption">${t('arle.home.caption')}</p>
          </div>
        </section>
      </main>
    `;
  }

  function renderAbout() {
    return `
      <main>
        <section class="page-head" data-section="arle.about.head">
          <div class="container about-container">
            <div class="micro-label">
              <span class="micro-tick ink"></span>
              <span>${t('arle.about.eyebrow')}</span>
            </div>
            <h1>${t('arle.about.title')}</h1>
            <p>${t('arle.about.lead')}</p>
          </div>
        </section>

        <section class="about-body" data-section="arle.about.body">
          <div class="container about-container">
            <div class="about-row">
              <div class="about-k">${t('arle.about.s1.k')}</div>
              <div class="about-v">
                <h2>${t('arle.about.s1.t')}</h2>
                <p>${t('arle.about.s1.d')}</p>
              </div>
            </div>

            <div class="about-row">
              <div class="about-k">${t('arle.about.s2.k')}</div>
              <div class="about-v">
                <h2>${t('arle.about.s2.t')}</h2>
                <p>${t('arle.about.s2.d')}</p>
              </div>
            </div>

            <div class="about-row">
              <div class="about-k">${t('arle.about.s3.k')}</div>
              <div class="about-v">
                <h2>${t('arle.about.s3.t')}</h2>
                <p>${t('arle.about.s3.d')}</p>
                <div class="about-links">
                  <a href="${LINKS.furukawa}" target="_blank" rel="noopener">${t('arle.about.link.fk')}</a>
                  <a href="${LINKS.adxGithub}" target="_blank" rel="noopener">${t('arle.about.link.gh')}</a>
                  <a href="${LINKS.hackaday}" target="_blank" rel="noopener">${t('arle.about.link.hd')}</a>
                  <a href="${LINKS.youtube}" target="_blank" rel="noopener">${t('arle.about.link.yt')}</a>
                  <a href="${LINKS.spotify}" target="_blank" rel="noopener">${t('arle.about.link.sp')}</a>
                </div>
              </div>
            </div>
          </div>
        </section>
      </main>
    `;
  }

  function renderProjects() {
    return `
      <main>
        <section class="page-head tech-grid-bg" data-section="arle.projects.head">
          <div class="container">
            <div class="micro-label">
              <span class="micro-tick ink"></span>
              <span>${t('arle.projects.head.eyebrow')}</span>
            </div>
            <h1>${t('arle.projects.head.title')}</h1>
            <p>${t('arle.projects.head.lead')}</p>
          </div>
        </section>

        <section data-section="arle.projects.list">
          <div class="container">
            <div class="projects-grid">
              ${PROJECTS.map(
                (item, idx) => `
                <a href="${item.href}" target="_blank" rel="noopener" class="project-card">
                  <div class="project-card-top">
                    <span class="micro-label">${t(`arle.projects.${item.id}.cat`)}</span>
                    <span class="badge ${item.badgeClass}">${t(`arle.projects.${item.id}.badge`)}</span>
                  </div>
                  <h3>${t(`arle.projects.${item.id}.title`)}</h3>
                  <p>${t(`arle.projects.${item.id}.desc`)}</p>
                  <div class="project-card-foot">
                    <span>0${idx + 1}</span>
                    <span class="project-card-cta">${t(`arle.projects.${item.id}.link`)}</span>
                  </div>
                </a>
              `
              ).join('')}
            </div>
          </div>
        </section>
      </main>
    `;
  }

  function renderFooter() {
    return `
      <footer class="site-footer" data-section="arle.footer">
        <div class="container footer-inner">
          <div class="footer-left">
            <div class="footer-brand-row">
              <a
                href="${LINKS.furukawa}"
                target="_blank"
                rel="noopener"
                class="footer-fk-link"
                aria-label="Furukawa Kikaku"
              >
                <img src="./assets/furukawakikaku_logo.png" alt="Furukawa Kikaku" class="footer-fk-logo logo-invert" />
              </a>
              <a href="${LINKS.furukawa}" target="_blank" rel="noopener" class="footer-copy footer-copy-link">${t('common.footer.arle.copy')}</a>
            </div>
            <p class="footer-license">${t('common.footer.license')}</p>
          </div>
        </div>
      </footer>
    `;
  }

  function render() {
    document.documentElement.lang = state.lang;

    const main =
      state.route === '/projects'
        ? renderProjects()
        : state.route === '/about'
          ? renderAbout()
          : renderArleHome();

    app.innerHTML = `${renderHeader()}${main}${renderFooter()}`;

    app.querySelectorAll('[data-set-lang]').forEach((btn) => {
      btn.addEventListener('click', () => {
        state.lang = btn.getAttribute('data-set-lang');
        localStorage.setItem('arle_proto_lang', state.lang);
        render();
      });
    });
  }

  window.addEventListener('hashchange', () => {
    const next = normalizeRoute(location.hash);
    if (next !== state.route) {
      state.route = next;
      window.scrollTo(0, 0);
      render();
    }
  });

  render();
})();
