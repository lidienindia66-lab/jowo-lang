// Klien Inertia-ala Laras sing prasaja: maca props saka cangkang
// HTML, banjur kunjungan sabanjure njaluk JSON mawa sirah
// X-Laras-Inertia. Aplikasi sungguhan oleh ngganti iki nganggo
// React/Vue/Svelte; kontrak JSON-e {kaca, props, url, versi}.
(function () {
  var app = document.getElementById("laras-app");
  if (!app) return;
  function render(kaca, props) {
    var html = "<p class=\"cathetan-alus\"><a href=\"/dashboard\">Dashboard</a> · <a href=\"/karyawan\">Karyawan</a></p>";
    html += "<h1>" + kaca + "</h1>";
    var dhaptar = props.karyawan_kabeh || [];
    html += "<ul>";
    dhaptar.forEach(function (k) {
      var jeneng = document.createElement("span");
      jeneng.textContent = k.jeneng + " (" + k.email + ")";
      html += "<li>" + jeneng.innerHTML + "</li>";
    });
    html += "</ul>";
    app.innerHTML = html;
  }
  var props = JSON.parse(app.getAttribute("data-props") || "{}");
  render(app.getAttribute("data-kaca"), props);
  window.larasKunjungi = function (url) {
    return fetch(url, {
      headers: {
        "X-Laras-Inertia": "1",
        "X-Laras-Versi": app.getAttribute("data-versi") || "1"
      }
    }).then(function (wangsulan) {
      if (wangsulan.status === 409) {
        window.location = wangsulan.headers.get("X-Laras-Lokasi") || url;
        return null;
      }
      return wangsulan.json();
    }).then(function (data) {
      if (data) render(data.kaca, data.props);
      return data;
    });
  };
})();
