"use strict";
// Pandeleng wae: mriksa, ngetung, lan nyimpen iku urusan Jowo
// (utama.jowo) liwat jembatan trapan window.jowo.timbali().
const $ = (id) => document.getElementById(id);
const rupiah = (n) => "Rp" + Number(n || 0).toLocaleString("id-ID");

function nuduhake(dhaptar) {
  const awak = $("dhaptar");
  awak.textContent = "";
  let gunggung = 0;
  for (const c of dhaptar) {
    gunggung += c.gunggung;
    const larik = document.createElement("tr");
    for (const [isi, angka] of [[c.jeneng], [c.tanggal], [c.jam, 1],
                                [rupiah(c.upah_sajam), 1], [rupiah(c.gunggung), 1]]) {
      const kothak = document.createElement("td");
      if (angka) kothak.className = "angka";
      kothak.textContent = isi;
      larik.append(kothak);
    }
    awak.append(larik);
  }
  $("kosong").style.display = dhaptar.length ? "none" : "";
  $("gunggung").textContent = rupiah(gunggung);
}

function kahanan(pesen, galat) {
  $("kahanan").textContent = pesen;
  $("kahanan").className = galat ? "galat" : "";
}

// Kadadeyan saka Jowo sawise cathetan kasimpen ing berkas.
jowo.rungokake("kasimpen", (c) => kahanan(`Kasimpen: ${c.jeneng} · ${rupiah(c.gunggung)}`));

$("isian").addEventListener("submit", async (e) => {
  e.preventDefault();
  try {
    const dhaptar = await jowo.timbali("simpen", {
      jeneng: $("jeneng").value.trim(),
      tanggal: $("tanggal").value,
      jam: Number($("jam").value),
      upah_sajam: Number($("upah").value),
    });
    nuduhake(dhaptar);
    $("jeneng").value = ""; $("jam").value = "";
    $("jeneng").focus();
  } catch (galat) {
    kahanan(String(galat.message || galat), true);
  }
});

let siapResik = false;
$("resikake").addEventListener("click", async () => {
  if (!siapResik) {
    siapResik = true;
    $("resikake").textContent = "Yakin? Pencet maneh";
    $("resikake").className = "siap";
    setTimeout(() => { siapResik = false; $("resikake").textContent = "Resikake kabeh"; $("resikake").className = ""; }, 4000);
    return;
  }
  siapResik = false;
  $("resikake").textContent = "Resikake kabeh"; $("resikake").className = "";
  try { nuduhake(await jowo.timbali("resikake")); kahanan("Cathetan diresiki."); }
  catch (galat) { kahanan(String(galat.message || galat), true); }
});

$("tanggal").value = new Date().toISOString().slice(0, 10);
jowo.timbali("dhaptar").then(nuduhake)
  .catch((galat) => kahanan(String(galat.message || galat), true));
