// Hitungan absensi: generic cilik, enum, lan format angka.
import type { Absensi } from "./api.ts";

export enum Kategori {
  Lembur = "lembur",
  OraLembur = "ora lembur",
}

export type Ringkesan = {
  catatan: number;
  total: number;
  rataRata: number;
};

export function jumlah<T>(
  daftar: readonly T[],
  ambil: (item: T) => number,
): number {
  return daftar.reduce((gunggung, item) => gunggung + ambil(item), 0);
}

export function ringkes(absensi: readonly Absensi[]): Ringkesan {
  const total = jumlah(absensi, (a) => a.jam_lembur);
  return {
    catatan: absensi.length,
    total,
    rataRata: absensi.length === 0 ? 0 : total / absensi.length,
  };
}

export function kategori(a: Absensi): Kategori {
  return a.jam_lembur > 0 ? Kategori.Lembur : Kategori.OraLembur;
}

// 11 dadi "11", 2.2000000000000002 dadi "2.2", 3.5 tetep "3.5".
export function rapi(angka: number): string {
  return String(Math.round(angka * 100) / 100);
}
