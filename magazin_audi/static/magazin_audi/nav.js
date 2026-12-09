const menu = document.getElementById("navigatie");
const toggle = document.querySelector(".menu-toggle");
const compact = window.matchMedia("(max-width: 860px)");

function setOpen(open) {
  toggle.setAttribute("aria-expanded", String(open));
  menu.hidden = compact.matches && !open;
}
function adapt() {
  toggle.hidden = !compact.matches;
  setOpen(false);
}
adapt();
compact.addEventListener("change", adapt);
toggle.addEventListener("click", () => setOpen(toggle.getAttribute("aria-expanded") !== "true"));
document.addEventListener("keydown", (event) => {
  if (event.key === "Escape" && compact.matches && !menu.hidden) {
    setOpen(false);
    toggle.focus();
  }
});
for (const link of menu.querySelectorAll("a")) {
  if (link.pathname === location.pathname) link.setAttribute("aria-current", "page");
}
