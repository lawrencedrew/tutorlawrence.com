// MailerLite sign-up forms. The third-party scripts (Google reCAPTCHA and
// MailerLite) load only once a visitor starts using a form, so reading a page
// stores nothing on their device. See /cookies.
(function () {
  var boxes = [].slice.call(document.querySelectorAll(".ml-subscribe-form"));
  var forms = [];
  var takel = [];
  boxes.forEach(function (box) {
    var m = box.className.match(/ml-subscribe-form-(\d+)/);
    var f = box.querySelector("form.ml-block-form");
    if (!m || !f) return;
    var id = m[1];
    window["ml_webform_success_" + id] = function () {
      var $ = window.ml_jQuery || window.jQuery;
      $(".ml-subscribe-form-" + id + " .row-success").show();
      $(".ml-subscribe-form-" + id + " .row-form").hide();
    };
    forms.push(f);
    takel.push((f.getAttribute("action") || "").replace(/\/subscribe$/, "/takel"));
  });
  if (!forms.length) return;
  var done = false;
  function load() {
    if (done) return;
    done = true;
    ["https://www.google.com/recaptcha/api.js",
     "https://groot.mailerlite.com/js/w/webforms.min.js?v83147fa8ce2d95cb73ece7f28b469519"].forEach(function (u) {
      var s = document.createElement("script");
      s.src = u;
      s.async = true;
      document.body.appendChild(s);
    });
    takel.forEach(function (u) { fetch(u).catch(function () {}); });
  }
  forms.forEach(function (f) {
    ["focusin", "pointerdown"].forEach(function (e) { f.addEventListener(e, load, { once: true }); });
    f.addEventListener("submit", function (ev) {
      if (!window.grecaptcha) { ev.preventDefault(); load(); }
    });
  });
})();
