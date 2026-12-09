(() => {
  const dialog = document.querySelector(".lightbox");
  if (!dialog) return;
  const view = dialog.appendChild(document.createElement("img"));
  const links = [...document.querySelectorAll("[data-lightbox]")];
  let index = 0;
  let opener = null;
  let startX = null;
  let swiped = false;

  const show = (i) => {
    index = (i + links.length) % links.length;
    view.src = links[index].href;
    view.alt = links[index].querySelector("img").alt;
  };

  links.forEach((link, i) => link.addEventListener("click", (event) => {
    event.preventDefault();
    opener = link;
    show(i);
    dialog.showModal();
  }));
  dialog.addEventListener("keydown", (event) => {
    if (event.key === "ArrowRight") show(index + 1);
    if (event.key === "ArrowLeft") show(index - 1);
  });
  dialog.addEventListener("pointerdown", (event) => {
    startX = event.clientX;
    swiped = false;
  });
  dialog.addEventListener("pointercancel", () => { startX = null; });
  dialog.addEventListener("pointerup", (event) => {
    if (startX === null) return;
    const dx = event.clientX - startX;
    startX = null;
    if (Math.abs(dx) > 40) {
      swiped = true;
      show(index + (dx < 0 ? 1 : -1));
    }
  });
  dialog.addEventListener("click", () => {
    if (swiped) {
      swiped = false;
      return;
    }
    dialog.close();
  });
  dialog.addEventListener("close", () => opener?.focus());
})();
