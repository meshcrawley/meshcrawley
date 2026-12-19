/* Crawley Mesh Community - site.js
 *
 * 1. Shows the small-screen menu button and toggles the nav (aria-expanded).
 * 2. Opens the FAQ item a link points to (e.g. /host/#faq-legal).
 * 3. Turns menu groups into buttons that open their list of links,
 *    also on mouse hover on wide screens.
 * 4. Loads the home page's coverage map only when the button is pressed.
 */
(() => {
  "use strict";

  const button = document.querySelector(".nav-toggle");
  const nav = button && document.getElementById(button.getAttribute("aria-controls"));
  if (!nav) return;

  const isOpen = () => button.getAttribute("aria-expanded") === "true";
  const setOpen = (open) => button.setAttribute("aria-expanded", String(open));

  setOpen(false);
  button.hidden = false;

  button.addEventListener("click", () => setOpen(!isOpen()));

  // Escape closes the menu and puts focus back on the button.
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && isOpen() && !event.defaultPrevented) {
      setOpen(false);
      button.focus();
    }
  });
})();

(() => {
  "use strict";

  // Open the <details> that is, or contains, the #fragment target.
  const openTarget = () => {
    let id;
    try {
      id = decodeURIComponent(location.hash.slice(1));
    } catch {
      return;
    }
    const target = id && document.getElementById(id);
    for (let el = target; el; el = el.parentElement) {
      if (el.tagName === "DETAILS") el.open = true;
    }
  };

  openTarget();
  window.addEventListener("hashchange", openTarget);
})();

(() => {
  "use strict";

  const hoverable = window.matchMedia("(min-width: 52rem) and (hover: hover) and (pointer: fine)");
  const CLOSE_DELAY = 300; // ms after the mouse leaves before a hover-opened list closes

  // Swap each group's link for a button that controls its list.
  const menus = [...document.querySelectorAll(".site-nav__group")]
    .map((li) => ({ li, link: li.querySelector(".site-nav__parent"), list: li.querySelector(".site-nav__sub[id]") }))
    .filter(({ link, list }) => link && list)
    .map(({ li, link, list }) => {
      const button = document.createElement("button");
      button.type = "button";
      button.className = "site-nav__toggle";
      button.textContent = link.textContent;
      button.setAttribute("aria-expanded", "false");
      button.setAttribute("aria-controls", list.id);
      link.replaceWith(button);
      list.hidden = true;
      li.classList.add("site-nav__group--enhanced");
      return { li, button, list, timer: 0, byHover: false };
    });
  if (!menus.length) return;

  const isOpen = (menu) => menu.button.getAttribute("aria-expanded") === "true";

  const setOpen = (menu, open, byHover = false) => {
    clearTimeout(menu.timer);
    menu.byHover = open && byHover;
    menu.button.setAttribute("aria-expanded", String(open));
    menu.list.hidden = !open;
  };

  // Closes a list, moving focus to its button if focus was inside the list.
  const close = (menu) => {
    const hadFocus = menu.list.contains(document.activeElement);
    setOpen(menu, false);
    if (hadFocus) menu.button.focus();
  };

  const closeOthers = (keep) => menus.forEach((m) => m !== keep && setOpen(m, false));

  menus.forEach((menu) => {
    // A click toggles the list, and keeps open a list the mouse opened.
    menu.button.addEventListener("click", () => {
      closeOthers(menu);
      setOpen(menu, !isOpen(menu) || menu.byHover);
    });

    menu.li.addEventListener("pointerenter", (event) => {
      if (event.pointerType !== "mouse" || !hoverable.matches) return;
      closeOthers(menu);
      if (isOpen(menu)) clearTimeout(menu.timer);
      else setOpen(menu, true, true);
    });

    menu.li.addEventListener("pointerleave", (event) => {
      if (event.pointerType !== "mouse" || !menu.byHover) return;
      menu.timer = setTimeout(() => setOpen(menu, false), CLOSE_DELAY);
    });

    // Focus inside keeps an open list open, even one the mouse opened.
    menu.li.addEventListener("focusin", () => {
      clearTimeout(menu.timer);
      menu.byHover = false;
    });

    // Tabbing out of the group closes its list.
    menu.li.addEventListener("focusout", (event) => {
      if (event.relatedTarget && !menu.li.contains(event.relatedTarget)) setOpen(menu, false);
    });
  });

  // A click anywhere else closes any open list.
  document.addEventListener("click", (event) => {
    menus.forEach((m) => !m.li.contains(event.target) && setOpen(m, false));
  });

  // Escape closes an open list first, before the small-screen menu.
  document.addEventListener(
    "keydown",
    (event) => {
      if (event.key !== "Escape") return;
      const open = menus.find(isOpen);
      if (!open) return;
      event.preventDefault();
      close(open);
    },
    true,
  );

  hoverable.addEventListener("change", () => menus.forEach(close));
})();

(() => {
  "use strict";

  // Shows the button, and swaps the box for the map's iframe when it's pressed.
  document.querySelectorAll("[data-embed-src]").forEach((box) => {
    const button = box.querySelector(".map__load");
    if (!button || !box.dataset.embedTitle) return;
    box.hidden = false;
    button.addEventListener("click", () => {
      const frame = document.createElement("iframe");
      frame.className = "map";
      frame.title = box.dataset.embedTitle;
      frame.referrerPolicy = "no-referrer";
      frame.src = box.dataset.embedSrc;
      box.replaceWith(frame);
      frame.focus({ preventScroll: true });
    });
  });
})();
