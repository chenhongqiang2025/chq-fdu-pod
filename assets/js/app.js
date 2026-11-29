/* =========================================================
   CHQ FDU POD FDE — site interactions
   ========================================================= */
(function () {
  "use strict";

  const $ = (s, r) => (r || document).querySelector(s);
  const $$ = (s, r) => Array.from((r || document).querySelectorAll(s));

  /* ---------- year ---------- */
  const yr = $("#year");
  if (yr) yr.textContent = new Date().getFullYear();

  /* ---------- topbar + progress ---------- */
  const topbar = $("#topbar");
  const progress = $("#progress");
  function onScroll() {
    const y = window.scrollY || document.documentElement.scrollTop;
    const h = document.documentElement.scrollHeight - window.innerHeight;
    if (progress) progress.style.width = (h > 0 ? (y / h) * 100 : 0) + "%";
    if (topbar) topbar.classList.toggle("solid", y > 40);
    const hero = $("#hero");
    if (hero) {
      const op = Math.max(0, 1 - y / (window.innerHeight * 0.9));
      hero.style.setProperty("--hero-fade", op.toFixed(3));
    }
  }
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  /* ---------- nav active ---------- */
  const links = $$(".navlinks a[href^='#']");
  const secs = links.map(a => $(a.getAttribute("href"))).filter(Boolean);
  const navObs = new IntersectionObserver(
    entries => {
      entries.forEach(e => {
        if (!e.isIntersecting) return;
        const id = "#" + e.target.id;
        links.forEach(a => a.classList.toggle("active", a.getAttribute("href") === id));
      });
    },
    { rootMargin: "-45% 0px -50% 0px" }
  );
  secs.forEach(s => navObs.observe(s));

  /* ---------- reveal ---------- */
  const rvObs = new IntersectionObserver(
    entries => {
      entries.forEach(e => {
        if (e.isIntersecting) {
          e.target.classList.add("in");
          rvObs.unobserve(e.target);
        }
      });
    },
    { threshold: 0.12, rootMargin: "0px 0px -8% 0px" }
  );
  $$("[data-rv]").forEach(el => rvObs.observe(el));

  /* ---------- dialogue reveal ---------- */
  const dObs = new IntersectionObserver(
    entries => {
      entries.forEach(e => {
        if (!e.isIntersecting) return;
        const lines = $$(".line", e.target);
        lines.forEach((l, i) => setTimeout(() => l.classList.add("in"), Math.min(i * 90, 900)));
        dObs.unobserve(e.target);
      });
    },
    { threshold: 0.08 }
  );
  $$(".dialogue").forEach(el => dObs.observe(el));

  /* ---------- count up ---------- */
  const cObs = new IntersectionObserver(
    entries => {
      entries.forEach(e => {
        if (!e.isIntersecting) return;
        const el = e.target;
        const to = parseFloat(el.dataset.count);
        const dec = (el.dataset.dec || "0") | 0;
        const dur = 1400;
        const t0 = performance.now();
        const suffix = el.dataset.suffix || "";
        const prefix = el.dataset.prefix || "";
        function frame(t) {
          const p = Math.min(1, (t - t0) / dur);
          const eased = 1 - Math.pow(1 - p, 3);
          el.textContent = prefix + (to * eased).toFixed(dec).replace(/\B(?=(\d{3})+(?!\d))/g, ",") + suffix;
          if (p < 1) requestAnimationFrame(frame);
        }
        requestAnimationFrame(frame);
        cObs.unobserve(el);
      });
    },
    { threshold: 0.5 }
  );
  $$("[data-count]").forEach(el => cObs.observe(el));

  /* ---------- tabs ---------- */
  $$("[data-tabs]").forEach(group => {
    const btns = $$(".tab", group);
    const panels = $$(".panel", group);
    btns.forEach((b, i) => {
      b.addEventListener("click", () => {
        btns.forEach(x => x.classList.remove("on"));
        panels.forEach(x => x.classList.remove("on"));
        b.classList.add("on");
        if (panels[i]) {
          panels[i].classList.add("on");
          const ev = new CustomEvent("panel:show", { detail: panels[i] });
          document.dispatchEvent(ev);
        }
      });
    });
  });

  /* ---------- card glow ---------- */
  $$(".card").forEach(card => {
    card.addEventListener("pointermove", e => {
      const r = card.getBoundingClientRect();
      card.style.setProperty("--mx", ((e.clientX - r.left) / r.width) * 100 + "%");
      card.style.setProperty("--my", ((e.clientY - r.top) / r.height) * 100 + "%");
    });
  });

  /* ---------- cursor glow ---------- */
  const glow = $("#cursorGlow");
  if (glow && window.matchMedia("(pointer:fine)").matches) {
    let tx = 0, ty = 0, cx = 0, cy = 0;
    window.addEventListener("pointermove", e => { tx = e.clientX; ty = e.clientY; });
    (function loop() {
      cx += (tx - cx) * 0.12;
      cy += (ty - cy) * 0.12;
      glow.style.left = cx + "px";
      glow.style.top = cy + "px";
      requestAnimationFrame(loop);
    })();
  }

  /* ---------- tilt on layer cards ---------- */
  $$(".layer").forEach(el => {
    el.addEventListener("pointermove", e => {
      const r = el.getBoundingClientRect();
      const nx = (e.clientX - r.left) / r.width - 0.5;
      const ny = (e.clientY - r.top) / r.height - 0.5;
      el.style.transform = `rotateX(${(-ny * 6).toFixed(2)}deg) rotateY(${(nx * 8).toFixed(2)}deg) translateY(-4px)`;
    });
    el.addEventListener("pointerleave", () => { el.style.transform = ""; });
  });

  /* ---------- smooth anchor ---------- */
  $$("a[href^='#']").forEach(a => {
    a.addEventListener("click", e => {
      const id = a.getAttribute("href");
      if (id.length < 2) return;
      const t = $(id);
      if (!t) return;
      e.preventDefault();
      window.scrollTo({ top: t.getBoundingClientRect().top + window.scrollY - 64, behavior: "smooth" });
      history.replaceState(null, "", id);
    });
  });

  /* =======================================================
     HERO — 3D field (three.js)
     ======================================================= */
  const canvas = $("#heroCanvas");
  if (canvas && window.THREE) {
    const THREE = window.THREE;
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(52, canvas.clientWidth / canvas.clientHeight, 0.1, 100);
    camera.position.set(0, 0, 7.2);

    const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: "high-performance" });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.setSize(canvas.clientWidth, canvas.clientHeight, false);

    /* --- particle sphere shell --- */
    const N = 2600;
    const R = 3.9;
    const pos = new Float32Array(N * 3);
    const col = new Float32Array(N * 3);
    const cA = new THREE.Color("#7fe9ff");
    const cB = new THREE.Color("#9d7bff");
    for (let i = 0; i < N; i++) {
      const phi = Math.acos(1 - (2 * (i + 0.5)) / N);
      const theta = Math.PI * (1 + Math.sqrt(5)) * i;
      const rr = R + (Math.random() - 0.5) * 0.55;
      pos[i * 3] = rr * Math.sin(phi) * Math.cos(theta);
      pos[i * 3 + 1] = rr * Math.cos(phi) * 0.66;
      pos[i * 3 + 2] = rr * Math.sin(phi) * Math.sin(theta);
      const c = cA.clone().lerp(cB, Math.random());
      col[i * 3] = c.r; col[i * 3 + 1] = c.g; col[i * 3 + 2] = c.b;
    }
    const pGeo = new THREE.BufferGeometry();
    pGeo.setAttribute("position", new THREE.BufferAttribute(pos, 3));
    pGeo.setAttribute("color", new THREE.BufferAttribute(col, 3));
    const pMat = new THREE.PointsMaterial({
      size: 0.022, vertexColors: true, transparent: true, opacity: 0.85,
      depthWrite: false, blending: THREE.AdditiveBlending, sizeAttenuation: true
    });
    const points = new THREE.Points(pGeo, pMat);
    scene.add(points);

    /* --- link segments between near nodes --- */
    const L = 900;
    const lp = new Float32Array(L * 6);
    for (let i = 0; i < L; i++) {
      const a = Math.floor(Math.random() * N);
      const b = Math.floor(Math.random() * N);
      lp[i * 6] = pos[a * 3]; lp[i * 6 + 1] = pos[a * 3 + 1]; lp[i * 6 + 2] = pos[a * 3 + 2];
      lp[i * 6 + 3] = pos[b * 3]; lp[i * 6 + 4] = pos[b * 3 + 1]; lp[i * 6 + 5] = pos[b * 3 + 2];
    }
    const lGeo = new THREE.BufferGeometry();
    lGeo.setAttribute("position", new THREE.BufferAttribute(lp, 3));
    const lMat = new THREE.LineBasicMaterial({ color: 0x4ecbff, transparent: true, opacity: 0.075, blending: THREE.AdditiveBlending, depthWrite: false });
    scene.add(new THREE.LineSegments(lGeo, lMat));

    /* --- core wireframe --- */
    const core = new THREE.Mesh(
      new THREE.IcosahedronGeometry(0.95, 1),
      new THREE.MeshBasicMaterial({ color: 0x22e1ff, wireframe: true, transparent: true, opacity: 0.34 })
    );
    scene.add(core);
    const core2 = new THREE.Mesh(
      new THREE.IcosahedronGeometry(0.62, 0),
      new THREE.MeshBasicMaterial({ color: 0x8b5cf6, wireframe: true, transparent: true, opacity: 0.5 })
    );
    scene.add(core2);

    /* --- halo ring --- */
    const ring = new THREE.Mesh(
      new THREE.RingGeometry(2.0, 2.03, 128),
      new THREE.MeshBasicMaterial({ color: 0x22e1ff, side: THREE.DoubleSide, transparent: true, opacity: 0.18 })
    );
    ring.rotation.x = Math.PI / 2.4;
    scene.add(ring);

    let mx = 0, my = 0, tmx = 0, tmy = 0;
    window.addEventListener("pointermove", e => {
      tmx = (e.clientX / window.innerWidth - 0.5) * 2;
      tmy = (e.clientY / window.innerHeight - 0.5) * 2;
    });

    const clock = new THREE.Clock();
    function tick() {
      const t = clock.getElapsedTime();
      mx += (tmx - mx) * 0.05;
      my += (tmy - my) * 0.05;

      points.rotation.y = t * 0.045 + mx * 0.18;
      points.rotation.x = Math.sin(t * 0.12) * 0.05 + my * 0.12;
      core.rotation.y = -t * 0.22;
      core.rotation.x = t * 0.11;
      core2.rotation.y = t * 0.4;
      ring.rotation.z = t * 0.05;

      camera.position.x = mx * 0.55;
      camera.position.y = -my * 0.42;
      camera.lookAt(0, 0, 0);

      renderer.render(scene, camera);
      rafId = requestAnimationFrame(tick);
    }
    let rafId = null, heroVisible = true;
    tick();
    if ("IntersectionObserver" in window) {
      new IntersectionObserver(es => {
        es.forEach(e => {
          heroVisible = e.isIntersecting;
          if (!heroVisible) { if (rafId) cancelAnimationFrame(rafId); rafId = null; }
          else if (!rafId) tick();
        });
      }, { threshold: 0 }).observe(document.getElementById("hero"));
    }

    function resize() {
      const w = canvas.clientWidth, h = canvas.clientHeight;
      if (!w || !h) return;
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
      renderer.setSize(w, h, false);
    }
    window.addEventListener("resize", resize);
  } else if (canvas) {
    canvas.style.display = "none";
  }

  /* ---------- scroll hint on narrow screens ---------- */
  if (window.innerWidth <= 600) {
    const addHint = (el, cls, text) => {
      if (el.scrollWidth > el.clientWidth + 4) {
        const h = document.createElement("div");
        h.className = cls;
        h.textContent = text;
        el.parentNode.insertBefore(h, el.nextSibling);
      }
    };
    document.querySelectorAll(".viz-body").forEach(el => addHint(el, "scroll-hint", "↔ 左右滑动查看完整图表"));
    document.querySelectorAll(".table-wrap").forEach(el => addHint(el, "table-hint", "↔ 左右滑动查看完整表格"));
  }

  /* ---------- mobile nav drawer ---------- */
  const tb = document.querySelector(".topbar"), tg = document.getElementById("navToggle");
  if (tb && tg) {
    tg.addEventListener("click", e => { e.stopPropagation(); tb.classList.toggle("open"); });
    tb.querySelectorAll(".navlinks a").forEach(a => a.addEventListener("click", () => tb.classList.remove("open")));
    document.addEventListener("click", e => { if (!tb.contains(e.target)) tb.classList.remove("open"); });
  }

  /* ---------- keyboard: esc closes nothing, but keep hash clean ---------- */
  if (!location.hash) history.replaceState(null, "", location.pathname);
})();
