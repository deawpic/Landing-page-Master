(() => {
  const prefersReducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
  const root = document.documentElement;

  /* ---------------------------------------
     1. Header Mobile Menu Toggle
     --------------------------------------- */
  const menuToggle = document.getElementById("menu-toggle");
  const mobileMenu = document.getElementById("mobile-menu");
  if (menuToggle && mobileMenu) {
    menuToggle.addEventListener("click", () => {
      const isOpen = mobileMenu.classList.toggle("is-open");
      menuToggle.setAttribute("aria-expanded", String(isOpen));
    });
    mobileMenu.querySelectorAll("a").forEach((link) => {
      link.addEventListener("click", () => {
        mobileMenu.classList.remove("is-open");
        menuToggle.setAttribute("aria-expanded", "false");
      });
    });
  }

  /* ---------------------------------------
     2. Hero Pointer-Driven Lighting & Tilt
     --------------------------------------- */
  const hero = document.querySelector(".hero");
  const tiltEl = document.getElementById("hero-bike-tilt");
  if (hero && tiltEl && window.matchMedia("(pointer: fine)").matches && !prefersReducedMotion.matches) {
    let rafId = 0;
    let targetMx = 52;
    let targetMy = 44;
    let targetRx = 0;
    let targetRy = 0;

    hero.addEventListener("pointermove", (event) => {
      const rect = hero.getBoundingClientRect();
      const nx = (event.clientX - rect.left) / rect.width;
      const ny = (event.clientY - rect.top) / rect.height;
      targetMx = Math.round(nx * 1000) / 10;
      targetMy = Math.round(ny * 1000) / 10;
      targetRy = (nx - 0.5) * 6;
      targetRx = (0.5 - ny) * 4;

      if (!rafId) {
        rafId = window.requestAnimationFrame(() => {
          hero.style.setProperty("--mx", `${targetMx}%`);
          hero.style.setProperty("--my", `${targetMy}%`);
          tiltEl.style.setProperty("--tilt-x", `${targetRx.toFixed(2)}deg`);
          tiltEl.style.setProperty("--tilt-y", `${targetRy.toFixed(2)}deg`);
          rafId = 0;
        });
      }
    });

    hero.addEventListener("pointerleave", () => {
      tiltEl.style.setProperty("--tilt-x", "0deg");
      tiltEl.style.setProperty("--tilt-y", "0deg");
    });
  }

  /* ---------------------------------------
     3. Mechanical State Switcher (Step 2)
     --------------------------------------- */
  const explodedStage = document.getElementById("exploded-stage");
  const stateLabel = document.getElementById("state-label");
  const stateButtons = document.querySelectorAll("[data-bike-state]");
  const stateNames = {
    assembled: "Assembled",
    exploded: "Exploded View",
    folded: "Folded State",
  };

  stateButtons.forEach((btn) => {
    btn.addEventListener("click", () => {
      const next = btn.getAttribute("data-bike-state");
      if (!explodedStage || !next) return;
      explodedStage.setAttribute("data-state", next);
      if (stateLabel) stateLabel.textContent = stateNames[next] || next;
      stateButtons.forEach((b) => b.setAttribute("aria-pressed", String(b === btn)));
    });
  });

  /* ---------------------------------------
     4. Acoustic Freehub Soundwave Canvas
     --------------------------------------- */
  const canvas = document.getElementById("acoustic-canvas");
  const waveToggle = document.getElementById("wave-toggle");
  if (canvas && canvas.getContext) {
    const ctx = canvas.getContext("2d");
    let phase = 0;
    let running = !prefersReducedMotion.matches;
    let waveRaf = 0;

    const drawWave = () => {
      const w = canvas.width;
      const h = canvas.height;
      ctx.clearRect(0, 0, w, h);

      // Subtle center hairline
      ctx.strokeStyle = "rgba(212, 212, 216, 0.16)";
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.moveTo(0, h / 2);
      ctx.lineTo(w, h / 2);
      ctx.stroke();

      // Primary freehub pulse envelope
      ctx.strokeStyle = "#F5F5F4";
      ctx.lineWidth = 1.8;
      ctx.beginPath();
      for (let x = 0; x <= w; x += 3) {
        const norm = x / w;
        const envelope = Math.sin(norm * Math.PI);
        const tick = Math.pow(Math.abs(Math.sin(norm * 24 - phase * 1.4)), 6) * 28;
        const carrier = Math.sin(norm * 18 - phase) * 10;
        const y = h / 2 + (carrier - tick * Math.sign(Math.sin(norm * 48 - phase))) * envelope;
        if (x === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
      }
      ctx.stroke();

      // Secondary harmonic
      ctx.strokeStyle = "rgba(212, 212, 216, 0.42)";
      ctx.lineWidth = 1;
      ctx.beginPath();
      for (let x = 0; x <= w; x += 4) {
        const norm = x / w;
        const envelope = Math.sin(norm * Math.PI);
        const y = h / 2 + Math.sin(norm * 32 - phase * 0.7) * 16 * envelope;
        if (x === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
      }
      ctx.stroke();
    };

    const tickWave = () => {
      if (!running) return;
      phase += 0.04;
      drawWave();
      waveRaf = window.requestAnimationFrame(tickWave);
    };

    drawWave();
    if (running) {
      waveRaf = window.requestAnimationFrame(tickWave);
    } else if (waveToggle) {
      waveToggle.textContent = "Play Wave";
      waveToggle.setAttribute("aria-pressed", "false");
    }

    if (waveToggle) {
      waveToggle.addEventListener("click", () => {
        running = !running;
        waveToggle.textContent = running ? "Pause Wave" : "Play Wave";
        waveToggle.setAttribute("aria-pressed", String(running));
        if (running) {
          waveRaf = window.requestAnimationFrame(tickWave);
        } else if (waveRaf) {
          window.cancelAnimationFrame(waveRaf);
        }
      });
    }
  }

  /* ---------------------------------------
     5. Finish Configurator & Demo Bag Cart
     --------------------------------------- */
  const FINISHES = {
    obsidian: {
      name: "Obsidian Matte",
      price: 29900,
      hi: "#3a3a40",
      mid: "#1a1a1e",
      lo: "#0d0d0f",
      rim: "#d4d4d8",
      saddle: "#1d1c1b",
    },
    titanium: {
      name: "Raw Titanium",
      price: 32900,
      hi: "#a1a6af",
      mid: "#6e737c",
      lo: "#383b41",
      rim: "#f5f5f4",
      saddle: "#222120",
    },
    bronze: {
      name: "Graphite Bronze",
      price: 31500,
      hi: "#766559",
      mid: "#4b3f37",
      lo: "#241f1c",
      rim: "#c8b8a8",
      saddle: "#2b2420",
    },
  };

  let activeFinish = "obsidian";
  const swatchBtns = document.querySelectorAll("[data-finish]");
  const configPrice = document.getElementById("config-price");
  const configFinishName = document.getElementById("config-finish-name");

  const formatTHB = (val) => `฿${val.toLocaleString("en-US")}`;

  swatchBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      const key = btn.getAttribute("data-finish");
      const fin = FINISHES[key];
      if (!fin) return;
      activeFinish = key;
      root.style.setProperty("--bike-frame-hi", fin.hi);
      root.style.setProperty("--bike-frame-mid", fin.mid);
      root.style.setProperty("--bike-frame-lo", fin.lo);
      root.style.setProperty("--bike-rim", fin.rim);
      root.style.setProperty("--bike-saddle", fin.saddle);
      if (configPrice) configPrice.textContent = formatTHB(fin.price);
      if (configFinishName) configFinishName.textContent = `${fin.name} · [Demo Data]`;
      swatchBtns.forEach((b) => b.setAttribute("aria-pressed", String(b === btn)));
    });
  });

  // Demo Cart state (in-memory only)
  const cart = new Map();
  const bagToggle = document.getElementById("bag-toggle");
  const bagCount = document.getElementById("bag-count");
  const drawerBackdrop = document.getElementById("drawer-backdrop");
  const drawerClose = document.getElementById("drawer-close");
  const bagItemsEl = document.getElementById("bag-items");
  const bagSubtotalEl = document.getElementById("bag-subtotal");
  const addToBagBtn = document.getElementById("add-to-bag");
  const demoCheckoutBtn = document.getElementById("demo-checkout");
  const checkoutFeedback = document.getElementById("checkout-feedback");

  const openDrawer = () => {
    if (!drawerBackdrop) return;
    drawerBackdrop.hidden = false;
    if (drawerClose) drawerClose.focus();
  };

  const closeDrawer = () => {
    if (!drawerBackdrop) return;
    drawerBackdrop.hidden = true;
    if (bagToggle) bagToggle.focus();
  };

  const renderCart = () => {
    let totalQty = 0;
    let subtotal = 0;
    cart.forEach((qty, key) => {
      totalQty += qty;
      subtotal += qty * FINISHES[key].price;
    });
    if (bagCount) bagCount.textContent = `(${totalQty})`;
    if (bagSubtotalEl) bagSubtotalEl.textContent = formatTHB(subtotal);
    if (!bagItemsEl) return;

    bagItemsEl.replaceChildren();
    if (totalQty === 0) {
      const empty = document.createElement("p");
      empty.className = "bag-empty";
      empty.textContent = "ยังไม่มีรายการในกระเป๋า";
      bagItemsEl.appendChild(empty);
      return;
    }

    cart.forEach((qty, key) => {
      const fin = FINISHES[key];
      const item = document.createElement("div");
      item.className = "bag-item";

      const top = document.createElement("div");
      top.className = "bag-item-top";
      const title = document.createElement("span");
      title.textContent = `WOW BIKE — ${fin.name}`;
      const price = document.createElement("span");
      price.textContent = formatTHB(fin.price * qty);
      top.append(title, price);

      const controls = document.createElement("div");
      controls.className = "bag-item-controls";

      const qtyWrap = document.createElement("div");
      qtyWrap.className = "qty-controls";
      const minusBtn = document.createElement("button");
      minusBtn.type = "button";
      minusBtn.textContent = "−";
      minusBtn.setAttribute("aria-label", `Decrease quantity of ${fin.name}`);
      minusBtn.addEventListener("click", () => {
        if (qty <= 1) cart.delete(key);
        else cart.set(key, qty - 1);
        renderCart();
      });

      const qtyText = document.createElement("span");
      qtyText.textContent = String(qty);

      const plusBtn = document.createElement("button");
      plusBtn.type = "button";
      plusBtn.textContent = "+";
      plusBtn.setAttribute("aria-label", `Increase quantity of ${fin.name}`);
      plusBtn.addEventListener("click", () => {
        cart.set(key, qty + 1);
        renderCart();
      });

      qtyWrap.append(minusBtn, qtyText, plusBtn);

      const removeBtn = document.createElement("button");
      removeBtn.type = "button";
      removeBtn.className = "btn-ghost";
      removeBtn.textContent = "Remove";
      removeBtn.addEventListener("click", () => {
        cart.delete(key);
        renderCart();
      });

      controls.append(qtyWrap, removeBtn);
      item.append(top, controls);
      bagItemsEl.appendChild(item);
    });
  };

  if (addToBagBtn) {
    addToBagBtn.addEventListener("click", () => {
      cart.set(activeFinish, (cart.get(activeFinish) || 0) + 1);
      if (checkoutFeedback) checkoutFeedback.hidden = true;
      renderCart();
      openDrawer();
    });
  }

  if (bagToggle) bagToggle.addEventListener("click", openDrawer);
  if (drawerClose) drawerClose.addEventListener("click", closeDrawer);
  if (drawerBackdrop) {
    drawerBackdrop.addEventListener("click", (event) => {
      if (event.target === drawerBackdrop) closeDrawer();
    });
  }
  window.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && drawerBackdrop && !drawerBackdrop.hidden) {
      closeDrawer();
    }
  });

  if (demoCheckoutBtn) {
    demoCheckoutBtn.addEventListener("click", () => {
      if (!checkoutFeedback) return;
      checkoutFeedback.hidden = false;
      if (cart.size === 0) {
        checkoutFeedback.textContent = "กรุณาเลือกสีจักรยานและเพิ่มลงกระเป๋าก่อนยืนยัน";
      } else {
        checkoutFeedback.textContent = "บันทึกคำสั่ง Pre-order ตัวอย่างเรียบร้อยแล้ว [Demo Data — ไม่มีการตัดเงินจริง]";
      }
    });
  }

  /* ---------------------------------------
     6. Inquiry & Test Ride Form Validation
     --------------------------------------- */
  const inquiryForm = document.getElementById("inquiry-form");
  const formFeedback = document.getElementById("form-feedback");
  if (inquiryForm && formFeedback) {
    inquiryForm.addEventListener("submit", (event) => {
      event.preventDefault();
      const nameVal = document.getElementById("inq-name")?.value.trim() || "";
      const contactVal = document.getElementById("inq-contact")?.value.trim() || "";
      const topicEl = document.getElementById("inq-topic");
      const topicText = topicEl?.options[topicEl.selectedIndex]?.text || "";

      formFeedback.hidden = false;
      if (!nameVal || !contactVal) {
        formFeedback.textContent = "กรุณากรอกชื่อและช่องทางติดต่อกลับให้ครบถ้วน";
        return;
      }
      formFeedback.textContent = `รับเรื่อง "${topicText}" ของคุณ ${nameVal} เรียบร้อยแล้ว [Demo Data — ยังไม่ได้ส่งข้อมูลออกภายนอก]`;
      inquiryForm.reset();
    });
  }
})();
