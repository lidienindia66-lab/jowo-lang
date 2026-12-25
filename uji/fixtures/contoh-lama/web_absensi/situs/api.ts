// Bentuk data saka backend Jowo (GET /api/absensi) lan cara njupuke.

export interface Absensi {
  nama: string;
  hari: string;
  tanggal: string;
  jam_lembur: number;
}

export async function ambilAbsensi(): Promise<Absensi[]> {
  const wangsulan = await fetch("/api/absensi");
  if (!wangsulan.ok) {
    throw new Error(`API absensi mangsuli ${wangsulan.status}`);
  }
  return (await wangsulan.json()) as Absensi[];
}
