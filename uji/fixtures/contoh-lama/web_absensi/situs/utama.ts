// Kaca utama: njupuk /api/absensi, banjur nggambar tabel lan ringkesan.
// API DOM sing dienggo sengaja cilik (getElementById, createElement,
// textContent, appendChild) supaya gampang diuji lan data saka API
// ora tau mlebu dadi HTML.
import { ambilAbsensi } from "./api.ts";
import { kategori, rapi, ringkes } from "./hitung.ts";

function sel(teks: string): HTMLTableCellElement {
  const td = document.createElement("td");
  td.textContent = teks;
  return td;
}

async function utama(): Promise<void> {
  const daftar = document.getElementById("daftar-absensi");
  const wadahRingkesan = document.getElementById("ringkesan");
  if (daftar === null || wadahRingkesan === null) {
    throw new Error("wadah daftar-absensi/ringkesan ora ketemu");
  }

  const absensi = await ambilAbsensi();
  for (const a of absensi) {
    const baris = document.createElement("tr");
    baris.appendChild(sel(a.nama));
    baris.appendChild(sel(a.hari));
    baris.appendChild(sel(a.tanggal));
    baris.appendChild(sel(rapi(a.jam_lembur)));
    baris.appendChild(sel(kategori(a)));
    daftar.appendChild(baris);
  }

  const r = ringkes(absensi);
  wadahRingkesan.textContent =
    `Total lembur: ${rapi(r.total)} jam saka ${r.catatan} catatan ` +
    `(rata-rata ${rapi(r.rataRata)} jam saben catatan)`;
}

utama().catch((galat: unknown) => {
  const wadahRingkesan = document.getElementById("ringkesan");
  if (wadahRingkesan !== null) {
    wadahRingkesan.textContent = `Galat: ${String(galat)}`;
  }
});
