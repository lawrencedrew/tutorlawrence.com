/* Quiz pages: check answers in the browser. Nothing is stored or sent anywhere. */
(function () {
  var quiz = document.querySelector(".quiz");
  if (!quiz) return;

  var items = Array.prototype.slice.call(quiz.querySelectorAll(".q"));
  var total = items.length;
  var countEl = quiz.querySelector(".quiz-count");
  var scoreEl = quiz.querySelector(".quiz-score");
  var trackOk = quiz.querySelector(".quiz-track i");
  var trackNo = quiz.querySelector(".quiz-track b");
  var result = quiz.querySelector(".quiz-result");
  var RIGHT = ["Yes!", "That's it.", "Correct.", "Spot on.", "Well done."];
  var WRONG = "Not quite.";
  var bands = quiz.dataset.bands ? JSON.parse(quiz.dataset.bands) : null;
  var levelEl = quiz.querySelector(".quiz-result-level");

  // One spoken message per answer for screen readers.
  var live = document.createElement("p");
  live.className = "visually-hidden";
  live.setAttribute("role", "status");
  quiz.appendChild(live);

  function norm(s) {
    return s.toLowerCase()
      .replace(/[\u2018\u2019\u02bc`]/g, "'")
      .replace(/[.,!?;:"\u201c\u201d]/g, "")
      .replace(/\s+/g, " ")
      .trim();
  }

  function distance(a, b) {
    var m = a.length, n = b.length, d = [], i, j;
    for (i = 0; i <= m; i++) { d[i] = [i]; }
    for (j = 0; j <= n; j++) { d[0][j] = j; }
    for (i = 1; i <= m; i++) {
      for (j = 1; j <= n; j++) {
        d[i][j] = Math.min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
      }
    }
    return d[m][n];
  }

  function show(item, ok, correctText) {
    item.classList.add(ok ? "is-right" : "is-wrong");
    item.dataset.done = ok ? "right" : "wrong";
    var fb = item.querySelector(".q-feedback");
    var verdict = fb.querySelector(".q-verdict");
    var n = items.indexOf(item);
    verdict.textContent = ok ? RIGHT[n % RIGHT.length] : WRONG;
    var ans = fb.querySelector(".q-answer");
    if (ans) {
      ans.textContent = ok ? "" : "Answer: " + correctText;
      ans.hidden = ok;
    }
    fb.hidden = false;
    update();
    live.textContent = verdict.textContent + (ok ? " " : " Answer: " + correctText + ". ")
      + fb.querySelector(".q-explain").textContent
      + (result.hidden ? "" : " Quiz finished. Your score: " + result.querySelector(".quiz-result-score").textContent + ".");
  }

  function update() {
    var done = 0, right = 0;
    items.forEach(function (it) {
      if (it.hidden) return;
      if (it.dataset.done) done++;
      if (it.dataset.done === "right") right++;
    });
    var shown = items.filter(function (it) { return !it.hidden; }).length;
    countEl.textContent = done + " of " + shown + " answered";
    scoreEl.textContent = "Score " + right;
    trackOk.style.width = (right / shown * 100) + "%";
    trackNo.style.width = ((done - right) / shown * 100) + "%";
    if (done === shown) finish(right, shown);
  }

  function finish(right, shown) {
    var pct = right / shown;
    var msg = pct === 1 ? "A perfect score. These are clearly part of your English already."
      : pct >= 0.8 ? "Excellent work. Read the explanations for the few you missed."
      : pct >= 0.6 ? "A good result. Read the explanations for the ones you missed, then practise them again."
      : "These are worth working on. Read the explanations, then try the ones you missed again.";
    result.querySelector(".quiz-result-score").textContent = right + " out of " + shown;
    if (bands && levelEl) {
      levelEl.hidden = true;
      var lb = quiz.querySelector(".level-signup");
      if (lb && shown !== total) lb.hidden = true;
      if (shown === total) {
        var band = bands[0];
        bands.forEach(function (b) { if (right >= b.min) band = b; });
        levelEl.textContent = "Your rough level: " + band.label;
        var box = quiz.querySelector(".level-signup");
        if (box) {
          box.querySelector(".level-field").value = band.code || "";
          box.hidden = false;
        }
        levelEl.hidden = false;
        msg = band.msg;
      }
    }
    result.querySelector(".quiz-result-msg").textContent = msg;
    var missed = items.filter(function (it) { return !it.hidden && it.dataset.done === "wrong"; }).length;
    var retry = result.querySelector("[data-act=missed]");
    retry.hidden = missed === 0;
    retry.textContent = "Practise the " + missed + " I missed";
    result.hidden = false;
  }

  function reset(item) {
    delete item.dataset.done;
    item.classList.remove("is-right", "is-wrong");
    item.querySelector(".q-feedback").hidden = true;
    item.querySelectorAll(".q-opt").forEach(function (b) {
      b.removeAttribute("aria-disabled");
      var tag = b.querySelector(".visually-hidden");
      if (tag) b.removeChild(tag);
      b.classList.remove("chosen", "correct");
      b.removeAttribute("aria-pressed");
    });
    var input = item.querySelector("input");
    if (input) { input.value = ""; input.readOnly = false; }
    var check = item.querySelector(".q-type button");
    if (check) check.removeAttribute("aria-disabled");
  }

  quiz.addEventListener("click", function (e) {
    var opt = e.target.closest(".q-opt");
    if (opt) {
      var item = opt.closest(".q");
      if (item.dataset.done) return;
      var answer = +item.dataset.answer;
      var buttons = item.querySelectorAll(".q-opt");
      buttons.forEach(function (b) { b.setAttribute("aria-disabled", "true"); });
      opt.classList.add("chosen");
      opt.setAttribute("aria-pressed", "true");
      buttons[answer].classList.add("correct");
      show(item, +opt.dataset.i === answer, buttons[answer].textContent);
      var tag = document.createElement("span");
      tag.className = "visually-hidden";
      tag.textContent = " (correct answer)";
      buttons[answer].appendChild(tag);
      return;
    }
    var act = e.target.closest("[data-act]");
    if (!act) return;
    if (act.dataset.act === "again") {
      items.forEach(function (it) { it.hidden = false; reset(it); });
    } else if (act.dataset.act === "missed") {
      items.forEach(function (it) {
        if (it.dataset.done === "wrong") { reset(it); it.hidden = false; }
        else { it.hidden = true; }
      });
    }
    result.hidden = true;
    update();
    var first = items.filter(function (it) { return !it.hidden; })[0];
    live.textContent = "";
    if (first) {
      var still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
      first.tabIndex = -1;
      first.focus({ preventScroll: true });
      first.scrollIntoView({ behavior: still ? "auto" : "smooth", block: "center" });
    }
  });

  quiz.addEventListener("submit", function (e) {
    var form = e.target.closest(".q-type");
    if (!form) return;
    e.preventDefault();
    var item = form.closest(".q");
    if (item.dataset.done) return;
    var input = form.querySelector("input");
    var given = norm(input.value);
    if (!given) { input.focus(); return; }
    var answers = JSON.parse(form.dataset.answers);
    var exact = form.dataset.exact === "1";
    var ok = answers.some(function (a) {
      a = norm(a);
      if (given === a) return true;
      return !exact && a.length >= 6 && distance(given, a) <= 1;
    });
    input.readOnly = true;
    form.querySelector("button").setAttribute("aria-disabled", "true");
    show(item, ok, answers[0]);
  });

  quiz.classList.add("is-ready");
  update();
})();
