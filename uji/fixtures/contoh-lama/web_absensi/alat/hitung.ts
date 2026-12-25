// Skrip TypeScript sisih server, dijalankan saka Jowo nganggo
// web.jalankan("contoh/web_absensi/alat/hitung.ts", 10).
// Sengaja tanpa enum supaya bisa jalan langsung ing Node/Bun.
import { catatan } from "./data.ts";

function jumlah<T>(daftar: readonly T[], ambil: (item: T) => number): number {
  return daftar.reduce((gunggung, item) => gunggung + ambil(item), 0);
}

function rapi(angka: number): string {
  return String(Math.round(angka * 100) / 100);
}

const total: number = jumlah(catatan, (a) => a.jam_lembur);
const rataRata: number = catatan.length === 0 ? 0 : total / catatan.length;
const palingAkeh = catatan.reduce((a, b) => (b.jam_lembur > a.jam_lembur ? b : a));

console.log(`Catatan: ${catatan.length}`);
console.log(`Total lembur: ${rapi(total)} jam`);
console.log(`Rata-rata: ${rapi(rataRata)} jam`);
console.log(`Paling akeh: ${palingAkeh.nama} ${rapi(palingAkeh.jam_lembur)} jam`);
