// VOID V1 — 01-void Scroll-Driven Exploded View, Pointer Light, Magnetic CTA & Demo Cart
(() => {
const prefersReducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
const finePointer = window.matchMedia("(pointer: fine)");

const runway = document.getElementById("exploded-stage");
const stageSticky = document.getElementById("stage-sticky");
const keyLight = document.getElementById("key-light-follow");
const slider = document.getElementById("explode-slider");
const toggleBtn = document.getElementById("btn-toggle-explode");
const hudPhaseText = document.getElementById("hud-phase-text");
const hudPercent = document.getElementById("hud-percent");
const scrollCue = document.getElementById("scroll-cue");

const giantWordmark = document.getElementById("giant-wordmark");
const echoWordmark = document.querySelector(".echo-wordmark");
const beamPrimary = document.querySelector(".beam-primary");
const beamSecondary = document.querySelector(".beam-secondary");
const guides = document.getElementById("explosion-guides");
const callouts = document.getElementById("callout-layer");

const parts = {
  shadow: document.getElementById("part-shadow"),
  rearWheel: document.getElementById("part-rear-wheel"),
  rearBrake: document.getElementById("part-rear-brake"),
  frontWheel: document.getElementById("part-front-wheel"),
  frontBrake: document.getElementById("part-front-brake"),
  battery: document.getElementById("part-battery"),
  frame: document.getElementById("part-frame"),
  fork: document.getElementById("part-fork"),
  drivetrain: document.getElementById("part-drivetrain"),
  saddle: document.getElementById("part-saddle"),
  cockpit: document.getElementById("part-cockpit"),
};

const VECTORS = {
  rearWheel: [-148, 56, -10, -0.02],
  rearBrake: [-92, 22, 16, 0.0],
  frontWheel: [152, 48, 10, -0.02],
  frontBrake: [98, 18, -16, 0.0],
  battery: [66, 74, 6, 0.05],
  frame: [0, -18, 0, 0.02],
  fork: [78, -28, 7, 0.01],
  drivetrain: [-56, 86, -5, 0.02],
  saddle: [-96, -86, -8, 0.03],
  cockpit: [92, -88, 8, 0.03],
};

let targetProgress = 0;
let currentProgress = 0;
let manualOverride = false;
let rafId = null;

function clamp(v, min = 0, max = 1) {
  return Math.min(max, Math.max(min, v));
}

function easeOutCubic(t) {
  return 1 - Math.pow(1 - t, 3);
}

function getPhaseLabel(p) {
  if (p < 0.14) return "01 · EMERGE";
  if (p < 0.42) return "02 · SEPARATE";
  if (p < 0.72) return "03 · ANNOTATE";
  return "04 · EXPLODED";
}

function applyExplosion(rawP) {
  const p = clamp(rawP);
  const e = easeOutCubic(p);

  Object.entries(VECTORS).forEach(([key, [tx, ty, rot, sc]]) => {
    const el = parts[key];
    if (!el) return;
    const x = (tx * e).toFixed(2);
    const y = (ty * e).toFixed(2);
    const r = (rot * e).toFixed(2);
    const s = (1 + sc * e).toFixed(4);
    el.style.transform = `translate3d(${x}px, ${y}px, 0) rotate(${r}deg) scale(${s})`;
    el.style.transformOrigin = "600px 360px";
  });

  if (parts.shadow) {
    const shadowScale = (1 + 0.16 * e).toFixed(4);
    parts.shadow.style.transform = `translate3d(0, ${(12 * e).toFixed(1)}px, 0) scale(${shadowScale}, 1)`;
    parts.shadow.style.transformOrigin = "600px 596px";
    parts.shadow.style.opacity = (1 - 0.55 * e).toFixed(3);
  }

  if (giantWordmark) {
    giantWordmark.style.transform = `translate3d(0, ${(-26 * e).toFixed(2)}px, 0) scale(${(1 + 0.08 * e).toFixed(4)})`;
    giantWordmark.style.opacity = (1 - 0.25 * e).toFixed(3);
  }

  if (echoWordmark) {
    echoWordmark.style.transform = `translate3d(${(18 * e).toFixed(2)}px, calc(10% - ${(16 * e).toFixed(2)}px), 0)`;
    echoWordmark.style.opacity = (0.72 - 0.42 * e).toFixed(3);
  }

  if (beamPrimary) {
    beamPrimary.style.transform = `rotate(30deg) translate3d(${(20 + 14 * e).toFixed(2)}vw, 0, 0)`;
  }

  if (beamSecondary) {
    beamSecondary.style.transform = `rotate(30deg) translate3d(${(-10 - 12 * e).toFixed(2)}vw, 0, 0)`;
  }

  if (guides) {
    guides.style.opacity = clamp((p - 0.22) / 0.3).toFixed(3);
  }

  const calloutOpacity = clamp((p - 0.44) / 0.3);
  if (callouts) {
    callouts.style.opacity = calloutOpacity.toFixed(3);
    callouts.style.transform = `translate3d(0, ${(14 * (1 - calloutOpacity)).toFixed(2)}px, 0)`;
  }

  if (scrollCue) {
    scrollCue.style.opacity = clamp(1 - p * 4).toFixed(3);
  }

  const pct = Math.round(p * 100);
  if (hudPhaseText) hudPhaseText.textContent = getPhaseLabel(p);
  if (hudPercent) hudPercent.textContent = `${pct}%`;
  if (slider && !manualOverride) slider.value = String(pct);
  if (toggleBtn) toggleBtn.textContent = pct >= 85 ? "ASSEMBLE" : "EXPLODE";
}

function tick() {
  const diff = targetProgress - currentProgress;
  if (Math.abs(diff) > 0.0008) {
    currentProgress += diff * 0.14;
    applyExplosion(currentProgress);
    rafId = window.requestAnimationFrame(tick);
  } else {
    currentProgress = targetProgress;
    applyExplosion(currentProgress);
    rafId = null;
  }
}

function scheduleUpdate(nextProgress) {
  targetProgress = clamp(nextProgress);
  if (prefersReducedMotion.matches) {
    currentProgress = targetProgress;
    applyExplosion(currentProgress);
    return;
  }
  if (!rafId) {
    rafId = window.requestAnimationFrame(tick);
  }
}

function computeScrollProgress() {
  if (!runway) return 0;
  const rect = runway.getBoundingClientRect();
  const scrollable = runway.offsetHeight - window.innerHeight;
  if (scrollable <= 0) return 0;
  return clamp(-rect.top / scrollable);
}

window.addEventListener(
  "scroll",
  () => {
    manualOverride = false;
    scheduleUpdate(computeScrollProgress());
  },
  { passive: true }
);

if (slider) {
  slider.addEventListener("input", () => {
    manualOverride = true;
    scheduleUpdate(Number(slider.value) / 100);
  });
}

if (toggleBtn) {
  toggleBtn.addEventListener("click", () => {
    manualOverride = true;
    const next = targetProgress >= 0.85 ? 0 : 1;
    if (slider) slider.value = String(next * 100);
    scheduleUpdate(next);
  });
}

// Subtle pointer-driven directional key light (01-void)
if (stageSticky && keyLight && finePointer.matches && !prefersReducedMotion.matches) {
  stageSticky.addEventListener(
    "pointermove",
    (e) => {
      const nx = (e.clientX / window.innerWidth - 0.5) * 28;
      const ny = (e.clientY / window.innerHeight - 0.5) * 22;
      keyLight.style.transform = `translate3d(calc(-50% + ${nx.toFixed(1)}%), calc(-50% + ${ny.toFixed(1)}%), 0)`;
    },
    { passive: true }
  );
}

// Subtle magnetic CTA buttons (01-void)
if (finePointer.matches && !prefersReducedMotion.matches) {
  document.querySelectorAll(".btn-magnetic").forEach((btn) => {
    btn.addEventListener("pointermove", (e) => {
      const rect = btn.getBoundingClientRect();
      const dx = (e.clientX - (rect.left + rect.width / 2)) * 0.16;
      const dy = (e.clientY - (rect.top + rect.height / 2)) * 0.2;
      btn.style.transform = `translate3d(${dx.toFixed(1)}px, ${dy.toFixed(1)}px, 0)`;
    });
    btn.addEventListener("pointerleave", () => {
      btn.style.transform = "translate3d(0, 0, 0)";
    });
  });
}

// Highlight SVG part on specification ledger hover
document.querySelectorAll(".spec-row[data-highlight]").forEach((row) => {
  const partKey = row.getAttribute("data-highlight");
  const targetEl = document.querySelector(`.bike-part[data-part="${partKey}"]`);
  if (!targetEl) return;

  row.addEventListener("mouseenter", () => targetEl.classList.add("is-highlighted"));
  row.addEventListener("mouseleave", () => targetEl.classList.remove("is-highlighted"));
  row.addEventListener("focusin", () => targetEl.classList.add("is-highlighted"));
  row.addEventListener("focusout", () => targetEl.classList.remove("is-highlighted"));
});

// Metallic Finish Configurator & Price State
let activeFinish = {
  id: "obsidian",
  label: "Obsidian Matte",
  price: 189000,
};

const activeFinishNameEl = document.getElementById("active-finish-name");
const selectedFinishLabel = document.getElementById("selected-finish-label");
const selectedPriceEl = document.getElementById("selected-price");
const finishButtons = Array.from(document.querySelectorAll(".finish-option"));

function formatTHB(amount) {
  return `฿${amount.toLocaleString("en-US")}`;
}

finishButtons.forEach((btn) => {
  btn.addEventListener("click", () => {
    const id = btn.getAttribute("data-finish") || "obsidian";
    const label = btn.getAttribute("data-label") || "Obsidian Matte";
    const price = Number(btn.getAttribute("data-price")) || 189000;

    activeFinish = { id, label, price };
    document.documentElement.setAttribute("data-finish", id);

    finishButtons.forEach((other) => {
      const isActive = other === btn;
      other.classList.toggle("is-active", isActive);
      other.setAttribute("aria-checked", String(isActive));
    });

    if (activeFinishNameEl) activeFinishNameEl.textContent = label.toUpperCase();
    if (selectedFinishLabel) selectedFinishLabel.textContent = label;
    if (selectedPriceEl) selectedPriceEl.textContent = formatTHB(price);
  });
});

// Functional Minimalist Demo Cart (Safe DOM construction — no innerHTML)
const cart = [];
const navCartTrigger = document.getElementById("nav-cart-trigger");
const navCartCount = document.getElementById("nav-cart-count");
const cartDrawer = document.getElementById("cart-drawer");
const cartClose = document.getElementById("cart-close");
const cartItemsEl = document.getElementById("cart-items");
const cartSubtotalEl = document.getElementById("cart-subtotal");
const btnAddCart = document.getElementById("btn-add-cart");
const btnClearCart = document.getElementById("btn-clear-cart");
const cartFeedback = document.getElementById("cart-feedback");

function openCart() {
  if (!cartDrawer) return;
  cartDrawer.classList.add("is-open");
  cartDrawer.setAttribute("aria-hidden", "false");
}

function closeCart() {
  if (!cartDrawer) return;
  cartDrawer.classList.remove("is-open");
  cartDrawer.setAttribute("aria-hidden", "true");
}

function renderCart() {
  const totalQty = cart.reduce((sum, item) => sum + item.qty, 0);
  const subtotal = cart.reduce((sum, item) => sum + item.price * item.qty, 0);

  if (navCartCount) navCartCount.textContent = String(totalQty);
  if (cartSubtotalEl) cartSubtotalEl.textContent = formatTHB(subtotal);
  if (!cartItemsEl) return;

  cartItemsEl.replaceChildren();

  if (cart.length === 0) {
    const empty = document.createElement("p");
    empty.className = "cart-empty";
    empty.textContent = "ยังไม่มีรายการในตะกร้าสาธิต";
    cartItemsEl.appendChild(empty);
    return;
  }

  cart.forEach((item) => {
    const row = document.createElement("div");
    row.className = "cart-item";

    const info = document.createElement("div");
    const title = document.createElement("strong");
    title.textContent = `VOID V1 — ${item.label}`;
    const meta = document.createElement("small");
    meta.textContent = `QTY ${item.qty} · ${formatTHB(item.price)}`;
    info.append(title, meta);

    const lineTotal = document.createElement("span");
    lineTotal.textContent = formatTHB(item.price * item.qty);

    row.append(info, lineTotal);
    cartItemsEl.appendChild(row);
  });
}

if (navCartTrigger) navCartTrigger.addEventListener("click", openCart);
if (cartClose) cartClose.addEventListener("click", closeCart);

if (btnAddCart) {
  btnAddCart.addEventListener("click", () => {
    const existing = cart.find((item) => item.id === activeFinish.id);
    if (existing) {
      existing.qty += 1;
    } else {
      cart.push({ ...activeFinish, qty: 1 });
    }
    renderCart();
    openCart();
    if (cartFeedback) {
      cartFeedback.textContent = `ADDED: VOID V1 (${activeFinish.label}) — DEMO STATE ONLY`;
    }
  });
}

if (btnClearCart) {
  btnClearCart.addEventListener("click", () => {
    cart.length = 0;
    renderCart();
    if (cartFeedback) cartFeedback.textContent = "DEMO CART CLEARED";
  });
}

// Initial state
if (prefersReducedMotion.matches) {
  currentProgress = 0.85;
  targetProgress = 0.85;
  applyExplosion(0.85);
  if (slider) slider.value = "85";
} else {
  applyExplosion(computeScrollProgress());
}
renderCart();
})();
