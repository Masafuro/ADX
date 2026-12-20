/* ARLE.cc v1 Prototype — SPA Router + EN/JA/DEV Switcher */

(function () {
  const COPY = window.PROTOTYPE_COPY;
  const app = document.getElementById('app');
  const toastEl = document.getElementById('dev-toast');

  const PAINTINGS = {
    a: './assets/paintings/painting_a_workbench.jpg',
    b: './assets/paintings/painting_b_architecture.jpg',
    c: './assets/paintings/painting_c_sculpture.jpg',
    d: './assets/paintings/painting_d_boundary.jpg',
    e: './assets/paintings/painting_e_oil.jpg',
    f: './assets/paintings/painting_f_lithograph.jpg',
    g: './assets/paintings/painting_g_atelier.jpg',
    h: './assets/paintings/painting_h_workbench_box.jpg',
    i: './assets/paintings/painting_i_workbench_pcb.jpg',
    j: './assets/paintings/painting_j_rembrandt.jpg',
  };

  const state = {
    lang: localStorage.getItem('arle_proto_lang') === 'ja' ? 'ja' : 'en',
    dev: localStorage.getItem('arle_proto_dev') === '1',
    painting: 'i',
    route: normalizeRoute(location.hash),
  };

  function normalizeRoute(hash) {
    const clean = (hash || '#/').replace(/^#/, '');
    if (clean.startsWith('/adx')) return '/adx';
    if (clean.startsWith('/projects')) return '/projects';
    if (clean.startsWith('/about')) return '/about';
    return '/';
  }

  function t(key) {
    if (state.dev) return key;
    return (COPY[state.lang] && COPY[state.lang][key]) || COPY.en[key] || key;
  }

  function k(key) {
    return `data-key="${key}"`;
  }

  function showToast(msg) {
    toastEl.textContent = msg;
    toastEl.classList.add('show');
    clearTimeout(showToast._timer);
    showToast._timer = setTimeout(() => toastEl.classList.remove('show'), 1500);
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

  function renderHeader(isAdx) {
    if (isAdx) {
      return `
        <header class="site-header" data-section="adx.header">
          ${triBar()}
          <div class="container header-inner">
            <div class="brand-group">
              <a href="#/adx" class="brand-logo-link" aria-label="ADX Standard">
                <img src="./assets/adx_v5_logo_3.png" alt="ADX" class="brand-logo-adx logo-invert" />
              </a>
              <span class="brand-divider"></span>
              <span class="brand-sub" ${k('common.nav.adx.sub')}>${t('common.nav.adx.sub')}</span>
              <a href="#/" class="brand-back" ${k('common.nav.adx.back')}>${t('common.nav.adx.back')}</a>
            </div>
            <nav class="header-nav" aria-label="ADX Navigation">
              <a href="#/adx" class="active" ${k('common.nav.adx.overview')}>${t('common.nav.adx.overview')}</a>
              <a href="#/adx#tracks" onclick="scrollToId(event,'tracks')" ${k('common.nav.adx.board')}>${t('common.nav.adx.board')}</a>
              <a href="#/adx#tracks" onclick="scrollToId(event,'tracks')" ${k('common.nav.adx.enclosure')}>${t('common.nav.adx.enclosure')}</a>
              <a href="#/adx#tracks" onclick="scrollToId(event,'tracks')" ${k('common.nav.adx.control')}>${t('common.nav.adx.control')}</a>
              <a href="#/adx#compliance" onclick="scrollToId(event,'compliance')" ${k('common.nav.adx.compliance')}>${t('common.nav.adx.compliance')}</a>
              <div class="lang-switch" role="group" aria-label="Language">
                <button type="button" data-set-lang="en" class="${state.lang === 'en' ? 'active' : ''}">EN</button>
                <button type="button" data-set-lang="ja" class="${state.lang === 'ja' ? 'active' : ''}">JA</button>
              </div>
            </nav>
          </div>
        </header>
      `;
    }

    return `
      <header class="site-header" data-section="arle.header">
        ${triBar()}
        <div class="container header-inner">
          <div class="brand-group">
            <a href="#/" class="brand-logo-link" aria-label="ARLE.cc Home">
              <img src="./assets/arle-white-transparent.png" alt="ARLE.cc" class="brand-logo-arle" />
            </a>
          </div>
          <nav class="header-nav" aria-label="ARLE Navigation">
            <a href="#/adx" ${k('common.nav.arle.adx')}>${t('common.nav.arle.adx')}</a>
            <a href="#/projects" class="${state.route === '/projects' ? 'active' : ''}" ${k('common.nav.arle.projects')}>${t('common.nav.arle.projects')}</a>
            <a href="#/about" class="${state.route === '/about' ? 'active' : ''}" ${k('common.nav.arle.about')}>${t('common.nav.arle.about')}</a>
            <div class="lang-switch" role="group" aria-label="Language">
              <button type="button" data-set-lang="en" class="${state.lang === 'en' ? 'active' : ''}">EN</button>
              <button type="button" data-set-lang="ja" class="${state.lang === 'ja' ? 'active' : ''}">JA</button>
            </div>
          </nav>
        </div>
      </header>
    `;
  }

  function renderProtoStrip() {
    return `
      <div class="proto-strip">
        <div class="container proto-strip-inner">
          <span class="proto-dot-group">
            <span class="caution-chip" ${k('common.proto.badge')}>${t('common.proto.badge')}</span>
            <span ${k('common.proto.label')}>${t('common.proto.label')}</span>
          </span>
          <span ${k('common.proto.tip')}>${t('common.proto.tip')}</span>
        </div>
      </div>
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
              <span ${k('arle.home.eyebrow')}>${t('arle.home.eyebrow')}</span>
            </div>

            <div class="entrance-logo">
              <img src="./assets/arle-white-transparent.png" alt="ARLE.cc" />
            </div>

            <p class="entrance-lead" ${k('arle.home.lead')}>${t('arle.home.lead')}</p>

            <!-- Framed Entrance Artwork (Provisional selection: Study I) -->
            <figure class="foyer-artwork" data-section="arle.home.artwork">
              <div class="artwork-frame">
                <img src="${PAINTINGS[state.painting]}" alt="${t(`arle.home.artwork.${state.painting}.title`)}" />
              </div>
              <figcaption class="artwork-plaque">
                <div class="artwork-plaque-text">
                  <strong ${k(`arle.home.artwork.${state.painting}.title`)}>${t(`arle.home.artwork.${state.painting}.title`)}</strong>
                  <span ${k(`arle.home.artwork.${state.painting}.note`)}>${t(`arle.home.artwork.${state.painting}.note`)}</span>
                </div>
              </figcaption>
            </figure>

            <div class="doors-grid" data-section="arle.home.doors">
              <!-- Door 01: Open Lab (ADX) -->
              <a href="#/adx" class="door door-lab">
                <div class="door-top">
                  <span class="door-code" ${k('arle.home.door1.code')}>${t('arle.home.door1.code')}</span>
                  <span class="door-role" ${k('arle.home.door1.role')}>${t('arle.home.door1.role')}</span>
                </div>
                <div class="door-center">
                  <img src="./assets/adx_v5_logo_3.png" alt="ADX" class="door-adx-logo logo-invert" />
                  <p class="door-desc" ${k('arle.home.door1.desc')}>${t('arle.home.door1.desc')}</p>
                </div>
                <div class="door-bottom">
                  <span class="door-path">/adx/</span>
                  <span class="door-cta" ${k('arle.home.door1.cta')}>${t('arle.home.door1.cta')}</span>
                </div>
              </a>

              <!-- Door 02: Exhibition (Other Projects) -->
              <a href="#/projects" class="door door-exhibition">
                <div class="door-top">
                  <span class="door-code" ${k('arle.home.door2.code')}>${t('arle.home.door2.code')}</span>
                  <span class="door-role" ${k('arle.home.door2.role')}>${t('arle.home.door2.role')}</span>
                </div>
                <div class="door-center">
                  <h2 class="door-title" ${k('arle.home.door2.title')}>${t('arle.home.door2.title')}</h2>
                  <p class="door-desc" ${k('arle.home.door2.desc')}>${t('arle.home.door2.desc')}</p>
                </div>
                <div class="door-bottom">
                  <span class="door-path">/projects/</span>
                  <span class="door-cta" ${k('arle.home.door2.cta')}>${t('arle.home.door2.cta')}</span>
                </div>
              </a>
            </div>

            <p class="entrance-caption" ${k('arle.home.caption')}>${t('arle.home.caption')}</p>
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
              <span ${k('arle.about.eyebrow')}>${t('arle.about.eyebrow')}</span>
            </div>
            <h1 ${k('arle.about.title')}>${t('arle.about.title')}</h1>
            <p ${k('arle.about.lead')}>${t('arle.about.lead')}</p>
          </div>
        </section>

        <section class="about-body" data-section="arle.about.body">
          <div class="container about-container">
            <div class="about-row">
              <div class="about-k" ${k('arle.about.s1.k')}>${t('arle.about.s1.k')}</div>
              <div class="about-v">
                <h2 ${k('arle.about.s1.t')}>${t('arle.about.s1.t')}</h2>
                <p ${k('arle.about.s1.d')}>${t('arle.about.s1.d')}</p>
              </div>
            </div>

            <div class="about-row">
              <div class="about-k" ${k('arle.about.s2.k')}>${t('arle.about.s2.k')}</div>
              <div class="about-v">
                <h2 ${k('arle.about.s2.t')}>${t('arle.about.s2.t')}</h2>
                <p ${k('arle.about.s2.d')}>${t('arle.about.s2.d')}</p>
              </div>
            </div>

            <div class="about-row">
              <div class="about-k" ${k('arle.about.s3.k')}>${t('arle.about.s3.k')}</div>
              <div class="about-v">
                <h2 ${k('arle.about.s3.t')}>${t('arle.about.s3.t')}</h2>
                <p ${k('arle.about.s3.d')}>${t('arle.about.s3.d')}</p>
                <div class="about-links">
                  <a href="https://furukawakikaku.jp" target="_blank" rel="noopener" ${k('arle.about.link.fk')}>${t('arle.about.link.fk')}</a>
                  <a href="https://github.com/Masafuro/ADX" target="_blank" rel="noopener" ${k('arle.about.link.gh')}>${t('arle.about.link.gh')}</a>
                  <a href="https://hackaday.io/project/205547-adx-enclosure-native-modular-hardware-standard" target="_blank" rel="noopener" ${k('arle.about.link.hd')}>${t('arle.about.link.hd')}</a>
                  <a href="https://www.youtube.com/watch?v=Kft6qNpibCk" target="_blank" rel="noopener" ${k('arle.about.link.yt')}>${t('arle.about.link.yt')}</a>
                </div>
              </div>
            </div>
          </div>
        </section>
      </main>
    `;
  }

  function renderProjects() {
    const items = ['p1', 'p2', 'p3', 'p4'];
    return `
      <main>
        <section class="page-head tech-grid-bg" data-section="arle.projects.head">
          <div class="container">
            <div class="micro-label">
              <span class="micro-tick ink"></span>
              <span ${k('arle.projects.head.eyebrow')}>${t('arle.projects.head.eyebrow')}</span>
            </div>
            <h1 ${k('arle.projects.head.title')}>${t('arle.projects.head.title')}</h1>
            <p ${k('arle.projects.head.lead')}>${t('arle.projects.head.lead')}</p>
          </div>
        </section>

        <section data-section="arle.projects.list">
          <div class="container">
            <div class="projects-grid">
              ${items
                .map(
                  (id, idx) => `
                <article class="project-card">
                  <div class="project-card-top">
                    <span class="micro-label" ${k(`arle.projects.${id}.cat`)}>${t(`arle.projects.${id}.cat`)}</span>
                    <span class="badge ${idx === 0 ? 'badge-yellow' : idx === 1 ? 'badge-blue' : ''}" ${k(`arle.projects.${id}.badge`)}>${t(`arle.projects.${id}.badge`)}</span>
                  </div>
                  <h3 ${k(`arle.projects.${id}.title`)}>${t(`arle.projects.${id}.title`)}</h3>
                  <p ${k(`arle.projects.${id}.desc`)}>${t(`arle.projects.${id}.desc`)}</p>
                  <div class="project-card-foot">
                    <span>0${idx + 1}</span>
                    <span ${k(`arle.projects.${id}.link`)}>${t(`arle.projects.${id}.link`)}</span>
                  </div>
                </article>
              `
                )
                .join('')}
            </div>
          </div>
        </section>
      </main>
    `;
  }

  function renderAdxHome() {
    return `
      <main>
        <section class="adx-hero tech-grid-bg" data-section="adx.home.hero">
          <div class="container adx-hero-grid">
            <div>
              <div class="micro-label">
                <span class="micro-tick"></span>
                <span ${k('adx.home.hero.eyebrow')}>${t('adx.home.hero.eyebrow')}</span>
              </div>
              <h1 ${k('adx.home.hero.title')}>${t('adx.home.hero.title')}</h1>
              <p class="adx-hero-lead" ${k('adx.home.hero.lead')}>${t('adx.home.hero.lead')}</p>
              <div class="adx-hero-actions">
                <a href="#/adx#tracks" onclick="scrollToId(event,'tracks')" class="btn btn-primary" ${k('adx.home.hero.cta1')}>${t('adx.home.hero.cta1')}</a>
                <a href="#/adx#tracks" onclick="scrollToId(event,'tracks')" class="btn btn-outline" ${k('adx.home.hero.cta2')}>${t('adx.home.hero.cta2')}</a>
                <a href="#/adx#compliance" onclick="scrollToId(event,'compliance')" class="btn btn-subtle" ${k('adx.home.hero.cta3')}>${t('adx.home.hero.cta3')}</a>
              </div>
            </div>

            <div class="spec-panel corner-frame">
              <div class="spec-panel-bar">
                <span ${k('adx.home.panel.title')}>${t('adx.home.panel.title')}</span>
                <span class="badge badge-yellow" ${k('adx.home.panel.badge')}>${t('adx.home.panel.badge')}</span>
              </div>
              <div class="spec-panel-body">
                <div class="spec-kv-list">
                  <div class="spec-kv"><span ${k('adx.home.panel.k1')}>${t('adx.home.panel.k1')}</span><strong ${k('adx.home.panel.v1')}>${t('adx.home.panel.v1')}</strong></div>
                  <div class="spec-kv"><span ${k('adx.home.panel.k2')}>${t('adx.home.panel.k2')}</span><strong ${k('adx.home.panel.v2')}>${t('adx.home.panel.v2')}</strong></div>
                  <div class="spec-kv"><span ${k('adx.home.panel.k3')}>${t('adx.home.panel.k3')}</span><strong class="accent-red" ${k('adx.home.panel.v3')}>${t('adx.home.panel.v3')}</strong></div>
                  <div class="spec-kv"><span ${k('adx.home.panel.k4')}>${t('adx.home.panel.k4')}</span><strong ${k('adx.home.panel.v4')}>${t('adx.home.panel.v4')}</strong></div>
                  <div class="spec-kv"><span ${k('adx.home.panel.k5')}>${t('adx.home.panel.k5')}</span><strong class="accent-blue" ${k('adx.home.panel.v5')}>${t('adx.home.panel.v5')}</strong></div>
                </div>
              </div>
            </div>
          </div>
        </section>

        <section class="section" data-section="adx.home.ecosystem">
          <div class="container">
            <div class="section-head">
              <div class="micro-label"><span class="micro-tick ink"></span><span ${k('adx.home.eco.eyebrow')}>${t('adx.home.eco.eyebrow')}</span></div>
              <h2 ${k('adx.home.eco.title')}>${t('adx.home.eco.title')}</h2>
              <p ${k('adx.home.eco.lead')}>${t('adx.home.eco.lead')}</p>
            </div>

            <div class="eco-diagram">
              <div class="eco-players">
                ${['b1', 'b2', 'b3', 'b4']
                  .map(
                    (b) => `
                  <div class="eco-box">
                    <div class="eco-box-k" ${k(`adx.home.eco.${b}.k`)}>${t(`adx.home.eco.${b}.k`)}</div>
                    <div class="eco-box-t" ${k(`adx.home.eco.${b}.t`)}>${t(`adx.home.eco.${b}.t`)}</div>
                    <p class="eco-box-d" ${k(`adx.home.eco.${b}.d`)}>${t(`adx.home.eco.${b}.d`)}</p>
                  </div>
                `
                  )
                  .join('')}
              </div>
              <div class="eco-boundary">
                <span class="eco-boundary-title" ${k('adx.home.eco.boundary')}>${t('adx.home.eco.boundary')}</span>
                <div class="eco-boundary-tags">
                  <span class="badge badge-solid-ink">8858 v0.2</span>
                  <span class="badge badge-blue">ADX-BUS v5.0</span>
                  <span class="badge badge-red">5V VBUS</span>
                  <span class="badge badge-yellow">CC-BY-4.0</span>
                </div>
              </div>
            </div>
          </div>
        </section>

        <section id="tracks" class="section section-surface" data-section="adx.home.tracks">
          <div class="container">
            <div class="section-head">
              <div class="micro-label"><span class="micro-tick"></span><span ${k('adx.home.tracks.eyebrow')}>${t('adx.home.tracks.eyebrow')}</span></div>
              <h2 ${k('adx.home.tracks.title')}>${t('adx.home.tracks.title')}</h2>
              <p ${k('adx.home.tracks.lead')}>${t('adx.home.tracks.lead')}</p>
            </div>
            <div class="tracks-grid">
              <article class="track-card t-board">
                <div class="track-head"><span ${k('adx.home.tracks.t1.tag')}>${t('adx.home.tracks.t1.tag')}</span><span class="badge badge-blue">BUS</span></div>
                <h3 ${k('adx.home.tracks.t1.title')}>${t('adx.home.tracks.t1.title')}</h3>
                <p ${k('adx.home.tracks.t1.desc')}>${t('adx.home.tracks.t1.desc')}</p>
                <div class="track-links" ${k('adx.home.tracks.t1.link')}>${t('adx.home.tracks.t1.link')}</div>
              </article>
              <article class="track-card t-enclosure">
                <div class="track-head"><span ${k('adx.home.tracks.t2.tag')}>${t('adx.home.tracks.t2.tag')}</span><span class="badge">CAD</span></div>
                <h3 ${k('adx.home.tracks.t2.title')}>${t('adx.home.tracks.t2.title')}</h3>
                <p ${k('adx.home.tracks.t2.desc')}>${t('adx.home.tracks.t2.desc')}</p>
                <div class="track-links" ${k('adx.home.tracks.t2.link')}>${t('adx.home.tracks.t2.link')}</div>
              </article>
              <article class="track-card t-control">
                <div class="track-head"><span ${k('adx.home.tracks.t3.tag')}>${t('adx.home.tracks.t3.tag')}</span><span class="badge badge-red">CLI / MCP</span></div>
                <h3 ${k('adx.home.tracks.t3.title')}>${t('adx.home.tracks.t3.title')}</h3>
                <p ${k('adx.home.tracks.t3.desc')}>${t('adx.home.tracks.t3.desc')}</p>
                <div class="track-links" ${k('adx.home.tracks.t3.link')}>${t('adx.home.tracks.t3.link')}</div>
              </article>
            </div>
          </div>
        </section>

        <section id="compliance" class="section" data-section="adx.home.compliance">
          <div class="container">
            <div class="section-head">
              <div class="micro-label"><span class="micro-tick red"></span><span ${k('adx.home.license.eyebrow')}>${t('adx.home.license.eyebrow')}</span></div>
              <h2 ${k('adx.home.license.title')}>${t('adx.home.license.title')}</h2>
              <p ${k('adx.home.license.lead')}>${t('adx.home.license.lead')}</p>
            </div>

            <div class="table-wrap">
              <table class="spec-table">
                <thead>
                  <tr>
                    <th ${k('adx.home.license.th1')}>${t('adx.home.license.th1')}</th>
                    <th ${k('adx.home.license.th2')}>${t('adx.home.license.th2')}</th>
                    <th ${k('adx.home.license.th3')}>${t('adx.home.license.th3')}</th>
                  </tr>
                </thead>
                <tbody>
                  <tr>
                    <td ${k('adx.home.license.r1c1')}>${t('adx.home.license.r1c1')}</td>
                    <td><span class="badge badge-blue" ${k('adx.home.license.r1c2')}>${t('adx.home.license.r1c2')}</span></td>
                    <td ${k('adx.home.license.r1c3')}>${t('adx.home.license.r1c3')}</td>
                  </tr>
                  <tr>
                    <td ${k('adx.home.license.r2c1')}>${t('adx.home.license.r2c1')}</td>
                    <td><span class="badge badge-red" ${k('adx.home.license.r2c2')}>${t('adx.home.license.r2c2')}</span></td>
                    <td ${k('adx.home.license.r2c3')}>${t('adx.home.license.r2c3')}</td>
                  </tr>
                  <tr>
                    <td ${k('adx.home.license.r3c1')}>${t('adx.home.license.r3c1')}</td>
                    <td><span class="badge" ${k('adx.home.license.r3c2')}>${t('adx.home.license.r3c2')}</span></td>
                    <td ${k('adx.home.license.r3c3')}>${t('adx.home.license.r3c3')}</td>
                  </tr>
                </tbody>
              </table>
            </div>

            <div class="callout-red" ${k('adx.home.license.warnRed')}>${t('adx.home.license.warnRed')}</div>
            <div class="callout-yellow" ${k('adx.home.license.statusYellow')}>${t('adx.home.license.statusYellow')}</div>
          </div>
        </section>

        <section class="section section-surface" data-section="adx.home.ux">
          <div class="container">
            <div class="section-head">
              <div class="micro-label"><span class="micro-tick yellow"></span><span ${k('adx.home.ux.eyebrow')}>${t('adx.home.ux.eyebrow')}</span></div>
              <h2 ${k('adx.home.ux.title')}>${t('adx.home.ux.title')}</h2>
              <p ${k('adx.home.ux.lead')}>${t('adx.home.ux.lead')}</p>
            </div>
            <div class="ux-grid">
              ${['l1', 'l2', 'l3']
                .map(
                  (l) => `
                <div class="ux-step">
                  <div class="ux-step-num" ${k(`adx.home.ux.${l}.k`)}>${t(`adx.home.ux.${l}.k`)}</div>
                  <h4 ${k(`adx.home.ux.${l}.t`)}>${t(`adx.home.ux.${l}.t`)}</h4>
                  <p ${k(`adx.home.ux.${l}.d`)}>${t(`adx.home.ux.${l}.d`)}</p>
                </div>
              `
                )
                .join('')}
            </div>
          </div>
        </section>
      </main>
    `;
  }

  function renderFooter(isAdx) {
    const copyKey = isAdx ? 'common.footer.adx.copy' : 'common.footer.arle.copy';
    return `
      <footer class="site-footer" data-section="${isAdx ? 'adx.footer' : 'arle.footer'}">
        <div class="container footer-inner">
          <div class="footer-left">
            <div class="footer-brand-row">
              <a
                href="https://furukawakikaku.jp"
                target="_blank"
                rel="noopener"
                class="footer-fk-link"
                aria-label="Furukawa Kikaku"
              >
                <img src="./assets/furukawakikaku_logo.png" alt="Furukawa Kikaku" class="footer-fk-logo logo-invert" />
              </a>
              ${
                isAdx
                  ? `<p class="footer-copy" ${k(copyKey)}>${t(copyKey)}</p>`
                  : `<a href="https://furukawakikaku.jp" target="_blank" rel="noopener" class="footer-copy footer-copy-link" ${k(copyKey)}>${t(copyKey)}</a>`
              }
            </div>
            <p class="footer-license" ${k('common.footer.license')}>${t('common.footer.license')}</p>
          </div>

          <!-- Dedicated DEV MODE toggle — strictly separate from header EN/JA -->
          <div class="dev-switch-box">
            <div class="dev-switch-meta" ${k('common.footer.dev.hint')}>${t('common.footer.dev.hint')}</div>
            <button type="button" id="dev-toggle" class="dev-switch-btn" aria-pressed="${state.dev ? 'true' : 'false'}">
              ${state.dev ? COPY[state.lang]['common.footer.dev.on'] : COPY[state.lang]['common.footer.dev.off']}
            </button>
          </div>
        </div>
      </footer>
    `;
  }

  function render() {
    const isAdx = state.route === '/adx';
    document.body.classList.toggle('is-dev', state.dev);
    document.body.classList.toggle('space-adx', isAdx);
    document.documentElement.lang = state.lang;

    const main =
      state.route === '/adx'
        ? renderAdxHome()
        : state.route === '/projects'
          ? renderProjects()
          : state.route === '/about'
            ? renderAbout()
            : renderArleHome();

    app.innerHTML = `${renderHeader(isAdx)}${state.route === '/' ? '' : renderProtoStrip()}${main}${renderFooter(isAdx)}`;

    // Bind language buttons (EN / JA only)
    app.querySelectorAll('[data-set-lang]').forEach((btn) => {
      btn.addEventListener('click', () => {
        state.lang = btn.getAttribute('data-set-lang');
        localStorage.setItem('arle_proto_lang', state.lang);
        if (state.dev) {
          state.dev = false;
          localStorage.setItem('arle_proto_dev', '0');
        }
        render();
      });
    });

    // Bind trial artwork switcher on entrance foyer
    app.querySelectorAll('[data-set-painting]').forEach((btn) => {
      btn.addEventListener('click', () => {
        state.painting = btn.getAttribute('data-set-painting');
        localStorage.setItem('arle_proto_painting', state.painting);
        render();
      });
    });

    // Bind footer DEV MODE toggle
    const devBtn = document.getElementById('dev-toggle');
    if (devBtn) {
      devBtn.addEventListener('click', () => {
        state.dev = !state.dev;
        localStorage.setItem('arle_proto_dev', state.dev ? '1' : '0');
        render();
        showToast(state.dev ? 'DEV MODE ON — click any key to copy' : 'DEV MODE OFF');
      });
    }

    // In DEV mode, clicking an element key copies it for quick feedback
    if (state.dev) {
      app.querySelectorAll('[data-key]').forEach((el) => {
        el.addEventListener('click', (e) => {
          e.preventDefault();
          e.stopPropagation();
          const keyName = el.getAttribute('data-key');
          if (navigator.clipboard && keyName) {
            navigator.clipboard.writeText(keyName).catch(() => {});
          }
          showToast(`Copied: ${keyName}`);
        });
      });
    }
  }

  window.scrollToId = function (ev, id) {
    ev.preventDefault();
    const el = document.getElementById(id);
    if (el) el.scrollIntoView({ behavior: 'smooth' });
  };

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
