(() => {
  const sections = ["cinematography", "gaming"];
  const items = [...document.querySelectorAll(".reel-item")];
  const links = [...document.querySelectorAll("[data-filter]")];
  const reel = document.querySelector(".reel");
  const still = matchMedia("(prefers-reduced-motion: reduce)");

  function apply(scroll) {
    const hash = location.hash.slice(1);
    const active = sections.includes(hash) ? hash : null;
    items.forEach((item) => { item.hidden = active !== null && item.dataset.section !== active; });
    links.forEach((link) => {
      if (link.dataset.filter === active) link.setAttribute("aria-current", "true");
      else link.removeAttribute("aria-current");
    });
    if (active && scroll && reel) reel.scrollIntoView({ behavior: still.matches ? "auto" : "smooth" });
  }

  links.forEach((link) => link.addEventListener("click", (event) => {
    if (link.dataset.filter !== location.hash.slice(1)) return;
    event.preventDefault();
    history.replaceState(null, "", "/");
    apply(false);
  }));
  addEventListener("hashchange", () => apply(true));
  apply(true);
})();
