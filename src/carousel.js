// Turns the feature list on the overview page into a carousel. Without this script the features are listed one above
// another. The time each feature stays up is --slide-time in styles.css: the bar under it fills over that time, and
// the end of that animation moves on, so pausing the animation also holds the slide. It rotates until the reader moves
// through the features themselves, or presses pause; the play button starts it again.
(() => {
  const section = document.querySelector("#features");
  const list = section && section.querySelector(".features");
  if (!list) return;
  const slides = [...list.children];
  const reduced = matchMedia("(prefers-reduced-motion: reduce)");
  let held = false;
  let current = 0;

  function button(label, text, action) {
    const b = document.createElement("button");
    b.type = "button";
    b.setAttribute("aria-label", label);
    b.textContent = text;
    b.addEventListener("click", action);
    return b;
  }

  const controls = document.createElement("div");
  controls.className = "controls";
  const dots = slides.map((slide, n) => {
    const dot = button(slide.querySelector("h3").textContent, "", () => choose(n));
    dot.className = "dot";
    dot.append(document.createElement("i"));
    dot.addEventListener("animationend", () => show(current + 1, 1));
    return dot;
  });
  const pause = button("Pause", "❚❚", () => { held = !held; update(); });
  controls.append(...dots, pause);

  // the arrows stand on either side of the features
  const previous = button("Previous feature", "‹", () => choose(current - 1, -1));
  const next = button("Next feature", "›", () => choose(current + 1, 1));
  previous.className = next.className = "arrow";
  const stage = document.createElement("div");
  stage.className = "stage";

  function choose(n, direction) {               // the reader has taken over, so stop rotating
    held = true;
    show(n, direction);
    update();
  }

  function update() {
    section.classList.toggle("paused", held);
    if (!held) dots.forEach(dot => dot.classList.remove("full"));
    pause.textContent = held ? "▶" : "❚❚";
    pause.setAttribute("aria-label", held ? "Play" : "Pause");
    pause.hidden = reduced.matches;
  }

  // the old slide leaves and the new one comes in behind it: from the right going forward (1), the left going back (-1)
  function slide(from, to, direction) {
    slides.forEach(s => s.getAnimations().forEach(a => a.cancel()));
    if (from === to || reduced.matches) return;
    const timing = { duration: 450, easing: "ease-in-out" };
    const at = x => ({ transform: `translateX(${x}%)`, visibility: "visible" });
    slides[from].animate([at(0), at(-100 * direction)], timing);
    slides[to].animate([at(100 * direction), at(0)], timing);
  }

  function show(n, direction = Math.sign(n - current)) {
    const from = current;
    current = (n + slides.length) % slides.length;
    slide(from, current, direction);
    slides.forEach((slide, i) => slide.classList.toggle("on", i === current));
    dots.forEach((dot, i) => {
      dot.classList.remove("on", "full");
      dot.setAttribute("aria-current", i === current);
    });
    void controls.offsetWidth;                  // so that the bar starts again from empty
    dots[current].classList.add("on");
    dots[current].classList.toggle("full", held);    // nothing is counting down, so just mark the place
  }

  let startX = null;
  list.addEventListener("touchstart", e => { startX = e.touches[0].clientX; }, { passive: true });
  list.addEventListener("touchend", e => {
    const moved = e.changedTouches[0].clientX - startX;
    if (startX !== null && Math.abs(moved) > 50) choose(current + (moved < 0 ? 1 : -1), moved < 0 ? 1 : -1);
    startX = null;
  });

  reduced.addEventListener("change", update);

  list.before(stage);
  stage.append(previous, list, next);
  stage.after(controls);
  section.classList.add("carousel");
  show(0);
  update();
})();
