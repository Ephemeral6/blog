(function () {
  var root = document.documentElement;
  var button = document.querySelector(".theme-toggle");
  if (button) {
    var media = window.matchMedia ? window.matchMedia("(prefers-color-scheme: dark)") : null;
    var current = function () {
      var set = root.getAttribute("data-theme");
      if (set === "light" || set === "dark") return set;
      return media && media.matches ? "dark" : "light";
    };
    var sync = function () {
      button.setAttribute("aria-pressed", current() === "dark" ? "true" : "false");
    };
    button.addEventListener("click", function () {
      var next = current() === "dark" ? "light" : "dark";
      root.setAttribute("data-theme", next);
      try { localStorage.setItem("theme", next); } catch (e) {}
      sync();
    });
    sync();
  }

  var article = document.querySelector(".article[data-chars]");
  if (!article) return;
  var blocks = Array.prototype.slice.call(article.children).filter(function (el) {
    return el.hasAttribute("data-c");
  });
  var total = parseInt(article.getAttribute("data-chars"), 10) || 0;
  var ctx = document.querySelector(".ctx");
  var out = ctx ? ctx.querySelector(".ctx-n") : null;
  var links = Array.prototype.slice.call(document.querySelectorAll(".ar-toc a[href^='#']"));
  var heads = links.map(function (a) { return document.getElementById(a.getAttribute("href").slice(1)); });
  var fmt = window.Intl && Intl.NumberFormat ? new Intl.NumberFormat("en-US") : null;
  if (ctx && total > 0) ctx.hidden = false;
  var pending = false;

  function update() {
    pending = false;
    var line = window.innerHeight * 0.4;
    var read = 0;
    for (var i = 0; i < blocks.length; i++) {
      var r = blocks[i].getBoundingClientRect();
      var c = parseInt(blocks[i].getAttribute("data-c"), 10) || 0;
      if (r.bottom <= line) read += c;
      else if (r.top < line && r.height > 0) read += c * (line - r.top) / r.height;
    }
    var doc = document.documentElement;
    if (window.innerHeight + window.scrollY >= doc.scrollHeight - 2) read = total;
    read = Math.max(0, Math.min(total, Math.round(read)));
    if (out) out.textContent = fmt ? fmt.format(read) : String(read);
    var active = -1;
    for (var j = 0; j < heads.length; j++) {
      if (heads[j] && heads[j].getBoundingClientRect().top < window.innerHeight * 0.3) active = j;
    }
    for (var k = 0; k < links.length; k++) {
      if (k === active) {
        links[k].classList.add("current");
        links[k].setAttribute("aria-current", "true");
      } else {
        links[k].classList.remove("current");
        links[k].removeAttribute("aria-current");
      }
    }
  }

  function schedule() {
    if (pending) return;
    pending = true;
    window.requestAnimationFrame(update);
  }

  window.addEventListener("scroll", schedule, { passive: true });
  window.addEventListener("resize", schedule);
  update();
})();
