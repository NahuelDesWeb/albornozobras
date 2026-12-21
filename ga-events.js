(function () {
  var PLACEHOLDER = /X{4,}/;
  var PHONE_RE = /(?:\+?\d[\d\s().-]{6,}\d)/g;

  var ID_TO_SECTION = {
    inicio: "hero",
    "hero-video": "hero",
    soluciones: "proceso",
    "process-cards-grid": "proceso",
    nosotros: "nosotros",
    "about-slideshow-container": "nosotros",
    servicios: "servicios",
    proyectos: "galeria",
    "testimonial-grid": "testimonios",
    contacto: "contacto",
    "contact-cards-grid": "contacto",
    "map-container": "contacto",
    "map-iframe": "contacto",
    "map-hint": "contacto",
    faq: "faq"
  };

  var HEADING_TO_SECTION = [
    [/dicen nuestros clientes|testimon/i, "testimonios"],
    [/enamorarte|experto en reformas/i, "cierre"],
    [/preguntas frecuentes/i, "faq"],
    [/hablemos de tu obra/i, "contacto"],
    [/obras que hablan/i, "galeria"],
    [/soluciones directas/i, "servicios"],
    [/nuestro proceso|transparencia de principio/i, "proceso"],
    [/compromiso real/i, "nosotros"]
  ];

  function ready() {
    return typeof gtag === "function" &&
      window.GA_MEASUREMENT_ID &&
      !PLACEHOLDER.test(String(window.GA_MEASUREMENT_ID));
  }

  function send(name, params) {
    if (!ready()) return;
    gtag("event", name, params || {});
  }

  function redact(text) {
    return String(text || "").replace(PHONE_RE, "[telefono]");
  }

  function rawTextOf(el) {
    return (el.getAttribute("data-ga-label") ||
      el.getAttribute("aria-label") ||
      el.getAttribute("alt") ||
      el.getAttribute("title") ||
      (el.textContent || "")).replace(/\s+/g, " ").trim();
  }

  function textOf(el) {
    return redact(rawTextOf(el)).slice(0, 100);
  }

  function locationOf(el) {
    var explicit = el.getAttribute("data-ga-location");
    if (explicit) return explicit;
    var section = el.closest("[id]");
    if (section && section.id) return section.id;
    return (location.pathname || "/").replace(/\/$/, "") || "/";
  }

  function paramsFor(el, href) {
    return {
      button_location: locationOf(el),
      button_label: textOf(el),
      link_url: href || "",
      page_path: location.pathname || "/"
    };
  }

  function isWhatsApp(href) {
    return /(?:api\.)?whatsapp\.com|wa\.me/i.test(href);
  }

  function isTel(href) {
    return /^tel:/i.test(href);
  }

  function islandName(el) {
    var island = el.closest && el.closest("astro-island");
    if (!island) return "";
    var opts = island.getAttribute("opts") || "";
    var url = island.getAttribute("component-url") || "";
    var blob = (opts + " " + url).toLowerCase();
    if (blob.indexOf("navbar") !== -1) return "menu";
    if (blob.indexOf("cookieconsent") !== -1) return "cookies";
    if (blob.indexOf("backtotop") !== -1) return "utilidades";
    return "";
  }

  function headingSectionName(root) {
    if (!root || !root.querySelector) return "";
    var h = root.querySelector("h1, h2, h3");
    var t = h ? (h.textContent || "") : "";
    for (var i = 0; i < HEADING_TO_SECTION.length; i++) {
      if (HEADING_TO_SECTION[i][0].test(t)) return HEADING_TO_SECTION[i][1];
    }
    return "";
  }

  function sectionInfo(el) {
    var tagged = el.closest("[data-ga-section]");
    if (tagged) {
      return { name: tagged.getAttribute("data-ga-section") || "otros", root: tagged };
    }
    var named = islandName(el);
    if (named) return { name: named, root: el.closest("astro-island") };
    var footer = el.closest("footer");
    if (footer) return { name: "footer", root: footer };
    var nav = el.closest("nav, header");
    if (nav) return { name: "menu", root: nav };
    var section = el.closest("section");
    if (section) {
      if (section.id && ID_TO_SECTION[section.id]) {
        return { name: ID_TO_SECTION[section.id], root: section };
      }
      var byHeading = headingSectionName(section);
      if (byHeading) return { name: byHeading, root: section };
      if (section.id) return { name: section.id, root: section };
      return { name: "otros", root: section };
    }
    var withId = el.closest("[id]");
    if (withId && ID_TO_SECTION[withId.id]) {
      var owner = withId.closest("section") || withId;
      return { name: ID_TO_SECTION[withId.id], root: owner };
    }
    var main = el.closest("main");
    if (main) return { name: "contenido", root: main };
    return { name: "otros", root: document.body };
  }

  function elementType(el, clicked) {
    var tag = (el.tagName || "").toLowerCase();
    if (tag === "button" || el.getAttribute("role") === "button") return "button";
    if (tag === "a" || el.getAttribute("role") === "link") return "link";
    if (tag === "img" || tag === "picture" || tag === "svg" || tag === "video" || tag === "source") return "image";
    if (/\bcard\b/i.test(el.className || "") || (el.getAttribute("class") || "").indexOf("card") !== -1) return "card";
    if (clicked && clicked.closest && clicked.closest("img, picture, svg, video")) return "image";
    return "other";
  }

  function closestTarget(clicked) {
    if (!clicked || clicked.nodeType !== 1) {
      clicked = clicked && clicked.parentElement;
    }
    if (!clicked) return null;
    var interactive = clicked.closest("a, button, [role='button'], [role='link'], summary, label");
    if (interactive) return interactive;
    var card = clicked.closest("[class*='card']");
    if (card) return card;
    var media = clicked.closest("img, picture, svg, video");
    if (media) return media;
    var heading = clicked.closest("h1, h2, h3, h4, h5, h6, li, p");
    if (heading) return heading;
    return clicked;
  }

  var TRACKABLE = "a, button, [role='button'], [role='link'], summary, [class*='card'], img, video, h1, h2, h3, h4";

  function clickPosition(root, target) {
    if (!root || !root.querySelectorAll) return "0";
    var list = root.querySelectorAll(TRACKABLE);
    for (var i = 0; i < list.length; i++) {
      if (list[i] === target || list[i].contains(target) && target.closest(TRACKABLE) === list[i]) {
        return String(i + 1);
      }
    }
    for (var j = 0; j < list.length; j++) {
      if (target.contains && target.contains(list[j])) return String(j + 1);
    }
    return list.length ? String(list.length) : "0";
  }

  function classNameOf(el) {
    var cls = (el.getAttribute("class") || "").replace(/\s+/g, " ").trim();
    return cls.slice(0, 100);
  }

  function linkUrlOf(el) {
    if (!el) return "";
    var href = el.href || el.getAttribute("href") || "";
    if (el.tagName && el.tagName.toLowerCase() === "a") return href;
    var inner = el.querySelector && el.querySelector("a[href]");
    return inner ? (inner.href || inner.getAttribute("href") || "") : "";
  }

  function sendSectionClick(clicked) {
    var target = closestTarget(clicked);
    if (!target) return;
    var tag = (target.tagName || "").toLowerCase();
    if (tag === "html" || tag === "body" || tag === "script" || tag === "style") return;
    var info = sectionInfo(target);
    var name = info.name || "otros";
    var eventName = "click_" + name.replace(/[^a-z0-9_]/gi, "_").slice(0, 30);
    var href = linkUrlOf(target);
    send(eventName, {
      section_name: name,
      element_label: textOf(target) || "(sin texto)",
      element_type: elementType(target, clicked),
      element_id: target.id || "",
      element_class: classNameOf(target),
      link_url: href,
      click_position: clickPosition(info.root, target),
      page_path: location.pathname || "/"
    });
  }

  document.addEventListener("click", function (e) {
    var clicked = e.target;
    var a = clicked && clicked.closest && clicked.closest("a");
    if (a) {
      var href = a.href || a.getAttribute("href") || "";
      if (href && isWhatsApp(href)) {
        send("whatsapp_click", paramsFor(a, href));
      } else if (href && isTel(href)) {
        send("phone_call_click", paramsFor(a, href));
      }
    }
    sendSectionClick(clicked);
  }, true);

  function looksSuccessful(form) {
    if (form.getAttribute("data-ga-lead-success") === "true") return true;
    if (form.classList.contains("is-success") || form.classList.contains("success")) return true;
    var msg = form.querySelector("[data-ga-lead-success], .form-success, .w-form-done");
    return !!(msg && msg.offsetParent !== null);
  }

  function hookForm(form) {
    if (form.getAttribute("data-ga-bound") === "1") return;
    form.setAttribute("data-ga-bound", "1");

    form.addEventListener("submit", function () {
      var base = {
        form_id: form.id || "",
        form_name: form.getAttribute("name") || form.getAttribute("aria-label") || "",
        button_location: locationOf(form),
        page_path: location.pathname || "/"
      };
      send("form_submit", base);
      if (looksSuccessful(form)) {
        send("generate_lead", Object.assign({ method: "form" }, base));
      }
    });
  }

  function hookAllForms() {
    var forms = document.querySelectorAll("form");
    for (var i = 0; i < forms.length; i++) hookForm(forms[i]);
  }

  hookAllForms();
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", hookAllForms);
  }
  if (typeof MutationObserver === "function") {
    var obs = new MutationObserver(hookAllForms);
    if (document.documentElement) {
      obs.observe(document.documentElement, { childList: true, subtree: true });
    }
  }
})();
