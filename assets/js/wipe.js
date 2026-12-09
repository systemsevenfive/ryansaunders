(() => {
  document.querySelectorAll(".wipe").forEach((wipe) => {
    let dragging = false;
    const set = (value) => {
      const clamped = Math.max(0, Math.min(100, value));
      wipe.style.setProperty("--wipe", `${clamped}%`);
      wipe.setAttribute("aria-valuenow", String(Math.round(clamped)));
    };
    const fromPointer = (event) => {
      const rect = wipe.getBoundingClientRect();
      set(((event.clientX - rect.left) / rect.width) * 100);
    };
    wipe.addEventListener("pointerdown", (event) => {
      dragging = true;
      wipe.setPointerCapture(event.pointerId);
      fromPointer(event);
    });
    wipe.addEventListener("pointermove", (event) => { if (dragging) fromPointer(event); });
    wipe.addEventListener("pointerup", () => { dragging = false; });
    wipe.addEventListener("pointercancel", () => { dragging = false; });
    wipe.addEventListener("keydown", (event) => {
      const now = Number(wipe.getAttribute("aria-valuenow"));
      const next = { ArrowLeft: now - 5, ArrowRight: now + 5, Home: 0, End: 100 }[event.key];
      if (next === undefined) return;
      event.preventDefault();
      set(next);
    });
  });
})();
