(function () {
  var calcForm = document.getElementById("ielts-calc");
  if (!calcForm) return;
  calcForm.addEventListener("submit", function (e) { e.preventDefault(); });
  var TABLES = {
    listening: [[39, 9], [37, 8.5], [35, 8], [32, 7.5], [30, 7], [26, 6.5], [23, 6], [18, 5.5], [16, 5], [13, 4.5], [10, 4]],
    academic: [[39, 9], [37, 8.5], [35, 8], [33, 7.5], [30, 7], [27, 6.5], [23, 6], [19, 5.5], [15, 5], [13, 4.5], [10, 4]],
    general: [[40, 9], [39, 8.5], [37, 8], [36, 7.5], [34, 7], [32, 6.5], [30, 6], [27, 5.5], [23, 5], [19, 4.5], [15, 4]]
  };
  function band(marks, table) {
    for (var i = 0; i < table.length; i++) { if (marks >= table[i][0]) return table[i][1]; }
    return null;
  }
  function overall(avg) {
    var whole = Math.floor(avg), frac = avg - whole;
    if (frac < 0.25) return whole;
    if (frac < 0.75) return whole + 0.5;
    return whole + 1;
  }
  function fmt(n) { return n % 1 === 0 ? n.toFixed(0) : n.toFixed(1); }
  var form = document.getElementById("ielts-calc");
  ["writing", "speaking"].forEach(function (id) {
    var sel = document.getElementById(id);
    var blank = document.createElement("option");
    blank.value = ""; blank.textContent = "Choose";
    sel.appendChild(blank);
    for (var b = 9; b >= 1; b -= 0.5) {
      var o = document.createElement("option");
      o.value = String(b); o.textContent = fmt(b);
      sel.appendChild(o);
    }
  });
  function update() {
    var test = form.querySelector("input[name=test]:checked").value;
    var l = document.getElementById("listening").value;
    var r = document.getElementById("reading").value;
    var w = document.getElementById("writing").value;
    var s = document.getElementById("speaking").value;
    var out = document.getElementById("calc-result");
    var parts = [];
    var bands = [];
    var low = false;
    if (l !== "") { var lb = band(Math.min(40, Math.max(0, +l)), TABLES.listening); if (lb === null) { low = true; parts.push("Listening below 4"); } else { bands.push(lb); parts.push("Listening " + fmt(lb)); } }
    if (r !== "") { var rb = band(Math.min(40, Math.max(0, +r)), TABLES[test]); if (rb === null) { low = true; parts.push("Reading below 4"); } else { bands.push(rb); parts.push("Reading " + fmt(rb)); } }
    if (w !== "") { bands.push(+w); parts.push("Writing " + fmt(+w)); }
    if (s !== "") { bands.push(+s); parts.push("Speaking " + fmt(+s)); }
    if (!parts.length) { out.innerHTML = "<p>Fill in your four scores to see your overall band.</p>"; return; }
    var html = "<p>" + parts.join(" · ") + "</p>";
    if (bands.length === 4) {
      var avg = (bands[0] + bands[1] + bands[2] + bands[3]) / 4;
      html += '<p class="calc-overall">Overall band: <strong>' + fmt(overall(avg)) + "</strong></p>";
      html += "<p>Average of the four: " + avg.toFixed(3).replace(/0+$/, "").replace(/\.$/, "") + ", rounded with the official rule.</p>";
    } else if (low) {
      html += "<p>This calculator covers bands 4 to 9, so it can't give an overall band for a skill below 4.</p>";
    } else {
      html += "<p>Add all four scores to see your overall band.</p>";
    }
    out.innerHTML = html;
  }
  form.addEventListener("input", update);
  form.addEventListener("change", update);
})();
