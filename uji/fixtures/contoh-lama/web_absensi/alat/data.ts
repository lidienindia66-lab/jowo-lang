// Data contoh sing padha karo utama.jowo (GET /api/absensi):
// 5 catatan, total lembur 11 jam, rata-rata 2.2 jam.

export interface Absensi {
  nama: string;
  hari: string;
  tanggal: string;
  jam_lembur: number;
}

export const catatan: Absensi[] = [
  { nama: "Arin", hari: "Senen", tanggal: "2026-12-07", jam_lembur: 3.5 },
  { nama: "Arin", hari: "Selasa", tanggal: "2026-12-08", jam_lembur: 2 },
  { nama: "Budi", hari: "Senen", tanggal: "2026-12-07", jam_lembur: 4 },
  { nama: "Budi", hari: "Rebo", tanggal: "2026-12-09", jam_lembur: 1.5 },
  { nama: "Citra", hari: "Senen", tanggal: "2026-12-07", jam_lembur: 0 },
];
