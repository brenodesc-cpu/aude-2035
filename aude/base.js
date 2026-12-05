// Aude site base: reveal on scroll and the agent chat. Every page loads this at the end of <body>.
(function () {
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var revealed = document.querySelectorAll("[data-reveal]");

  function playChat(chat) {
    if (reduce) { chat.classList.add("s1", "s3"); return; }
    chat.classList.add("s1");
    setTimeout(function () { chat.classList.add("s2"); }, 900);
    setTimeout(function () { chat.classList.add("s3"); }, 2300);
  }

  function show(el) {
    el.classList.add("in");
    if (el.classList.contains("chat")) playChat(el);
  }

  if (reduce || !("IntersectionObserver" in window)) {
    revealed.forEach(show);
  } else {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { show(e.target); io.unobserve(e.target); }
      });
    }, { threshold: 0.25, rootMargin: "0px 0px -8% 0px" });
    revealed.forEach(function (el) { io.observe(el); });
  }
})();
