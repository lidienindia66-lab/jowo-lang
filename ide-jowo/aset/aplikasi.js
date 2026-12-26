"use strict";
/* Jowo IDE v0.28.0 — tampilan HTML/CSS liwat modul trapan.
   v0.23.0 mode scripting: pewarnaan .cithakan, Jalan situs
   (jowo layani), Bangun/Hansip template (--priksa), cithakan
   situs folder anyar.
   Kabeh logika IDE ana ing Jowo; berkas iki mung tampilan + editor,
   ngomong karo Jowo liwat siji perintah terdaftar "ide":
     await window.jowo.timbali("ide", { aksi: "...", ... })
   Galat saka Jowo nolak Promise nganggo pesen. Tanpa eval, tanpa
   handler inline; kabeh kadadeyan dipasang nganggo addEventListener. */

const $ = (id) => document.getElementById(id);
const turu = (ms) => new Promise((r) => setTimeout(r, ms));

const TEMA_KABEH = ["hitam-perak", "teal-baja", "biru-profesional", "terang-bersih", "gelap"];
const MODE_KABEH = ["otomatis", "raster", "html", "native"];
const TARGET_KABEH = ["linux-aarch64", "linux-x86_64", "windows-x86_64"];
const JENENG_TARGET = {
  "linux-aarch64": "Linux aarch64",
  "linux-x86_64": "Linux x86_64",
  "windows-x86_64": "Windows x86_64",
};
const WATES_WERNA = 120000;      /* aksara; ndhuwur iki pewarnaan dipateni */
const WATES_UNGGAH = 30000;      /* aksara saben potongan unggah */
const WATES_STRUKTUR = 120000;   /* aksara sing dikirim menyang aksi struktur */

const KATA_KUNCI = new Set([
  "nganggo", "fungsi", "iki", "yen", "liyane", "kanggo", "ing",
  "nganti", "nalika", "mbalekake", "bener", "salah", "lan", "utawa",
  "ora", "wangun", "cocogake", "pamilih", "dadi", "watak", "nglakoni",
  "awake", "Awake", "kosong", "jembar", "bebarengan", "ngenteni",
  "njero", "turunan", "jinising", "nyekel", "pindhah", "dinamis",
  "simbol", "variadic", "selawase", "mandheg", "terusake",
  /* 17 kata kontekstual v0.20.0: pewarnaan saja, nama lama di
     posisi lain tetap nama biasa bagi kompiler. */
  "tetep", "publik", "modul", "makro", "bebaya", "njaba",
  "ngasilake", "coba", "gabungan", "paket", "gawan", "ngendi",
  "dhewe", "tandha", "abstrak", "warisan", "aman",
]);
const JINISING = new Set([
  "utuh", "pecahan", "tulisan", "bolean", "dhaptar", "peta",
  "asil", "mbokmenawa", "utuh32", "utuh8", "pecahan32", "penunjuk",
]);

const kahanan = {
  versi: "0.47.0",
  modeAktif: "",
  alasanMode: "",
  tema: "hitam-perak",
  mode: "otomatis",
  target: "linux-x86_64",
  mesin: "linux-x86_64",
  sisih: true,
  panel: true,       /* pilihan panel sing disimpen */
  panelKaton: true,  /* panel sing tenan katon saiki (oleh sauntara) */
  oyod: "",
  proyek: "",
  tab: [],            /* {id, dalan, jeneng, isi, kotor, wiwit, pungkasan, gulirDhuwur, gulirKiwa} */
  tabAktif: null,
  struktur: [],       /* {jeneng, baris} kanggo tab aktif */
  panelTab: "jalan",
  cacahMasalah: 0,
  pirantiMlaku: false,
  aksara: 13.5,
};
let urutanTab = 0;

const editor = $("editor");
const pewarnaIsi = $("pewarna-isi");
const pewarna = $("pewarna");
const nomerBarisIsi = $("nomer-baris-isi");

/* ---------- Jembatan trapan ---------- */
function anaJembatan() {
  return typeof window.jowo !== "undefined" && window.jowo !== null &&
    typeof window.jowo.timbali === "function";
}
async function timbali(aksi, data) {
  if (!anaJembatan()) {
    throw new Error("Jembatan trapan ora kasedhiya: IDE iki kudu dibukak " +
      "saka Jowo (modul trapan), dudu langsung ing browser.");
  }
  const asil = await window.jowo.timbali("ide", Object.assign({ aksi: aksi }, data || {}));
  return asil || {};
}
function pesenGalat(galat) {
  return String((galat && galat.message) || galat || "Galat ora dingerteni.");
}

/* ---------- Dalan berkas ---------- */
function pamisahDalan(dalan) {
  return String(dalan || "").indexOf("\\") >= 0 ? "\\" : "/";
}
function jenengSakaDalan(dalan) {
  const d = String(dalan || "").replace(/[\\/]+$/, "");
  const i = Math.max(d.lastIndexOf("/"), d.lastIndexOf("\\"));
  return i >= 0 ? d.slice(i + 1) : d;
}
function wadhahInduk(dalan) {
  const d = String(dalan || "").replace(/[\\/]+$/, "");
  if (!d) return dalan || "";
  const sep = pamisahDalan(d);
  const i = d.lastIndexOf(sep);
  if (i < 0) return d;
  if (i === 0) return sep;
  return d.slice(0, i);
}
function gabungDalan(dhasar, jeneng) {
  if (!dhasar) return jeneng;
  const sep = pamisahDalan(dhasar);
  return dhasar.endsWith(sep) ? dhasar + jeneng : dhasar + sep + jeneng;
}
function anaPamisah(teks) {
  return teks.indexOf("/") >= 0 || teks.indexOf("\\") >= 0;
}

/* ---------- Panel ngisor ---------- */
function tampilPanel(tab) {
  /* Panel oleh katon sauntara nalika Jalan/masalah, nanging
     pilihan panel sing disimpen ora diowahi lan ora ditulis
     ulang; padha karo native (panel_katon vs panel_pilihan). */
  if (["jalan", "masalah", "hansip"].indexOf(tab) >= 0) kahanan.panelTab = tab;
  if (!kahanan.panelKaton) {
    kahanan.panelKaton = true;
    terapanTampilan();
  }
  gambarTabPanel();
}
function gambarTabPanel() {
  for (const el of document.querySelectorAll(".tab-panel-item")) {
    const aktif = el.dataset.panel === kahanan.panelTab;
    el.classList.toggle("aktif", aktif);
    el.setAttribute("aria-selected", aktif ? "true" : "false");
  }
  for (const jeneng of ["jalan", "masalah", "hansip"]) {
    $("panel-" + jeneng).hidden = jeneng !== kahanan.panelTab;
  }
}
function tambahWeton(teks, idPanel) {
  if (!teks) return;
  const el = $(idPanel || "panel-jalan");
  const cedhakNgisor = el.scrollHeight - el.scrollTop - el.clientHeight < 60;
  /* Tempel node teks (v0.19.1): ora nyalin kabeh panel saben
     delta poll; wates ekor 200.000 aksara. */
  el.append(document.createTextNode(teks));
  const isi = el.textContent;
  if (isi.length > 200000) el.textContent = isi.slice(isi.length - 160000);
  if (cedhakNgisor) el.scrollTop = el.scrollHeight;
}
function cathetJalan(pesen) {
  const el = $("panel-jalan");
  const wiwitan = el.textContent && !el.textContent.endsWith("\n") ? "\n" : "";
  tambahWeton(wiwitan + pesen + "\n");
}
function cathetGalat(pesen) {
  tampilPanel("jalan");
  cathetJalan(pesen);
}
let masalahPungkasan = null;
function anyariMasalah(masalah, cacah) {
  if (typeof masalah === "string" && masalah !== masalahPungkasan) {
    masalahPungkasan = masalah;
    $("panel-masalah").textContent = masalah.trim() ? masalah : "Ora ana masalah.";
  }
  if (typeof cacah === "number" && isFinite(cacah)) {
    kahanan.cacahMasalah = Math.max(0, Math.floor(cacah));
  }
  const lencana = $("lencana-masalah");
  lencana.textContent = String(kahanan.cacahMasalah);
  lencana.hidden = kahanan.cacahMasalah === 0;
  $("status-masalah").textContent = "Masalah " + kahanan.cacahMasalah;
}
function anyariStatusHansip(teks) {
  if (typeof teks !== "string" || !teks.trim()) return;
  const resik = teks.trim();
  const status = /^hansip/i.test(resik) ? resik : "Hansip: " + resik;
  const el = $("status-hansip");
  el.textContent = status;
  el.title = status;
  const bebaya = /bosok|galat|ora aman/i.test(resik) ||
    (/masalah/i.test(resik) && !/ora ana masalah/i.test(resik));
  el.classList.toggle("bebaya", bebaya);
  el.classList.toggle("apik", !bebaya && /aman|resik|ora ana masalah/i.test(resik));
}

/* ---------- Tema, mode, tampilan ---------- */
function gambarPilihanTemaMode() {
  for (const el of document.querySelectorAll(".pilihan-tema")) {
    const aktif = el.dataset.temaPilih === kahanan.tema;
    el.classList.toggle("aktif", aktif);
    el.setAttribute("aria-checked", aktif ? "true" : "false");
    el.querySelector(".centang").textContent = aktif ? "✓" : "";
  }
  for (const el of document.querySelectorAll(".pilihan-mode")) {
    const aktif = el.dataset.modePilih === kahanan.mode;
    el.classList.toggle("aktif", aktif);
    el.setAttribute("aria-checked", aktif ? "true" : "false");
  }
}
function gantiTema(tema, simpen) {
  if (TEMA_KABEH.indexOf(tema) < 0) tema = "hitam-perak";
  kahanan.tema = tema;
  document.documentElement.dataset.tema = tema;
  gambarPilihanTemaMode();
  if (simpen && anaJembatan()) {
    timbali("atur_tema", { tema: tema }).catch((g) => cathetGalat("Tema ora bisa kasimpen: " + pesenGalat(g)));
  }
}
const JENENG_MODE = { otomatis: "Otomatis", raster: "Raster", html: "HTML/CSS", native: "Native" };
function gantiMode(mode, simpen, umumke) {
  if (MODE_KABEH.indexOf(mode) < 0) mode = "otomatis";
  kahanan.mode = mode;
  gambarPilihanTemaMode();
  if (simpen && anaJembatan()) {
    timbali("atur_mode", { mode: mode }).catch((g) => cathetGalat("Mode ora bisa kasimpen: " + pesenGalat(g)));
  }
  if (umumke) {
    tampilPanel("jalan");
    cathetJalan("Mode tampilan diganti dadi " + JENENG_MODE[mode] +
      ". Owah-owahan iki berlaku sesudah IDE dibuka ulang." +
      (mode === "html"
        ? " Catatan: di HP/proot atau RAM kecil HTML/CSS bisa terasa berat; Otomatis akan memilih Native di mesin seperti itu."
        : ""));
  }
}
function gambarPilihanTarget() {
  for (const el of document.querySelectorAll(".pilihan-target")) {
    const aktif = el.dataset.targetPilih === kahanan.target;
    el.classList.toggle("aktif", aktif);
    el.setAttribute("aria-checked", aktif ? "true" : "false");
  }
  $("label-target").textContent = "Target: " + JENENG_TARGET[kahanan.target];
  $("status-target").textContent = "Target: " + JENENG_TARGET[kahanan.target];
  $("btn-target").title = "Target Bangun: " + JENENG_TARGET[kahanan.target] +
    ". Hasil diberi akhiran target; Jalan tetap memakai mesin saat ini (" +
    JENENG_TARGET[kahanan.mesin] + ").";
}
function gantiTarget(target, simpen, umumke) {
  if (TARGET_KABEH.indexOf(target) < 0) target = kahanan.mesin;
  kahanan.target = target;
  gambarPilihanTarget();
  if (simpen && anaJembatan()) {
    timbali("atur_target", { target: target })
      .catch((g) => cathetGalat("Target ora bisa kasimpen: " + pesenGalat(g)));
  }
  if (umumke) {
    cathetJalan("Target Bangun diganti dadi " + JENENG_TARGET[target] +
      " lan disimpen. Jalan tetap memakai mesin saat ini (" +
      JENENG_TARGET[kahanan.mesin] + ").");
  }
}
function terapanTampilan() {
  document.body.classList.toggle("ndhelik-sisih", !kahanan.sisih);
  document.body.classList.toggle("ndhelik-panel", !kahanan.panelKaton);
  $("btn-panel-bukak").hidden = kahanan.panelKaton;
}
function cathetTampilan() {
  if (!anaJembatan()) return;
  timbali("atur_tampilan", { sisih: kahanan.sisih, panel: kahanan.panel })
    .catch(() => { /* tampilan tetep owah sanajan cathetan gagal */ });
}
function gantiSisih() {
  kahanan.sisih = !kahanan.sisih;
  terapanTampilan();
  cathetTampilan();
  if (kahanan.sisih) { isiStrukturPungkasan = null; jadwalStruktur(); muatPohonYenDurung(); }
}
function gantiPanel() {
  /* Toggle eksplisit (Ctrl+J / tombol Panel / tutup panel):
     pilihan lan sing katon diowahi bareng, banjur disimpen. */
  kahanan.panel = !kahanan.panelKaton;
  kahanan.panelKaton = kahanan.panel;
  terapanTampilan();
  cathetTampilan();
}

/* ---------- Tab ---------- */
function tabSakaId(id) {
  return kahanan.tab.find((t) => t.id === id) || null;
}
function tabAktif() {
  return tabSakaId(kahanan.tabAktif);
}
function gaweTab(dalan, jeneng, isi) {
  const tab = {
    id: ++urutanTab,
    dalan: dalan || null,
    jeneng: jeneng || "anyar.jowo",
    isi: isi || "",
    kotor: false,
    wiwit: 0, pungkasan: 0, gulirDhuwur: 0, gulirKiwa: 0,
  };
  kahanan.tab.push(tab);
  return tab;
}
function gambarTab() {
  const wadhah = $("daftar-tab");
  wadhah.textContent = "";
  for (const tab of kahanan.tab) {
    const el = document.createElement("div");
    el.className = "tab-berkas" + (tab.id === kahanan.tabAktif ? " aktif" : "");
    el.setAttribute("role", "tab");
    el.setAttribute("aria-selected", tab.id === kahanan.tabAktif ? "true" : "false");
    el.title = tab.dalan || tab.jeneng + " (durung kasimpen)";
    const jeneng = document.createElement("span");
    jeneng.className = "jeneng-tab";
    jeneng.textContent = tab.jeneng;
    el.append(jeneng);
    if (tab.kotor) {
      const titik = document.createElement("span");
      titik.className = "titik-kotor";
      titik.title = "Durung kasimpen";
      el.append(titik);
    }
    const tutup = document.createElement("button");
    tutup.type = "button";
    tutup.className = "tutup-tab";
    tutup.textContent = "×";
    tutup.title = "Tutup tab";
    tutup.setAttribute("aria-label", "Tutup " + tab.jeneng);
    tutup.addEventListener("click", (e) => {
      e.stopPropagation();
      tutupTab(tab);
    });
    el.append(tutup);
    el.addEventListener("click", () => aktifakeTab(tab.id, true));
    el.addEventListener("auxclick", (e) => {
      if (e.button === 1) tutupTab(tab);
    });
    wadhah.append(el);
    if (tab.id === kahanan.tabAktif) {
      el.scrollIntoView({ block: "nearest", inline: "nearest" });
    }
  }
  const ana = !!tabAktif();
  $("btn-simpen").disabled = !ana;
  $("btn-jalan").disabled = !ana;
  $("btn-bangun").disabled = !ana;
  $("kahanan-kosong").hidden = ana;
  $("wadhah-editor").classList.toggle("kosong", !ana);
}
function simpenKahananEditor(tab) {
  if (!tab) return;
  tab.wiwit = editor.selectionStart;
  tab.pungkasan = editor.selectionEnd;
  tab.gulirDhuwur = editor.scrollTop;
  tab.gulirKiwa = editor.scrollLeft;
}
function aktifakeTab(id, fokus) {
  const sadurunge = tabAktif();
  if (sadurunge && sadurunge.id !== id) simpenKahananEditor(sadurunge);
  kahanan.tabAktif = id;
  const tab = tabAktif();
  gambarTab();
  if (!tab) {
    editor.value = "";
    kahanan.struktur = [];
    gambarStruktur();
    anyariWerna();
    anyariNomerBaris(true);
    anyariBreadcrumb();
    anyariKursor();
    tandhaniPohonAktif();
    return;
  }
  editor.value = tab.isi;
  const wiwit = Math.min(tab.wiwit || 0, tab.isi.length);
  const pungkasan = Math.min(tab.pungkasan || 0, tab.isi.length);
  try { editor.setSelectionRange(wiwit, pungkasan); } catch (g) { /* ora masalah */ }
  editor.scrollTop = tab.gulirDhuwur || 0;
  editor.scrollLeft = tab.gulirKiwa || 0;
  /* Anti-beku (v0.19.1): pewarnaan berkas gedhe di-debounce
     jadwalWerna, ora sinkron nalika tab dibukak, supaya editor
     langsung bisa diketik/digulir. */
  jadwalWerna();
  anyariNomerBaris(true);
  sinkronGulir();
  anyariBreadcrumb();
  anyariKursor();
  tandhaniPohonAktif();
  jadwalStruktur();
  cathetBerkas(tab);
  if (fokus) editor.focus();
}
async function tutupTab(tab) {
  if (!tab) return;
  if (tab.kotor) {
    const yakin = await takonKonfirmasi(
      "Berkas " + tab.jeneng + " durung kasimpen. Tutup tab tanpa nyimpen owah-owahan?",
      "Tutup tanpa simpan");
    if (!yakin) return;
  }
  const indeks = kahanan.tab.indexOf(tab);
  if (indeks < 0) return;
  const wasAktif = tab.id === kahanan.tabAktif;
  kahanan.tab.splice(indeks, 1);
  if (wasAktif) {
    const sabanjure = kahanan.tab[Math.min(indeks, kahanan.tab.length - 1)];
    aktifakeTab(sabanjure ? sabanjure.id : null, true);
  } else {
    gambarTab();
  }
}
function cathetBerkas(tab) {
  if (!anaJembatan() || !tab || !tab.dalan) return;
  timbali("cathet_berkas", { dalan: tab.dalan, oyod: kahanan.oyod || "" })
    .catch(() => { /* cathetan berkas pungkasan ora kritis */ });
}

/* ---------- Editor: pewarna, nomer baris, kursor ---------- */
function uwalHtml(teks) {
  return teks.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}
function wernaSintaks(isi) {
  const pola = /#[^\n]*|"(?:\\.|[^"\\\n])*"?|\b\d+(?:\.\d+)?\b|[A-Za-z_][A-Za-z0-9_]*/g;
  return isi.replace(pola, (cocok) => {
    const aksaraWiwitan = cocok.charAt(0);
    if (aksaraWiwitan === "#") return '<span class="sin-komentar">' + uwalHtml(cocok) + "</span>";
    if (aksaraWiwitan === '"') return '<span class="sin-tulisan">' + uwalHtml(cocok) + "</span>";
    if (aksaraWiwitan >= "0" && aksaraWiwitan <= "9") {
      return '<span class="sin-angka">' + cocok + "</span>";
    }
    if (KATA_KUNCI.has(cocok)) return '<span class="sin-kunci">' + cocok + "</span>";
    if (JINISING.has(cocok)) return '<span class="sin-jinis">' + cocok + "</span>";
    return cocok;
  });
}
/* Pewarnaan mode scripting v0.23.0. Kabeh bagean diuwalake
   HTML dhisik (template ngemot tag tenan), banjur token
   diwenehi kelas. Wates ukuran/debounce padha werna Jowo:
   WATES_WERNA lan jadwalWerna. */
const DIREKTIF_CITHAKAN = new Set([
  "yen", "liyane", "rampung", "kanggo", "ing", "kalebu",
  "komponen", "rangka", "bageyan", "panggon", "csrf",
  "ora", "lan", "utawa", "bener", "salah",
]);
function wernaIsiCithakan(teks) {
  const pola = /"(?:\\.|[^"\\\n])*"?|\b\d+(?:\.\d+)?\b|[A-Za-z_][A-Za-z0-9_]*/g;
  let asil = "";
  let pungkasan = 0;
  let cocok;
  while ((cocok = pola.exec(teks)) !== null) {
    asil += uwalHtml(teks.slice(pungkasan, cocok.index));
    const token = cocok[0];
    if (token.charAt(0) === '"') {
      asil += '<span class="sin-tulisan">' + uwalHtml(token) + "</span>";
    } else if (token.charAt(0) >= "0" && token.charAt(0) <= "9") {
      asil += '<span class="sin-angka">' + token + "</span>";
    } else if (DIREKTIF_CITHAKAN.has(token)) {
      asil += '<span class="sin-direktif">' + token + "</span>";
    } else {
      asil += uwalHtml(token);
    }
    pungkasan = cocok.index + token.length;
  }
  return asil + uwalHtml(teks.slice(pungkasan));
}
function wernaCithakan(isi) {
  const pola = /\{#[\s\S]*?#\}|\{\{\{[\s\S]*?\}\}\}|\{\{[\s\S]*?\}\}|\{%[\s\S]*?%\}|<!--[\s\S]*?-->|<\/?[A-Za-z][^>]*>/g;
  let asil = "";
  let pungkasan = 0;
  let cocok;
  while ((cocok = pola.exec(isi)) !== null) {
    asil += uwalHtml(isi.slice(pungkasan, cocok.index));
    const token = cocok[0];
    if (token.startsWith("{#") || token.startsWith("<!--")) {
      asil += '<span class="sin-komentar">' + uwalHtml(token) + "</span>";
    } else if (token.startsWith("{{") || token.startsWith("{%")) {
      const dawaPambuka = token.startsWith("{{{") ? 3 : 2;
      const pambuka = token.slice(0, dawaPambuka);
      const panutup = token.slice(token.length - dawaPambuka);
      const tengah = token.slice(dawaPambuka, token.length - dawaPambuka);
      asil += '<span class="sin-cithakan">' + uwalHtml(pambuka) + "</span>" +
        wernaIsiCithakan(tengah) +
        '<span class="sin-cithakan">' + uwalHtml(panutup) + "</span>";
    } else {
      asil += '<span class="sin-tag">' + uwalHtml(token) + "</span>";
    }
    pungkasan = cocok.index + token.length;
  }
  return asil + uwalHtml(isi.slice(pungkasan));
}
function wernaHtml(isi) {
  const pola = /<!--[\s\S]*?-->|<\/?[A-Za-z][^>]*>/g;
  let asil = "";
  let pungkasan = 0;
  let cocok;
  while ((cocok = pola.exec(isi)) !== null) {
    asil += uwalHtml(isi.slice(pungkasan, cocok.index));
    const kelas = cocok[0].startsWith("<!--") ? "sin-komentar" : "sin-tag";
    asil += '<span class="' + kelas + '">' + uwalHtml(cocok[0]) + "</span>";
    pungkasan = cocok.index + cocok[0].length;
  }
  return asil + uwalHtml(isi.slice(pungkasan));
}
function wernaCss(isi) {
  const pola = /\/\*[\s\S]*?\*\/|"(?:\\.|[^"\\\n])*"?|#[0-9A-Fa-f]{3,8}\b|\b\d+(?:\.\d+)?(?:px|rem|em|%|vh|vw|s|ms)?\b|[A-Za-z-]+(?=\s*:)/g;
  let asil = "";
  let pungkasan = 0;
  let cocok;
  while ((cocok = pola.exec(isi)) !== null) {
    asil += uwalHtml(isi.slice(pungkasan, cocok.index));
    const token = cocok[0];
    let kelas = "sin-jinis";
    if (token.startsWith("/*")) kelas = "sin-komentar";
    else if (token.charAt(0) === '"') kelas = "sin-tulisan";
    else if (token.charAt(0) === "#" || (token.charAt(0) >= "0" && token.charAt(0) <= "9")) kelas = "sin-angka";
    asil += '<span class="' + kelas + '">' + uwalHtml(token) + "</span>";
    pungkasan = cocok.index + token.length;
  }
  return asil + uwalHtml(isi.slice(pungkasan));
}
function wernaKonfig(isi) {
  return isi.split("\n").map((baris) => {
    const resik = baris.trimStart();
    if (resik.startsWith("#")) {
      return '<span class="sin-komentar">' + uwalHtml(baris) + "</span>";
    }
    const cocok = baris.match(/^(\s*)([A-Za-z_][A-Za-z0-9_]*)(\s*=)(.*)$/);
    if (!cocok) return uwalHtml(baris);
    return uwalHtml(cocok[1]) + '<span class="sin-kunci">' + cocok[2] + "</span>" +
      uwalHtml(cocok[3]) + '<span class="sin-tulisan">' + uwalHtml(cocok[4]) + "</span>";
  }).join("\n");
}
function ekstensiTab(tab) {
  const jeneng = String((tab && (tab.dalan || tab.jeneng)) || "").toLowerCase();
  const panggon = jeneng.lastIndexOf(".");
  return panggon > 0 ? jeneng.slice(panggon) : "";
}
function anyariWerna() {
  const tab = tabAktif();
  const isi = tab ? editor.value : "";
  const gedhe = isi.length > WATES_WERNA;
  $("cathetan-gedhe").hidden = !gedhe;
  if (gedhe) {
    pewarnaIsi.textContent = isi + "\n";
  } else {
    const ekstensi = ekstensiTab(tab);
    if (ekstensi === ".cithakan") pewarnaIsi.innerHTML = wernaCithakan(isi) + "\n";
    else if (ekstensi === ".html") pewarnaIsi.innerHTML = wernaHtml(isi) + "\n";
    else if (ekstensi === ".css") pewarnaIsi.innerHTML = wernaCss(isi) + "\n";
    else if (ekstensi === ".konfig") pewarnaIsi.innerHTML = wernaKonfig(isi) + "\n";
    else if (ekstensi === ".txt") pewarnaIsi.textContent = isi + "\n";
    else pewarnaIsi.innerHTML = wernaSintaks(isi) + "\n";
  }
  sinkronGulir();
}
let wektuWerna = null;
function jadwalWerna() {
  /* Debounce 400 ms kanggo berkas >20.000 aksara (v0.19.1):
     pewarnaan wutuh ora mlaku saben ketikan ing HP. */
  if (editor.value.length <= 20000) {
    anyariWerna();
    return;
  }
  if (wektuWerna) clearTimeout(wektuWerna);
  wektuWerna = setTimeout(anyariWerna, 400);
}
let cacahBarisPungkasan = 0;
function anyariNomerBaris(peksa) {
  const isi = editor.value;
  let cacah = 1;
  let panggon = isi.indexOf("\n");
  while (panggon >= 0) { cacah++; panggon = isi.indexOf("\n", panggon + 1); }
  if (!peksa && cacah === cacahBarisPungkasan) return;
  cacahBarisPungkasan = cacah;
  let teks = "1";
  for (let i = 2; i <= cacah; i++) teks += "\n" + i;
  nomerBarisIsi.textContent = teks;
}
function sinkronGulir() {
  pewarna.style.transform =
    "translate(" + (-editor.scrollLeft) + "px," + (-editor.scrollTop) + "px)";
  nomerBarisIsi.style.transform = "translateY(" + (-editor.scrollTop) + "px)";
}
function barisKolomSakaPosisi(posisi) {
  /* Tanpa slice/split alokasi gedhe (v0.19.1). */
  const isi = editor.value;
  let baris = 1;
  let wiwitanBaris = 0;
  let panggon = isi.indexOf("\n");
  while (panggon >= 0 && panggon < posisi) {
    baris++;
    wiwitanBaris = panggon + 1;
    panggon = isi.indexOf("\n", panggon + 1);
  }
  return { baris: baris, kolom: posisi - wiwitanBaris + 1 };
}
function anyariKursor() {
  const posisi = barisKolomSakaPosisi(editor.selectionStart || 0);
  $("status-kursor").textContent = "Baris " + posisi.baris + ", Kolom " + posisi.kolom;
  anyariBreadcrumb(posisi.baris);
}
function anyariBreadcrumb(barisKursor) {
  const tab = tabAktif();
  if (!tab) {
    $("breadcrumb-teks").textContent = "Ora ana berkas kabukak";
    return;
  }
  let teks = tab.jeneng;
  if (typeof barisKursor !== "number") {
    barisKursor = barisKolomSakaPosisi(editor.selectionStart || 0).baris;
  }
  let cedhak = null;
  for (const item of kahanan.struktur) {
    if (item.baris <= barisKursor) cedhak = item;
    else break;
  }
  if (cedhak) teks += "  ›  " + cedhak.jeneng;
  $("breadcrumb-teks").textContent = teks;
}
function dhuwurBaris() {
  return kahanan.aksara * 1.55;
}
function menyangBaris(baris, kolom) {
  const tab = tabAktif();
  if (!tab) return;
  const isi = editor.value;
  let posisi = 0;
  let saiki = 1;
  while (saiki < baris) {
    const sabanjure = isi.indexOf("\n", posisi);
    if (sabanjure < 0) { posisi = isi.length; break; }
    posisi = sabanjure + 1;
    saiki++;
  }
  posisi = Math.min(posisi + Math.max(0, (kolom || 1) - 1), isi.length);
  editor.focus();
  try { editor.setSelectionRange(posisi, posisi); } catch (g) { /* ora masalah */ }
  editor.scrollTop = Math.max(0, (baris - 4) * dhuwurBaris());
  sinkronGulir();
  anyariKursor();
}
function sawiseEditorOwah() {
  const tab = tabAktif();
  if (!tab) return;
  tab.isi = editor.value;
  if (!tab.kotor) {
    tab.kotor = true;
    gambarTab();
  }
  jadwalWerna();
  anyariNomerBaris(false);
  anyariKursor();
  jadwalStruktur();
}
function sisipTeks(teks) {
  const tab = tabAktif();
  if (!tab) return;
  editor.focus();
  const sadurunge = editor.value;
  let kasil = false;
  try { kasil = document.execCommand("insertText", false, teks); } catch (g) { kasil = false; }
  if (!kasil) {
    editor.setRangeText(teks, editor.selectionStart, editor.selectionEnd, "end");
  }
  if (editor.value !== sadurunge && tab.isi !== editor.value) sawiseEditorOwah();
}

/* ---------- Struktur fungsi / wangun ---------- */
let wektuStruktur = null;
let tandhaStruktur = 0;
function jadwalStruktur() {
  if (wektuStruktur) clearTimeout(wektuStruktur);
  /* Anti-beku: struktur bertahap — berkas gedhe ngenteni luwih
     suwe, editor/ketikan dhisik sing dilayani. */
  const tab = tabAktif();
  const jeda = tab && tab.isi.length > 60000 ? 1500 : 600;
  wektuStruktur = setTimeout(anyariStruktur, jeda);
}
let isiStrukturPungkasan = null;
async function anyariStruktur() {
  const tab = tabAktif();
  /* Sidebar didhelikake: ora usah ngirim isi menyang Jowo;
     struktur dianyari nalika sidebar dibukak maneh. */
  if (!kahanan.sisih) return;
  if (tab && tab.isi === isiStrukturPungkasan) return;
  const tandha = ++tandhaStruktur;
  if (tab && tab.dalan && ekstensiTab(tab) !== ".jowo") {
    /* .cithakan/.css/.html/.txt/.konfig: ora ana struktur
       fungsi, ora dikirim menyang Jowo. */
    kahanan.struktur = [];
    gambarStruktur();
    anyariBreadcrumb();
    return;
  }
  if (!tab || !anaJembatan() || !tab.isi.trim()) {
    kahanan.struktur = [];
    gambarStruktur();
    anyariBreadcrumb();
    return;
  }
  try {
    isiStrukturPungkasan = tab.isi;
    const asil = await timbali("struktur", { isi: tab.isi.slice(0, WATES_STRUKTUR) });
    if (tandha !== tandhaStruktur || tabAktif() !== tab) return;
    kahanan.struktur = (Array.isArray(asil.struktur) ? asil.struktur : [])
      .slice()
      .sort((a, b) => (a.baris || 0) - (b.baris || 0));
  } catch (g) {
    if (tandha !== tandhaStruktur) return;
    kahanan.struktur = [];
  }
  gambarStruktur();
  anyariBreadcrumb();
}
function gambarStruktur() {
  const wadhah = $("daftar-struktur");
  wadhah.textContent = "";
  if (!kahanan.struktur.length) {
    const cathetan = document.createElement("div");
    cathetan.className = "cathetan-sisih";
    const tabSaiki = tabAktif();
    cathetan.textContent = !tabSaiki
      ? "Bukak berkas kanggo ndeleng struktur."
      : (tabSaiki.dalan && ekstensiTab(tabSaiki) === ".cithakan"
        ? "Template .cithakan: ora ana struktur fungsi."
        : "Ora ana fungsi utawa wangun.");
    wadhah.append(cathetan);
    return;
  }
  const fragmen = document.createDocumentFragment();
  /* Render struktur diwatesi 300 entri (v0.19.1); breadcrumb
     tetep nganggo dhaptar wutuh. */
  for (const item of kahanan.struktur.slice(0, 300)) {
    const el = document.createElement("div");
    el.className = "entri-struktur";
    el.setAttribute("role", "button");
    el.setAttribute("tabindex", "0");
    el.title = item.jeneng + " — baris " + item.baris;
    const tandha = document.createElement("span");
    tandha.className = "tandha-struktur";
    tandha.textContent = "{ }";
    const jeneng = document.createElement("span");
    jeneng.className = "jeneng-struktur";
    jeneng.textContent = item.jeneng;
    const baris = document.createElement("span");
    baris.className = "baris-struktur";
    baris.textContent = String(item.baris);
    el.append(tandha, jeneng, baris);
    const menyang = () => menyangBaris(item.baris, 1);
    el.addEventListener("click", menyang);
    el.addEventListener("keydown", (e) => {
      if (e.key === "Enter" || e.key === " ") { e.preventDefault(); menyang(); }
    });
    fragmen.append(el);
  }
  if (kahanan.struktur.length > 300) {
    fragmen.append(cathetanSisih("… " + (kahanan.struktur.length - 300) +
      " entri struktur liyane ora ditampilake supaya entheng."));
  }
  wadhah.append(fragmen);
}

/* ---------- Pohon proyek ---------- */
const IKON_WADHAH = '<svg class="ikon" viewBox="0 0 24 24" aria-hidden="true">' +
  '<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"></path></svg>';
const IKON_BERKAS = '<svg class="ikon" viewBox="0 0 24 24" aria-hidden="true">' +
  '<path d="M6 2h8l5 5v13a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2z"></path>' +
  '<path d="M14 2v5h5"></path></svg>';

function cathetanSisih(teks) {
  const el = document.createElement("div");
  el.className = "cathetan-sisih";
  el.textContent = teks;
  return el;
}
function gaweEntriPohon(entri) {
  const bungkus = document.createElement("div");
  const larik = document.createElement("div");
  larik.className = "entri";
  larik.setAttribute("role", "treeitem");
  larik.title = entri.dalan || entri.jeneng;
  const panah = document.createElement("span");
  panah.className = "panah";
  panah.textContent = entri.jinising === "wadhah" ? "▶" : "";
  const ikon = document.createElement("span");
  ikon.innerHTML = entri.jinising === "wadhah" ? IKON_WADHAH : IKON_BERKAS;
  const jeneng = document.createElement("span");
  jeneng.className = "jeneng-entri";
  jeneng.textContent = entri.jeneng;
  larik.append(panah, ikon, jeneng);
  if (entri.dalan) larik.dataset.dalan = entri.dalan;
  larik.dataset.jinising = entri.jinising || "";
  bungkus.append(larik);

  if (entri.jinising === "wadhah") {
    const anak = document.createElement("div");
    anak.className = "anak-entri";
    anak.hidden = true;
    bungkus.append(anak);
    let wisDimuat = false;
    let lagiMuat = false;
    larik.addEventListener("click", async () => {
      if (lagiMuat) return;
      const mbukak = anak.hidden;
      anak.hidden = !mbukak;
      larik.classList.toggle("mbukak", mbukak);
      if (!mbukak || wisDimuat) return;
      lagiMuat = true;
      anak.append(cathetanSisih("Muat…"));
      try {
        const asil = await timbali("daftar_wadhah", { dalan: entri.dalan });
        anak.textContent = "";
        gambarEntriPohon(anak, asil);
        wisDimuat = true;
        tandhaniPohonAktif();
      } catch (g) {
        anak.textContent = "";
        anak.append(cathetanSisih("Ora bisa maca wadhah: " + pesenGalat(g)));
      } finally {
        lagiMuat = false;
      }
    });
  } else {
    larik.addEventListener("click", () => bukakBerkas(entri.dalan));
  }
  return bungkus;
}
function gambarEntriPohon(wadhah, asil) {
  const entri = Array.isArray(asil.entri) ? asil.entri : [];
  if (!entri.length) wadhah.append(cathetanSisih("Wadhah kosong."));
  const fragmen = document.createDocumentFragment();
  for (const siji of entri) fragmen.append(gaweEntriPohon(siji));
  wadhah.append(fragmen);
  if (asil.kapotong) {
    wadhah.append(cathetanSisih("… daftar kapotong, isih ana entri liyane."));
  }
}
let pohonWisDimuat = false;
async function muatPohonYenDurung() {
  if (!pohonWisDimuat) await muatPohon();
}
async function muatPohon() {
  if (!kahanan.sisih) return;
  pohonWisDimuat = true;
  const wadhah = $("pohon-proyek");
  $("jeneng-oyod").textContent = jenengSakaDalan(kahanan.oyod) || kahanan.oyod || "";
  $("jeneng-oyod").title = kahanan.oyod || "";
  wadhah.textContent = "";
  if (!anaJembatan()) {
    wadhah.append(cathetanSisih("Jembatan trapan ora kasedhiya."));
    return;
  }
  wadhah.append(cathetanSisih("Muat proyek…"));
  try {
    const asil = await timbali("daftar_wadhah", { dalan: kahanan.oyod || "" });
    if (asil.dalan) {
      kahanan.oyod = asil.dalan;
      kahanan.situs = !!asil.situs;
      /* Label oyod cukup jeneng wadhah-e (kaya native); dalan
         wutuh tetep ana ing tooltip, ora kapotong ing sidebar. */
      $("jeneng-oyod").textContent = (jenengSakaDalan(asil.dalan) || asil.dalan) +
        (asil.laras ? " (Laras)" : (asil.situs ? " (situs skrip)" : ""));
      $("jeneng-oyod").title = asil.dalan;
    }
    wadhah.textContent = "";
    gambarEntriPohon(wadhah, asil);
    tandhaniPohonAktif();
  } catch (g) {
    wadhah.textContent = "";
    wadhah.append(cathetanSisih("Ora bisa maca proyek: " + pesenGalat(g)));
  }
}
function tandhaniPohonAktif() {
  const tab = tabAktif();
  for (const el of document.querySelectorAll("#pohon-proyek .entri[data-dalan]")) {
    el.classList.toggle("aktif", !!tab && el.dataset.dalan === tab.dalan);
  }
}


function normalDalan(dalan) {
  return String(dalan || "").replace(/\\/g, "/").replace(/\/+$/, "");
}
function dalanIngNgisor(dalan, oyod) {
  let d = normalDalan(dalan);
  let o = normalDalan(oyod);
  if (/^[A-Za-z]:/.test(d) || /^[A-Za-z]:/.test(o)) {
    d = d.toLowerCase(); o = o.toLowerCase();
  }
  return !!o && (d === o || d.startsWith(o + "/"));
}
function dalanPadha(a, b) {
  let x = normalDalan(a), y = normalDalan(b);
  if (/^[A-Za-z]:/.test(x) || /^[A-Za-z]:/.test(y)) {
    x = x.toLowerCase(); y = y.toLowerCase();
  }
  return x === y;
}
async function bukakFolderPohon(dalan) {
  for (const el of document.querySelectorAll("#pohon-proyek .entri[data-dalan]")) {
    if (dalanPadha(el.dataset.dalan, dalan) && el.dataset.jinising === "wadhah") {
      const anak = el.parentElement && el.parentElement.querySelector(":scope > .anak-entri");
      if (anak && anak.hidden) {
        el.click();
        await turu(60);
      }
      el.scrollIntoView({ block: "nearest" });
      return true;
    }
  }
  return false;
}
async function anyarakePohonAsil(oyod) {
  if (!oyod) return;
  if (!dalanIngNgisor(oyod, kahanan.oyod)) {
    /* Oyod hasil di luar pohon aktif: pindahkan pohon ke
       proyek Laras dan catat, jangan menyerah diam-diam. */
    kahanan.oyod = oyod;
    try { await timbali("cathet_berkas", { dalan: (tabAktif() || {}).dalan || "", oyod: oyod }); } catch (g) {}
  }
  if (!kahanan.sisih) return;
  pohonWisDimuat = false;
  await muatPohon();
  if (!dalanIngNgisor(oyod, kahanan.oyod)) return;
  const oyodN = normalDalan(oyod);
  const witN = normalDalan(kahanan.oyod);
  const relatif = oyodN === witN ? "" : oyodN.slice(witN.length + 1);
  let saiki = kahanan.oyod;
  if (relatif) {
    for (const bageyan of relatif.split("/")) {
      if (!bageyan) continue;
      saiki = gabungDalan(saiki, bageyan);
      await bukakFolderPohon(saiki);
    }
  }
  await bukakFolderPohon(gabungDalan(oyod, "asil"));
  tandhaniPohonAktif();
}
async function segarkanTabCithakan(oyod) {
  if (!oyod) return;
  const dalan = gabungDalan(oyod, "cithakan_kompile.jowo");
  const tab = kahanan.tab.find((t) => t.dalan && dalanPadha(t.dalan, dalan));
  if (!tab) return;
  if (tab.kotor) {
    cathetJalan("Cathetan: tab cithakan_kompile.jowo isih kotor lan ora dianyari saka cakram; nyimpen tab iku bakal nimpa asil generate.");
    return;
  }
  try {
    await timbali("waca_berkas", { dalan: dalan });
    const isi = await tarikIsi();
    if (isi === tab.isi) return;
    const aktif = tabAktif() === tab;
    const wiwit = aktif ? editor.selectionStart : 0;
    const pungkasan = aktif ? editor.selectionEnd : 0;
    const gulir = aktif ? editor.scrollTop : 0;
    tab.isi = isi;
    tab.kotor = false;
    if (aktif) {
      editor.value = isi;
      try { editor.setSelectionRange(Math.min(wiwit, isi.length), Math.min(pungkasan, isi.length)); } catch (g) {}
      editor.scrollTop = gulir;
      anyariWerna(); anyariNomerBaris(true); sinkronGulir(); anyariKursor();
    }
    gambarTab(); jadwalStruktur();
    cathetJalan("Tab cithakan_kompile.jowo wis dianyari saka asil generate paling anyar.");
  } catch (g) {
    cathetJalan("Tab cithakan_kompile.jowo ora bisa dianyari: " + pesenGalat(g));
  }
}
async function simpenKabehLaras(oyod) {
  const kasimpen = [];
  let cathetan = "";
  const generate = gabungDalan(oyod, "cithakan_kompile.jowo");
  const katon = new Set();
  for (const tab of kahanan.tab.slice()) {
    if (!tab.dalan || !tab.kotor || !dalanIngNgisor(tab.dalan, oyod)) continue;
    if (dalanPadha(tab.dalan, generate)) {
      cathetan += "Tab cithakan_kompile.jowo ana owahan durung kasimpen; berkas iku asil generate lan bakal ditulis ulang, mula owahan tab ora disimpen.\n";
      continue;
    }
    const kunci = normalDalan(tab.dalan).toLowerCase();
    if (katon.has(kunci)) {
      return { ok: false, cathetan: cathetan + "Piranti dibatalake: ana tab dobel kotor kanggo " + tab.dalan + "; tutup utawa simpen siji dhisik.\n" };
    }
    katon.add(kunci);
    const dalan = tab.dalan;
    if (!(await simpenTab(tab, false))) {
      return { ok: false, cathetan: cathetan + "Piranti dibatalake: ora bisa nyimpen " + dalan + ".\n" };
    }
    kasimpen.push(dalan);
  }
  if (kasimpen.length) {
    cathetan += "Tab kotor sing kasimpen dhisik (" + kasimpen.length + "):\n" +
      kasimpen.map((d) => "- " + d).join("\n") + "\n";
  }
  return { ok: true, cathetan: cathetan };
}

/* ---------- Unggah / narik isi berkas gedhe ---------- */
async function unggah(jinising, isi, dalan) {
  await timbali("unggah_miwiti", { jinising: jinising });
  if (isi.length === 0) {
    await timbali("unggah_potongan", { isi: "" });
  } else {
    for (let i = 0; i < isi.length; i += WATES_UNGGAH) {
      await timbali("unggah_potongan", { isi: isi.slice(i, i + WATES_UNGGAH) });
    }
  }
  return timbali("unggah_rampung", { dalan: dalan || "" });
}
async function tarikIsi() {
  const potongan = [];
  for (let urut = 0; urut < 20000; urut++) {
    const asil = await timbali("potongan_isi", { urut: urut });
    potongan.push(typeof asil.isi === "string" ? asil.isi : "");
    if (asil.rampung) break;
  }
  return potongan.join("");
}

/* ---------- Bukak, simpen, anyar ---------- */
async function bukakBerkas(dalan) {
  if (!dalan) return false;
  const wisAna = kahanan.tab.find((t) => t.dalan === dalan);
  if (wisAna) {
    aktifakeTab(wisAna.id, true);
    return true;
  }
  try {
    const asil = await timbali("bukak", { dalan: dalan });
    const isi = await tarikIsi();
    const tab = gaweTab(asil.dalan || dalan, asil.jeneng || jenengSakaDalan(dalan), isi);
    aktifakeTab(tab.id, true);
    return true;
  } catch (g) {
    cathetGalat("Ora bisa mbukak " + dalan + ": " + pesenGalat(g));
    return false;
  }
}
async function simpenTab(tab, minangka) {
  if (!tab) {
    cathetGalat("Ora ana berkas sing bisa kasimpen.");
    return false;
  }
  if (!tab.kotor && tab.dalan && !minangka) return true;
  let dalan = tab.dalan;
  if (!dalan || minangka) {
    const wiwitan = dalan ? wadhahInduk(dalan) : (kahanan.oyod || "");
    const pilihan = await bukakModalBerkas("simpen", wiwitan, tab.jeneng);
    if (!pilihan) return false;
    dalan = pilihan;
  }
  const potret = tab.isi;
  try {
    const asil = await unggah("simpen", potret, dalan);
    tab.dalan = asil.dalan || dalan;
    tab.jeneng = asil.jeneng || jenengSakaDalan(tab.dalan);
    tab.kotor = tab.isi !== potret;
    gambarTab();
    anyariBreadcrumb();
    tandhaniPohonAktif();
    cathetBerkas(tab);
    cathetJalan("Kasimpen: " + tab.dalan);
    $("status-siap").textContent = "Jowo siap";
    return true;
  } catch (g) {
    cathetGalat("Ora bisa nyimpen " + dalan + ": " + pesenGalat(g));
    return false;
  }
}
function jenengTabAnyar(cithakan) {
  const dhasar = cithakan === "anyar" ? "anyar" : "cithakan-" + cithakan;
  let jeneng = dhasar + ".jowo";
  let nomer = 2;
  while (kahanan.tab.some((t) => !t.dalan && t.jeneng === jeneng)) {
    jeneng = dhasar + "-" + nomer + ".jowo";
    nomer++;
  }
  return jeneng;
}
async function tabAnyar(cithakan) {
  let isi = "";
  if (anaJembatan()) {
    try {
      const asil = await timbali("anyar", { cithakan: cithakan });
      isi = typeof asil.isi === "string" ? asil.isi : "";
    } catch (g) {
      cathetGalat("Cithakan ora bisa dimuat: " + pesenGalat(g));
    }
  }
  const tab = gaweTab(null, jenengTabAnyar(cithakan), isi);
  aktifakeTab(tab.id, true);
  return tab;
}

/* ---------- Modal penjelajah berkas ---------- */
const modalBerkas = {
  jinising: "buka",
  dalanSaiki: "",
  kapilih: null,
  rampung: null,
};
function bukakModalBerkas(jinising, wiwitanDalan, jenengWiwitan) {
  return new Promise((rampung) => {
    modalBerkas.jinising = jinising;
    modalBerkas.kapilih = null;
    modalBerkas.rampung = rampung;
    $("modal-berkas-judhul").textContent =
      jinising === "simpen" ? "Simpan sebagai" : "Buka berkas";
    $("modal-berkas-ok").textContent = jinising === "simpen" ? "Simpan" : "Buka";
    $("modal-isian-label").textContent = (jinising === "simpen"
      ? "Jeneng utawa dalan tujuan"
      : "Dalan berkas langsung") +
      " (.jowo, .cithakan, .konfig, .css, .html, .txt)";
    $("modal-isian-dalan").value = jinising === "simpen" ? (jenengWiwitan || "") : "";
    $("modal-galat").hidden = true;
    $("modal-berkas").hidden = false;
    muatModalDaftar(wiwitanDalan || kahanan.oyod || "");
    $("modal-isian-dalan").focus();
    $("modal-isian-dalan").select();
  });
}
function tutupModalBerkas(asil) {
  $("modal-berkas").hidden = true;
  const rampung = modalBerkas.rampung;
  modalBerkas.rampung = null;
  if (rampung) rampung(asil);
  const tab = tabAktif();
  if (tab) editor.focus();
}
async function muatModalDaftar(dalan) {
  const wadhah = $("modal-daftar");
  wadhah.textContent = "";
  wadhah.append(cathetanSisih("Muat…"));
  modalBerkas.kapilih = null;
  try {
    const asil = await timbali("daftar_wadhah", { dalan: dalan || "" });
    modalBerkas.dalanSaiki = asil.dalan || dalan || "";
    $("modal-dalan-saiki").textContent = modalBerkas.dalanSaiki;
    $("modal-dalan-saiki").title = modalBerkas.dalanSaiki;
    wadhah.textContent = "";
    const entri = Array.isArray(asil.entri) ? asil.entri : [];
    if (!entri.length) wadhah.append(cathetanSisih("Wadhah kosong."));
    for (const siji of entri) {
      const larik = document.createElement("div");
      larik.className = "modal-entri";
      larik.setAttribute("role", "option");
      larik.title = siji.dalan || siji.jeneng;
      const ikon = document.createElement("span");
      ikon.innerHTML = siji.jinising === "wadhah" ? IKON_WADHAH : IKON_BERKAS;
      const jeneng = document.createElement("span");
      jeneng.className = "jeneng-entri";
      jeneng.textContent = siji.jeneng;
      larik.append(ikon, jeneng);
      larik.addEventListener("click", () => {
        if (siji.jinising === "wadhah") {
          muatModalDaftar(siji.dalan);
          return;
        }
        modalBerkas.kapilih = siji.dalan;
        for (const el of wadhah.querySelectorAll(".modal-entri")) {
          el.classList.toggle("kapilih", el === larik);
        }
        $("modal-isian-dalan").value =
          modalBerkas.jinising === "simpen" ? siji.jeneng : siji.dalan;
        $("modal-galat").hidden = true;
      });
      larik.addEventListener("dblclick", () => {
        if (siji.jinising === "berkas" && modalBerkas.jinising === "buka") {
          tutupModalBerkas(siji.dalan);
        }
      });
      wadhah.append(larik);
    }
    if (asil.kapotong) {
      wadhah.append(cathetanSisih("… daftar kapotong, isih ana entri liyane."));
    }
  } catch (g) {
    wadhah.textContent = "";
    wadhah.append(cathetanSisih("Ora bisa maca wadhah: " + pesenGalat(g)));
    modalBerkas.dalanSaiki = dalan || "";
    $("modal-dalan-saiki").textContent = modalBerkas.dalanSaiki;
  }
}
function modalBerkasOk() {
  const isian = $("modal-isian-dalan").value.trim();
  const galat = $("modal-galat");
  if (modalBerkas.jinising === "buka") {
    const dalan = isian || modalBerkas.kapilih;
    if (!dalan) {
      galat.textContent = "Pilih berkas dhisik utawa isi dalan berkas.";
      galat.hidden = false;
      return;
    }
    tutupModalBerkas(dalan);
    return;
  }
  if (!isian) {
    galat.textContent = "Isi jeneng utawa dalan tujuan dhisik.";
    galat.hidden = false;
    return;
  }
  const dalan = anaPamisah(isian)
    ? isian
    : gabungDalan(modalBerkas.dalanSaiki, isian);
  tutupModalBerkas(dalan);
}

/* ---------- Modal konfirmasi & bantuan ---------- */
let rampungKonfirmasi = null;
function takonKonfirmasi(teks, labelOk) {
  return new Promise((rampung) => {
    rampungKonfirmasi = rampung;
    $("modal-konfirmasi-teks").textContent = teks;
    $("modal-konfirmasi-ok").textContent = labelOk || "OK";
    $("modal-konfirmasi").hidden = false;
    $("modal-konfirmasi-batal").focus();
  });
}
function tutupKonfirmasi(asil) {
  $("modal-konfirmasi").hidden = true;
  const rampung = rampungKonfirmasi;
  rampungKonfirmasi = null;
  if (rampung) rampung(asil);
}
async function bukakBantuan() {
  $("modal-bantuan").hidden = false;
  $("isi-bantuan").textContent = "Muat bantuan…";
  $("modal-bantuan-ok").focus();
  try {
    const asil = await timbali("bantuan", {});
    $("isi-bantuan").textContent =
      typeof asil.teks === "string" && asil.teks.trim()
        ? asil.teks
        : "Bantuan durung kasedhiya.";
  } catch (g) {
    $("isi-bantuan").textContent = "Bantuan ora bisa dimuat: " + pesenGalat(g);
  }
}
function tutupBantuan() {
  $("modal-bantuan").hidden = true;
  if (tabAktif()) editor.focus();
}

/* ---------- Piranti: Jalan / Bangun / Hansip / Rapikake / Peling ---------- */
let tandhaPoll = 0;
function anyariTombolBatalake() {
  $("btn-batalake").hidden = !kahanan.pirantiMlaku;
  $("status-siap").textContent = kahanan.pirantiMlaku ? "Piranti mlaku…" : "Jowo siap";
}
function watesDetik() {
  const nilai = Math.floor(Number($("isian-wates").value));
  if (!isFinite(nilai) || nilai < 5) return 60;
  return Math.min(nilai, 3600);
}
async function pollPiranti(jinising, tab, konteks) {
  const tandha = ++tandhaPoll;
  kahanan.pirantiMlaku = true;
  anyariTombolBatalake();
  tampilPanel(jinising === "hansip" || jinising === "priksa-laras" ? "hansip" : "jalan");
  let offset = 0;
  let cithakanWisDisegarkan = false;
  const oyodLaras = (konteks && konteks.oyod_laras) || "";
  try {
    for (;;) {
      const asil = await timbali("piranti_priksa", { offset: offset });
      if (tandha !== tandhaPoll) return;
      const idPanelWeton = (jinising === "hansip" || jinising === "priksa-laras") ? "panel-hansip" : "panel-jalan";
      if (asil.ganti) {
        $(idPanelWeton).textContent = "";
      }
      if (typeof asil.weton_delta === "string" && asil.weton_delta) {
        tambahWeton(asil.weton_delta, idPanelWeton);
      }
      if (typeof asil.offset === "number" && isFinite(asil.offset)) {
        offset = asil.offset;
      } else if (typeof asil.weton_delta === "string") {
        offset += asil.weton_delta.length;
      }
      if (asil.masalah_owah !== false) anyariMasalah(asil.masalah, asil.cacah_masalah);
      else anyariMasalah(null, asil.cacah_masalah);
      anyariStatusHansip(asil.status_hansip);
      const oyodSaiki = asil.oyod_laras || oyodLaras;
      if (asil.cithakan_terkompile && oyodSaiki && !cithakanWisDisegarkan &&
          asil.kahanan === "mlaku") {
        cithakanWisDisegarkan = true;
        await segarkanTabCithakan(oyodSaiki);
        await anyarakePohonAsil(oyodSaiki);
      }

      if (asil.kahanan === "rampung" || asil.kahanan === "ora") {
        if (asil.ana_isi && tab && kahanan.tab.indexOf(tab) >= 0) {
          const isiAnyar = await tarikIsi();
          if (isiAnyar !== tab.isi) {
            const wiwit = editor.selectionStart;
            const pungkasan = editor.selectionEnd;
            tab.isi = isiAnyar;
            tab.kotor = true;
            if (tabAktif() === tab) {
              editor.value = isiAnyar;
              try {
                editor.setSelectionRange(
                  Math.min(wiwit, isiAnyar.length),
                  Math.min(pungkasan, isiAnyar.length));
              } catch (g) { /* ora masalah */ }
              anyariWerna();
              anyariNomerBaris(true);
              sinkronGulir();
              anyariKursor();
            }
            gambarTab();
            jadwalStruktur();
            cathetJalan("Isi tab dianyari saka asil " + jinising + " (durung kasimpen).");
          }
        }
        if (asil.kahanan === "ora") {
          cathetJalan("Piranti ora mlaku utawa wis rampung sadurunge dipriksa.");
        } else if (typeof asil.kode === "number") {
          cathetJalan("Rampung kanthi kode " + asil.kode + ".");
        } else {
          cathetJalan("Rampung.");
        }
        if (typeof asil.galat_baris === "number" && asil.galat_baris > 0 && tab) {
          if (tabAktif() !== tab) aktifakeTab(tab.id, true);
          menyangBaris(asil.galat_baris, asil.galat_kolom || 1);
        }
        if (oyodSaiki) {
          await segarkanTabCithakan(oyodSaiki);
          await anyarakePohonAsil(oyodSaiki);
        } else if (jinising === "bangun" || jinising === "bangun-berkas") {
          pohonWisDimuat = false;
          await muatPohon();
        }
        if (asil.ringkesan_bangun) {
          cathetJalan(asil.ringkesan_bangun);
          $("status-siap").textContent = asil.ringkesan_bangun;
          $("status-siap").title = asil.ringkesan_bangun;
        }
        if (asil.panel === "jalan" || asil.panel === "masalah" || asil.panel === "hansip") {
          tampilPanel(asil.panel);
        } else if (kahanan.cacahMasalah > 0) {
          tampilPanel("masalah");
        }
        break;
      }
      await turu(400);
      if (tandha !== tandhaPoll) return;
    }
  } catch (g) {
    if (tandha === tandhaPoll) {
      cathetGalat("Piranti " + jinising + " gagal dipriksa: " + pesenGalat(g));
    }
  } finally {
    if (tandha === tandhaPoll) {
      kahanan.pirantiMlaku = false;
      anyariTombolBatalake();
    }
  }
}
async function lakokakePiranti(jinising) {
  if (kahanan.pirantiMlaku) {
    cathetGalat("Piranti isih mlaku; enteni rampung utawa batalake dhisik.");
    return;
  }
  const tab = tabAktif();
  if (!tab) {
    cathetGalat("Ora ana berkas sing kabukak kanggo dilakokake.");
    return;
  }
  const eksplisitLaras = ["jalan-laras", "bangun-laras", "priksa-laras"].indexOf(jinising) >= 0;
  let konteksLaras = null;
  let cathetanSimpen = "";
  try {
    konteksLaras = await timbali("oyod_laras", { dalan: tab.dalan || "" });
  } catch (g) { konteksLaras = null; }
  if (konteksLaras && konteksLaras.oyod &&
      (eksplisitLaras || konteksLaras.laras || !tab.dalan)) {
    const asilSimpen = await simpenKabehLaras(konteksLaras.oyod);
    cathetanSimpen += asilSimpen.cathetan;
    if (!asilSimpen.ok) {
      tampilPanel(jinising === "hansip" || jinising === "priksa-laras" ? "hansip" : "jalan");
      tambahWeton(cathetanSimpen, (jinising === "hansip" || jinising === "priksa-laras") ? "panel-hansip" : "panel-jalan");
      return;
    }
  }
  const kasimpen = await simpenTab(tab, false);
  if (!kasimpen) {
    cathetGalat("Dibatalake: berkas durung kasimpen, " + jinising + " ora dilakokake.");
    return;
  }
  if (!konteksLaras || !konteksLaras.oyod) {
    try {
      konteksLaras = await timbali("oyod_laras", { dalan: tab.dalan || "" });
      if (konteksLaras && konteksLaras.oyod && (eksplisitLaras || konteksLaras.laras)) {
        const asilSimpen2 = await simpenKabehLaras(konteksLaras.oyod);
        cathetanSimpen += asilSimpen2.cathetan;
        if (!asilSimpen2.ok) {
          tampilPanel(jinising === "hansip" || jinising === "priksa-laras" ? "hansip" : "jalan");
          tambahWeton(cathetanSimpen, (jinising === "hansip" || jinising === "priksa-laras") ? "panel-hansip" : "panel-jalan");
          return;
        }
      }
    } catch (g) { /* backend piranti tetep dadi bukti pungkasan */ }
  }
  try {
    const asil = await timbali("piranti_miwiti", {
      jinising: jinising, dalan: tab.dalan, wates: watesDetik(),
    });
    if (typeof asil.pesen === "string" && asil.pesen) {
      /* Ora ana piranti sing mlaku (mis. Hansip .txt utawa
         situs ora dikenali): pesen jujur langsung, tanpa poll
         lan tanpa ngaku wis dipriksa. */
      const panel = asil.panel === "hansip" ? "hansip" : "jalan";
      tampilPanel(panel);
      tambahWeton(asil.pesen.endsWith("\n") ? asil.pesen : asil.pesen + "\n",
        panel === "hansip" ? "panel-hansip" : "panel-jalan");
      if (asil.status_hansip) anyariStatusHansip(asil.status_hansip);
      return;
    }
    tampilPanel(jinising === "hansip" || jinising === "priksa-laras" ? "hansip" : "jalan");
    if (cathetanSimpen) {
      tambahWeton(cathetanSimpen, (jinising === "hansip" || jinising === "priksa-laras") ? "panel-hansip" : "panel-jalan");
    }
    cathetJalan(asil.judhul || ("Miwiti " + jinising + ": " + tab.jeneng));
    await pollPiranti(jinising, tab, asil);
  } catch (g) {
    cathetGalat("Ora bisa miwiti " + jinising + ": " + pesenGalat(g));
  }
}
async function rapikakePeling(jinising) {
  if (kahanan.pirantiMlaku) {
    cathetGalat("Piranti isih mlaku; enteni rampung utawa batalake dhisik.");
    return;
  }
  const tab = tabAktif();
  if (!tab) {
    cathetGalat("Ora ana berkas sing kabukak.");
    return;
  }
  if (tab.dalan && ekstensiTab(tab) !== ".jowo") {
    cathetGalat((jinising === "rapikake" ? "Rapikake" : "Peling") +
      " mung kanggo kode .jowo; berkas iki ora diowahi. Template .cithakan Laras dikompile/divalidasi nganggo Hansip, Jalan, utawa Bangun (jowo laras priksa); template situs scripting dipriksa nganggo jowo layani --priksa.");
    return;
  }
  try {
    const asil = await unggah(jinising, tab.isi, tab.dalan || "");
    tampilPanel("jalan");
    cathetJalan(asil.judhul || ("Miwiti " + jinising + ": " + tab.jeneng));
    await pollPiranti(jinising, tab);
  } catch (g) {
    cathetGalat("Ora bisa miwiti " + jinising + ": " + pesenGalat(g));
  }
}
async function batalakePiranti() {
  if (!kahanan.pirantiMlaku) {
    cathetJalan("Ora ana piranti sing lagi mlaku.");
    return;
  }
  try {
    await timbali("piranti_batalake", {});
    cathetJalan("Panjaluk batal dikirim…");
  } catch (g) {
    cathetGalat("Ora bisa mbatalake piranti: " + pesenGalat(g));
  }
}

/* ---------- Salin dalan & aksara ---------- */
async function salinDalan() {
  const tab = tabAktif();
  if (!tab || !tab.dalan) {
    cathetGalat("Tab iki durung nduwe dalan berkas; simpen dhisik.");
    return;
  }
  try {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      await navigator.clipboard.writeText(tab.dalan);
    } else {
      const sauntara = document.createElement("textarea");
      sauntara.value = tab.dalan;
      sauntara.style.position = "fixed";
      sauntara.style.opacity = "0";
      document.body.append(sauntara);
      sauntara.select();
      document.execCommand("copy");
      sauntara.remove();
    }
    cathetJalan("Dalan kasalin: " + tab.dalan);
  } catch (g) {
    cathetGalat("Dalan ora bisa kasalin: " + pesenGalat(g));
  }
}
function gantiAksara(owah) {
  kahanan.aksara = Math.min(20, Math.max(11, kahanan.aksara + owah));
  document.documentElement.style.setProperty("--aksara-kode", kahanan.aksara + "px");
  sinkronGulir();
}

/* Cithakan situs scripting: folder anyar digawe Jowo tenan
   (gawe_situs), banjur oyod proyek pindhah lan index.jowo
   dibukak. Ora nimpa berkas sing wis ana. */
async function gaweSitus() {
  try {
    const asil = await timbali("gawe_situs", {});
    if (asil.oyod) {
      kahanan.oyod = asil.oyod;
      kahanan.situs = true;
      kahanan.proyek = jenengSakaDalan(asil.oyod) || asil.oyod;
      $("status-proyek").textContent = kahanan.proyek + " (situs skrip)";
      $("status-proyek").title = asil.oyod;
      pohonWisDimuat = false;
      await muatPohon();
    }
    if (asil.dalan) await bukakBerkas(asil.dalan);
    tampilPanel("jalan");
    cathetJalan("Cithakan situs scripting digawe ing " + (asil.oyod || "") +
      " (layani.konfig, index.jowo, _cithakan/rangka.cithakan, " +
      "_cithakan/omah.cithakan, ajeg/gaya.css). Pencet Jalan kanggo " +
      "jowo layani, banjur bukak " + (asil.url || "") + " ing browser.");
  } catch (g) {
    cathetGalat("Ora bisa nggawe cithakan situs: " + pesenGalat(g));
  }
}


async function gaweLaras() {
  try {
    const asil = await timbali("gawe_laras", {});
    if (asil.oyod) {
      kahanan.oyod = asil.oyod;
      kahanan.situs = false;
      kahanan.proyek = jenengSakaDalan(asil.oyod) || asil.oyod;
      $("status-proyek").textContent = kahanan.proyek + " (Laras)";
      $("status-proyek").title = asil.oyod;
      pohonWisDimuat = false;
      await muatPohon();
    }
    if (asil.dalan) await bukakBerkas(asil.dalan);
    tampilPanel("jalan");
    cathetJalan("Cithakan proyek Laras digawe ing " + (asil.oyod || "") +
      " (laras.konfig, inti.jowo, rute/web.jowo, rute/api.jowo, " +
      "pangolah/omah.jowo, model/, migrasi/, cithakan/omah.cithakan, " +
      "ajeg/gaya.css, README.md). Pencet Jalan kanggo jowo laras mlaku, " +
      "banjur bukak " + (asil.url || "") + " ing browser. Bangun nulis binari menyang " +
      (asil.binari || "asil/") + ".");
  } catch (g) {
    cathetGalat("Ora bisa nggawe cithakan proyek Laras: " + pesenGalat(g));
  }
}

/* ---------- Perintah (Ctrl+P, menu ⋯, pintasan) ---------- */
async function lakokakePerintah(kode) {
  switch (kode) {
    case "anyar": await tabAnyar("anyar"); break;
    case "buka": {
      const dalan = await bukakModalBerkas("buka", kahanan.oyod || "", "");
      if (dalan) await bukakBerkas(dalan);
      break;
    }
    case "simpan": await simpenTab(tabAktif(), false); break;
    case "simpan-minangka": await simpenTab(tabAktif(), true); break;
    case "tutup-tab": await tutupTab(tabAktif()); break;
    case "salin-dalan": await salinDalan(); break;
    case "cithakan-dhasar": await tabAnyar("dhasar"); break;
    case "cithakan-gui": await tabAnyar("gui"); break;
    case "cithakan-web": await tabAnyar("web"); break;
    case "cithakan-situs": await gaweSitus(); break;
    case "cithakan-laras": await gaweLaras(); break;
    case "jalan-laras": await lakokakePiranti("jalan-laras"); break;
    case "bangun-laras": await lakokakePiranti("bangun-laras"); break;
    case "priksa-laras": await lakokakePiranti("priksa-laras"); break;
    case "jalan-situs": await lakokakePiranti("jalan-situs"); break;
    case "priksa-situs": await lakokakePiranti("priksa-situs"); break;
    case "jalan-berkas": await lakokakePiranti("jalan-berkas"); break;
    case "bangun-berkas": await lakokakePiranti("bangun-berkas"); break;
    case "golek-ganti": tampilBarGolek(); break;
    case "rapikake": await rapikakePeling("rapikake"); break;
    case "peling": await rapikakePeling("peling"); break;
    case "hansip": await lakokakePiranti("hansip"); break;
    case "jalan": await lakokakePiranti("jalan"); break;
    case "bangun": await lakokakePiranti("bangun"); break;
    case "batalake": await batalakePiranti(); break;
    case "sidebar": gantiSisih(); break;
    case "panel": gantiPanel(); break;
    case "aksara-gedhe": gantiAksara(1); break;
    case "aksara-cilik": gantiAksara(-1); break;
    case "tema-hitam-perak": gantiTema("hitam-perak", true); break;
    case "tema-teal-baja": gantiTema("teal-baja", true); break;
    case "tema-biru-profesional": gantiTema("biru-profesional", true); break;
    case "tema-terang-bersih": gantiTema("terang-bersih", true); break;
    case "tema-gelap": gantiTema("gelap", true); break;
    case "mode-otomatis": gantiMode("otomatis", true, true); break;
    case "mode-raster": gantiMode("raster", true, true); break;
    case "mode-html": gantiMode("html", true, true); break;
    case "mode-native": gantiMode("native", true, true); break;
    case "target-linux-aarch64": gantiTarget("linux-aarch64", true, true); break;
    case "target-linux-x86_64": gantiTarget("linux-x86_64", true, true); break;
    case "target-windows-x86_64": gantiTarget("windows-x86_64", true, true); break;
    case "bantuan": await bukakBantuan(); break;
    default: cathetGalat("Perintah ora dingerteni: " + kode);
  }
}

/* ---------- Overlay Ctrl+P ---------- */
const golekGlobal = { asil: [], aktif: 0, tandha: 0, wektu: null };
const JENENG_JINISING_ASIL = { berkas: "Berkas", perintah: "Perintah", bantuan: "Bantuan" };
function bukakOverlayGolek() {
  tutupDropdownKabeh();
  $("overlay-golek").hidden = false;
  const isian = $("isian-golek-global");
  isian.value = "";
  isian.focus();
  golekGlobalSaiki("");
}
function tutupOverlayGolek() {
  $("overlay-golek").hidden = true;
  golekGlobal.tandha++;
  if (tabAktif()) editor.focus();
}
async function golekGlobalSaiki(pola) {
  const tandha = ++golekGlobal.tandha;
  const wadhah = $("asil-golek");
  if (!anaJembatan()) {
    golekGlobal.asil = [];
    wadhah.textContent = "";
    const kosong = document.createElement("div");
    kosong.className = "asil-kosong";
    kosong.textContent = "Jembatan trapan ora kasedhiya, pencarian ora bisa mlaku.";
    wadhah.append(kosong);
    return;
  }
  try {
    const asil = await timbali("golek_global", { pola: pola });
    if (tandha !== golekGlobal.tandha || $("overlay-golek").hidden) return;
    golekGlobal.asil = Array.isArray(asil.asil) ? asil.asil : [];
    golekGlobal.aktif = 0;
    gambarAsilGolek();
  } catch (g) {
    if (tandha !== golekGlobal.tandha) return;
    golekGlobal.asil = [];
    wadhah.textContent = "";
    const kosong = document.createElement("div");
    kosong.className = "asil-kosong";
    kosong.textContent = "Pencarian gagal: " + pesenGalat(g);
    wadhah.append(kosong);
  }
}
function gambarAsilGolek() {
  const wadhah = $("asil-golek");
  wadhah.textContent = "";
  if (!golekGlobal.asil.length) {
    const kosong = document.createElement("div");
    kosong.className = "asil-kosong";
    kosong.textContent = "Ora ana asil sing cocok.";
    wadhah.append(kosong);
    return;
  }
  const fragmen = document.createDocumentFragment();
  golekGlobal.asil.forEach((item, indeks) => {
    const el = document.createElement("div");
    el.className = "asil-item" + (indeks === golekGlobal.aktif ? " aktif" : "");
    el.setAttribute("role", "option");
    el.setAttribute("aria-selected", indeks === golekGlobal.aktif ? "true" : "false");
    const label = document.createElement("span");
    label.className = "label-asil";
    label.textContent = item.label || item.nilai || "";
    label.title = item.nilai || item.label || "";
    const jinising = document.createElement("span");
    jinising.className = "jinising-asil";
    jinising.textContent = JENENG_JINISING_ASIL[item.jinising] || item.jinising || "";
    el.append(label, jinising);
    el.dataset.indeks = String(indeks);
    fragmen.append(el);
  });
  wadhah.append(fragmen);
  const aktifEl = wadhah.children[golekGlobal.aktif];
  if (aktifEl) aktifEl.scrollIntoView({ block: "nearest" });
}
function tandhaniAsilAktif() {
  const wadhah = $("asil-golek");
  for (let i = 0; i < wadhah.children.length; i++) {
    const el = wadhah.children[i];
    el.classList.toggle("aktif", i === golekGlobal.aktif);
    el.setAttribute("aria-selected", i === golekGlobal.aktif ? "true" : "false");
  }
  const aktifEl = wadhah.children[golekGlobal.aktif];
  if (aktifEl) aktifEl.scrollIntoView({ block: "nearest" });
}
function pilihAsilGolek(indeks) {
  const item = golekGlobal.asil[indeks];
  if (!item) return;
  tutupOverlayGolek();
  if (item.jinising === "berkas") bukakBerkas(item.nilai);
  else if (item.jinising === "bantuan") bukakBantuan();
  else lakokakePerintah(item.nilai);
}

/* ---------- Golek-ganti ing tab aktif ---------- */
function tampilBarGolek() {
  if (!tabAktif()) {
    cathetGalat("Ora ana berkas sing kabukak kanggo digoleki.");
    return;
  }
  $("bar-golek").hidden = false;
  const kapilih = editor.value.slice(editor.selectionStart, editor.selectionEnd);
  if (kapilih && kapilih.indexOf("\n") < 0) $("isian-golek").value = kapilih;
  $("asil-golek-ganti").textContent = "";
  $("isian-golek").focus();
  $("isian-golek").select();
}
function ndhelikBarGolek() {
  $("bar-golek").hidden = true;
  if (tabAktif()) editor.focus();
}
function golekSabanjure() {
  const pola = $("isian-golek").value;
  const asil = $("asil-golek-ganti");
  if (!pola || !tabAktif()) return false;
  const isi = editor.value;
  let indeks = isi.indexOf(pola, editor.selectionEnd);
  if (indeks < 0) indeks = isi.indexOf(pola, 0);
  if (indeks < 0) {
    asil.textContent = "Ora ketemu";
    return false;
  }
  asil.textContent = "";
  editor.focus();
  try { editor.setSelectionRange(indeks, indeks + pola.length); } catch (g) { /* ora masalah */ }
  const baris = barisKolomSakaPosisi(indeks).baris;
  const dhuwur = dhuwurBaris();
  if (baris * dhuwur < editor.scrollTop + dhuwur ||
      baris * dhuwur > editor.scrollTop + editor.clientHeight - dhuwur * 2) {
    editor.scrollTop = Math.max(0, (baris - 4) * dhuwur);
  }
  sinkronGulir();
  anyariKursor();
  return true;
}
function gantiSiji() {
  const pola = $("isian-golek").value;
  if (!pola || !tabAktif()) return;
  const kapilih = editor.value.slice(editor.selectionStart, editor.selectionEnd);
  if (kapilih === pola) {
    sisipTeks($("isian-ganti").value);
  }
  golekSabanjure();
}
function gantiKabeh() {
  const pola = $("isian-golek").value;
  const tab = tabAktif();
  if (!pola || !tab) return;
  const bagean = editor.value.split(pola);
  const cacah = bagean.length - 1;
  if (cacah === 0) {
    $("asil-golek-ganti").textContent = "Ora ketemu";
    return;
  }
  const wiwit = editor.selectionStart;
  editor.value = bagean.join($("isian-ganti").value);
  try { editor.setSelectionRange(Math.min(wiwit, editor.value.length),
    Math.min(wiwit, editor.value.length)); } catch (g) { /* ora masalah */ }
  sawiseEditorOwah();
  $("asil-golek-ganti").textContent = cacah + " diganti";
  editor.focus();
}

/* ---------- Dropdown ---------- */
function tutupDropdownKabeh() {
  $("dropdown-tema").hidden = true;
  $("dropdown-target").hidden = true;
  $("menu-lain").hidden = true;
  $("btn-tema").setAttribute("aria-expanded", "false");
  $("btn-target").setAttribute("aria-expanded", "false");
  $("btn-menu-lain").setAttribute("aria-expanded", "false");
}
function gantiDropdown(idDropdown, idTombol) {
  const dropdown = $(idDropdown);
  const arepMbukak = dropdown.hidden;
  tutupDropdownKabeh();
  dropdown.hidden = !arepMbukak;
  $(idTombol).setAttribute("aria-expanded", arepMbukak ? "true" : "false");
}

/* ---------- Kadadeyan ---------- */
function pasangKadadeyan() {
  $("btn-buka").addEventListener("click", () => lakokakePerintah("buka"));
  $("btn-simpen").addEventListener("click", () => lakokakePerintah("simpan"));
  $("btn-jalan").addEventListener("click", () => lakokakePerintah("jalan"));
  $("btn-bangun").addEventListener("click", () => lakokakePerintah("bangun"));
  $("btn-bantuan").addEventListener("click", bukakBantuan);
  $("btn-sisih").addEventListener("click", gantiSisih);
  $("btn-anyari-proyek").addEventListener("click", muatPohon);
  $("btn-kosong-anyar").addEventListener("click", () => tabAnyar("anyar"));
  $("btn-priksa-hansip").addEventListener("click", () => lakokakePiranti("hansip"));
  $("btn-batalake").addEventListener("click", batalakePiranti);
  $("btn-panel-tutup").addEventListener("click", gantiPanel);
  $("btn-panel-bukak").addEventListener("click", gantiPanel);

  const pemicu = $("golek-pemicu");
  pemicu.addEventListener("click", bukakOverlayGolek);
  pemicu.addEventListener("focus", bukakOverlayGolek);
  pemicu.addEventListener("keydown", (e) => {
    if (e.key === "Enter" || e.key === " ") { e.preventDefault(); bukakOverlayGolek(); }
  });

  $("btn-tema").addEventListener("click", () => gantiDropdown("dropdown-tema", "btn-tema"));
  $("btn-target").addEventListener("click", () => gantiDropdown("dropdown-target", "btn-target"));
  for (const el of document.querySelectorAll(".pilihan-target")) {
    el.addEventListener("click", () => {
      tutupDropdownKabeh();
      gantiTarget(el.dataset.targetPilih, true, true);
    });
  }
  $("btn-menu-lain").addEventListener("click", () => gantiDropdown("menu-lain", "btn-menu-lain"));
  document.addEventListener("click", (e) => {
    if (!e.target.closest(".bungkus-dropdown")) tutupDropdownKabeh();
  });
  for (const el of document.querySelectorAll(".pilihan-tema")) {
    el.addEventListener("click", () => gantiTema(el.dataset.temaPilih, true));
  }
  for (const el of document.querySelectorAll(".pilihan-mode")) {
    el.addEventListener("click", () => gantiMode(el.dataset.modePilih, true, true));
  }
  for (const el of document.querySelectorAll("#menu-lain [data-perintah]")) {
    el.addEventListener("click", () => {
      tutupDropdownKabeh();
      lakokakePerintah(el.dataset.perintah);
    });
  }

  for (const el of document.querySelectorAll(".tab-panel-item")) {
    el.addEventListener("click", () => tampilPanel(el.dataset.panel));
    el.addEventListener("keydown", (e) => {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        tampilPanel(el.dataset.panel);
      }
    });
  }

  editor.addEventListener("input", sawiseEditorOwah);
  editor.addEventListener("scroll", sinkronGulir);
  editor.addEventListener("keyup", anyariKursor);
  editor.addEventListener("click", anyariKursor);
  editor.addEventListener("select", anyariKursor);
  editor.addEventListener("keydown", (e) => {
    if (e.key === "Tab") {
      e.preventDefault();
      if (e.shiftKey) {
        const wiwitanBaris = editor.value.lastIndexOf("\n", editor.selectionStart - 1) + 1;
        const bagean = editor.value.slice(wiwitanBaris, wiwitanBaris + 4);
        const spasi = bagean.match(/^ {1,4}/);
        if (spasi) {
          const wiwit = editor.selectionStart;
          const pungkasan = editor.selectionEnd;
          editor.setRangeText("", wiwitanBaris, wiwitanBaris + spasi[0].length, "preserve");
          try {
            editor.setSelectionRange(
              Math.max(wiwitanBaris, wiwit - spasi[0].length),
              Math.max(wiwitanBaris, pungkasan - spasi[0].length));
          } catch (g) { /* ora masalah */ }
          sawiseEditorOwah();
        }
      } else {
        sisipTeks("    ");
      }
    } else if (e.key === "Enter" && !e.ctrlKey && !e.metaKey) {
      const wiwitanBaris = editor.value.lastIndexOf("\n", editor.selectionStart - 1) + 1;
      const indentasi = (editor.value.slice(wiwitanBaris, editor.selectionStart)
        .match(/^[ \t]*/) || [""])[0];
      if (indentasi) {
        e.preventDefault();
        sisipTeks("\n" + indentasi);
      }
    }
  });

  $("btn-golek-sabanjure").addEventListener("click", golekSabanjure);
  $("btn-ganti-siji").addEventListener("click", gantiSiji);
  $("btn-ganti-kabeh").addEventListener("click", gantiKabeh);
  $("btn-golek-tutup").addEventListener("click", ndhelikBarGolek);
  for (const id of ["isian-golek", "isian-ganti"]) {
    $(id).addEventListener("keydown", (e) => {
      if (e.key === "Enter") {
        e.preventDefault();
        if (id === "isian-golek") golekSabanjure();
        else gantiSiji();
      }
    });
  }

  const isianGlobal = $("isian-golek-global");
  isianGlobal.addEventListener("input", () => {
    if (golekGlobal.wektu) clearTimeout(golekGlobal.wektu);
    golekGlobal.wektu = setTimeout(() => golekGlobalSaiki(isianGlobal.value), 180);
  });
  isianGlobal.addEventListener("keydown", (e) => {
    if (e.key === "ArrowDown" || e.key === "ArrowUp") {
      e.preventDefault();
      if (!golekGlobal.asil.length) return;
      const owah = e.key === "ArrowDown" ? 1 : -1;
      golekGlobal.aktif =
        (golekGlobal.aktif + owah + golekGlobal.asil.length) % golekGlobal.asil.length;
      tandhaniAsilAktif();
    } else if (e.key === "Enter") {
      e.preventDefault();
      pilihAsilGolek(golekGlobal.aktif);
    }
  });
  $("asil-golek").addEventListener("click", (e) => {
    const el = e.target.closest(".asil-item");
    if (el) pilihAsilGolek(Number(el.dataset.indeks));
  });
  $("asil-golek").addEventListener("mouseover", (e) => {
    const el = e.target.closest(".asil-item");
    if (el && golekGlobal.aktif !== Number(el.dataset.indeks)) {
      golekGlobal.aktif = Number(el.dataset.indeks);
      tandhaniAsilAktif();
    }
  });
  $("overlay-golek").addEventListener("click", (e) => {
    if (e.target === $("overlay-golek")) tutupOverlayGolek();
  });

  $("modal-berkas-ok").addEventListener("click", modalBerkasOk);
  $("modal-berkas-batal").addEventListener("click", () => tutupModalBerkas(null));
  $("modal-berkas-tutup").addEventListener("click", () => tutupModalBerkas(null));
  $("modal-munggah").addEventListener("click", () => {
    const induk = wadhahInduk(modalBerkas.dalanSaiki);
    if (induk && induk !== modalBerkas.dalanSaiki) muatModalDaftar(induk);
  });
  $("modal-isian-dalan").addEventListener("keydown", (e) => {
    if (e.key === "Enter") { e.preventDefault(); modalBerkasOk(); }
  });
  $("modal-bantuan-ok").addEventListener("click", tutupBantuan);
  $("modal-bantuan-tutup").addEventListener("click", tutupBantuan);
  $("modal-konfirmasi-ok").addEventListener("click", () => tutupKonfirmasi(true));
  $("modal-konfirmasi-batal").addEventListener("click", () => tutupKonfirmasi(false));

  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") {
      if (!$("modal-konfirmasi").hidden) { tutupKonfirmasi(false); return; }
      if (!$("modal-berkas").hidden) { tutupModalBerkas(null); return; }
      if (!$("modal-bantuan").hidden) { tutupBantuan(); return; }
      if (!$("overlay-golek").hidden) { tutupOverlayGolek(); return; }
      if (!$("dropdown-tema").hidden || !$("menu-lain").hidden) {
        tutupDropdownKabeh();
        return;
      }
      if (!$("bar-golek").hidden) { ndhelikBarGolek(); return; }
      return;
    }
    const modalMbukak = !$("modal-konfirmasi").hidden || !$("modal-berkas").hidden ||
      !$("modal-bantuan").hidden || !$("overlay-golek").hidden;
    if (modalMbukak) return;

    if (e.key === "F5") {
      e.preventDefault();
      lakokakePerintah("jalan");
      return;
    }
    if (!e.ctrlKey && !e.metaKey) return;
    const tombol = e.key.toLowerCase();
    const perintah = {
      n: "anyar", o: "buka", w: "tutup-tab", f: "golek-ganti",
      b: "sidebar", j: "panel",
    }[tombol];
    if (tombol === "s") {
      e.preventDefault();
      lakokakePerintah(e.shiftKey ? "simpan-minangka" : "simpan");
    } else if (tombol === "p") {
      e.preventDefault();
      bukakOverlayGolek();
    } else if (tombol === "+" || tombol === "=") {
      e.preventDefault();
      gantiAksara(1);
    } else if (tombol === "-" || tombol === "_") {
      e.preventDefault();
      gantiAksara(-1);
    } else if (perintah) {
      e.preventDefault();
      lakokakePerintah(perintah);
    }
  });

  window.addEventListener("beforeunload", (e) => {
    if (kahanan.tab.some((t) => t.kotor)) {
      e.preventDefault();
      e.returnValue = "";
    }
  });
}

/* ---------- Wiwitan anti-beku ---------- */
/* Tandha siyap: tab kapisan aktif lan editor bisa diketik.
   Watchdog mung menehi pesen Indonesia ing status/panel yen
   siyap ora teka; ora mateni proses lan ora mbusak gaweyan.
   Pohon proyek dimuat bertahap sawise siyap. */
let siyapWiwitan = false;
let wektuWatchdog = [];
function tandhaSiyapWiwitan() {
  if (siyapWiwitan) return;
  siyapWiwitan = true;
  for (const w of wektuWatchdog) clearTimeout(w);
  wektuWatchdog = [];
  if (!kahanan.pirantiMlaku) $("status-siap").textContent = "Jowo siap";
  // Penanda mode-aman: kabari Jowo IDE wis siyap tampil+ketik
  // supaya sesi sabanjure ora dipaksa Native (anti-beku).
  if (anaJembatan()) timbali("siyap_html", {}).catch(() => {});
  setTimeout(() => { muatPohon(); }, 900);
}
function miwitiWatchdog() {
  wektuWatchdog.push(setTimeout(() => {
    if (!siyapWiwitan) $("status-siap").textContent = "Masih memuat IDE…";
  }, 5000));
  wektuWatchdog.push(setTimeout(() => {
    if (siyapWiwitan) return;
    $("status-siap").textContent = "IDE lambat — lihat panel";
    tampilPanel("jalan");
    cathetJalan("IDE HTML/CSS lambat dimuat di mesin ini. Pekerjaanmu " +
      "tidak hilang dan tab kosong di atas tetap bisa diketik. Tunggu " +
      "sebentar, atau pilih mode Native lewat button Tema lalu tutup " +
      "dan buka lagi IDE — Raster jauh lebih ringan di HP/proot. " +
      "Mode Otomatis di HP memang memilih Raster sendiri.");
  }, 15000));
}
async function miwiti() {
  pasangKadadeyan();
  anyariTombolBatalake(); /* Batalake mung katon nalika piranti mlaku */
  gambarPilihanTemaMode();
  gambarPilihanTarget();
  terapanTampilan();
  gambarTab();
  gambarStruktur();
  anyariMasalah(null, 0);
  /* Tab lokal kosong langsung: tampilan + ketikan siyap dhisik,
     ora ngenteni jembatan/berkas pungkasan/proyek gedhe. */
  const tabWiwitanLokal = gaweTab(null, "anyar.jowo", "");
  aktifakeTab(tabWiwitanLokal.id, true);
  $("status-siap").textContent = "Muat IDE…";
  miwitiWatchdog();

  if (!anaJembatan()) {
    tampilPanel("jalan");
    cathetJalan("Jembatan trapan ora kasedhiya: kaca iki dibukak langsung ing " +
      "browser kanggo pratinjau, dudu saka Jowo. Tampilan tetep bisa dideleng, " +
      "nanging mbukak/nyimpen berkas lan piranti Jalan/Bangun/Hansip butuh " +
      "window.jowo.timbali saka modul trapan.");
    $("status-hansip").textContent = "Hansip: jembatan ora kasedhiya";
    $("status-hansip").classList.add("bebaya");
    $("status-siap").textContent = "Pratinjau";
    tandhaSiyapWiwitan();
    return;
  }

  let awal;
  try {
    awal = await timbali("kahanan_awal", {});
  } catch (g) {
    cathetGalat("Kahanan awal IDE ora bisa dimuat: " + pesenGalat(g));
    tandhaSiyapWiwitan();
    return;
  }

  if (typeof awal.versi === "string" && awal.versi) {
    kahanan.versi = awal.versi.replace(/^v/i, "");
  }
  $("pill-versi").textContent = "v" + kahanan.versi;
  gantiTema(awal.tema || "hitam-perak", false);
  gantiMode(awal.mode || "otomatis", false, false);
  kahanan.modeAktif = typeof awal.mode_aktif === "string" ? awal.mode_aktif : "";
  kahanan.alasanMode = typeof awal.alasan_mode === "string" ? awal.alasan_mode : "";
  const labelMode = kahanan.mode === "otomatis"
    ? "Otomatis -> HTML/CSS"
    : (kahanan.mode === "html" ? "HTML/CSS (manual)"
      : (kahanan.mode === "raster" ? "Raster (manual)" : "Native"));
  $("status-mode").textContent = labelMode;
  $("status-mode").title = kahanan.alasanMode;
  if (kahanan.alasanMode) cathetJalan(kahanan.alasanMode);
  if (TARGET_KABEH.indexOf(awal.mesin) >= 0) kahanan.mesin = awal.mesin;
  gantiTarget(awal.target || kahanan.mesin, false, false);
  if (typeof awal.sisih === "boolean") kahanan.sisih = awal.sisih;
  if (typeof awal.panel === "boolean") {
    kahanan.panel = awal.panel;
    kahanan.panelKaton = awal.panel;
  }
  terapanTampilan();
  gambarTabPanel(); /* tanpa meksa panel mbukak / nulis ulang pilihan kasimpen */
  kahanan.oyod = typeof awal.oyod === "string" ? awal.oyod : "";
  kahanan.proyek = typeof awal.proyek === "string" && awal.proyek
    ? awal.proyek
    : (jenengSakaDalan(kahanan.oyod) || "Jowo");
  kahanan.situs = !!awal.situs;
  $("status-proyek").textContent = kahanan.proyek + (kahanan.situs ? " (situs skrip)" : "");
  $("status-proyek").title = kahanan.oyod;

  /* Tab dibukak dhisik, pohon proyek keri (v0.19.1) lan
     dilewati yen sidebar didhelikake. */
  const argumen = Array.isArray(awal.argumen) ? awal.argumen.filter(Boolean) : [];
  let kabukak = false;
  if (argumen.length) {
    let tabWiwitan = null;
    for (const dalan of argumen) {
      const kasil = await bukakBerkas(dalan);
      if (kasil && !tabWiwitan) tabWiwitan = tabAktif();
    }
    if (tabWiwitan) { aktifakeTab(tabWiwitan.id, true); kabukak = true; }
  } else if (typeof awal.berkas === "string" && awal.berkas) {
    kabukak = await bukakBerkas(awal.berkas);
  }
  if (kabukak) {
    /* Tab lokal wiwitan dibuwang mung yen durung disentuh;
       yen pangguna wis ngetik, gaweyane ora ilang. */
    const lokal = kahanan.tab.find((x) => x.id === tabWiwitanLokal.id);
    if (lokal && !lokal.kotor && !lokal.isi && !lokal.dalan) {
      kahanan.tab = kahanan.tab.filter((x) => x.id !== lokal.id);
      gambarTab();
    }
  } else if (!tabWiwitanLokal.kotor && !tabWiwitanLokal.isi) {
    /* Ora ana berkas: isi cithakan menyang tab lokal sing wis ana. */
    try {
      const asil = await timbali("anyar", { cithakan: "anyar" });
      if (typeof asil.isi === "string") {
        tabWiwitanLokal.isi = asil.isi;
        aktifakeTab(tabWiwitanLokal.id, true);
      }
    } catch (g) { /* tab kosong tetep bisa diketik */ }
  }
  tandhaSiyapWiwitan();
}

miwiti();
