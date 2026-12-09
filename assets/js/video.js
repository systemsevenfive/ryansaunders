(() => {
  document.querySelectorAll(".facade").forEach((facade) => facade.addEventListener("click", (event) => {
    event.preventDefault();
    const frame = document.createElement("iframe");
    frame.src = `https://www.youtube-nocookie.com/embed/${encodeURIComponent(facade.dataset.youtube)}?autoplay=1`;
    frame.allow = "autoplay; encrypted-media; picture-in-picture";
    frame.allowFullscreen = true;
    frame.title = document.title;
    facade.replaceWith(frame);
    frame.focus();
  }));
})();
