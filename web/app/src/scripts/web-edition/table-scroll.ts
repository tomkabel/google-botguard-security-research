// Scroll cue for the paper's tables: a table wider than its column scrolls sideways inside .table-scroll. This marks which
// edges still hide content (data-scroll="left", "right" or "left right"); web-edition.css fades those edges.
function update(el: HTMLElement) {
  const max = el.scrollWidth - el.clientWidth;
  const sides: string[] = [];
  if (max > 1 && el.scrollLeft > 1) sides.push("left");
  if (max > 1 && el.scrollLeft < max - 1) sides.push("right");
  if (sides.length) el.setAttribute("data-scroll", sides.join(" "));
  else el.removeAttribute("data-scroll");
}

function init() {
  document.querySelectorAll<HTMLElement>(".table-scroll").forEach((el) => {
    update(el);
    el.addEventListener("scroll", () => update(el), { passive: true });
    if (typeof ResizeObserver !== "undefined") {
      const ro = new ResizeObserver(() => update(el));
      ro.observe(el);
      const table = el.querySelector("table");
      if (table) ro.observe(table);
    }
  });
}

if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init, { once: true });
else init();
