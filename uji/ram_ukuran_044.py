#!/usr/bin/env python3
# Regresi v0.44.0: RSS sesudah gelombang async harus surut saat
# menganggur, program kecil tetap ramping, dan gelombang berikut
# tetap benar. Komentar Indonesia; keluaran uji Indonesia.
import os, socket, sqlite3, subprocess, sys, tempfile, time
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
JOWO=Path(os.environ.get('JOWO_BIN', ROOT/'jowo'))
def tree(pid):
    out=[pid]
    for p in Path('/proc').glob('[0-9]*'):
        try:
            if int((p/'stat').read_text().split()[3])==pid: out+=tree(int(p.name))
        except Exception: pass
    return out
def rss(pid):
    total=0
    for x in tree(pid):
        try:
            for line in open(f'/proc/{x}/smaps_rollup'):
                if line.startswith('Pss:'): total+=int(line.split()[1])
        except Exception: pass
    return total/1024
def req(port,path):
    s=socket.create_connection(('127.0.0.1',port),timeout=10)
    s.sendall(f'GET {path} HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\nConnection: close\r\n\r\n'.encode())
    d=b''
    while True:
        b=s.recv(4096)
        if not b: break
        d+=b
    s.close(); return d
def main():
    lulus=gagal=0
    def cek(nama,ok,detail=''):
        nonlocal lulus,gagal
        print(('LULUS ' if ok else 'GAGAL ')+nama,detail)
        lulus+=ok; gagal+=not ok
    with tempfile.TemporaryDirectory() as td:
        td=Path(td)
        halo=td/'halo.jowo'; halo.write_text('upomo utama():\n    nulis "halo"\nutama()\n')
        subprocess.run([str(JOWO),'bangun',str(halo),'-o',str(td/'halo')],check=True,capture_output=True)
        cek('program kecil ramping',(td/'halo').stat().st_size<32768,str((td/'halo').stat().st_size))
        src=ROOT.parent/'benchmark-jowo-0.41.0/jowo-inti/utama.jowo'
        if not src.exists():
            print('LEWAT server benchmark tidak ada'); return 0
        subprocess.run([str(JOWO),'bangun',str(src),'-o',str(td/'server')],check=True,capture_output=True)
        for nama in ['bench.db','sesi.db']:
            con=sqlite3.connect(td/nama); con.execute('CREATE TABLE karyawan(id INTEGER PRIMARY KEY,jeneng TEXT,email TEXT)'); con.execute('CREATE TABLE barang(id INTEGER PRIMARY KEY,jeneng TEXT,nilai INTEGER)'); con.execute("INSERT INTO barang VALUES(1,'kopi',42)"); con.commit(); con.close()
        env=dict(os.environ,BENCH_PORT='19446',BENCH_DB=str(td/'bench.db'),BENCH_SESI_DB=str(td/'sesi.db'))
        p=subprocess.Popen([str(td/'server')],env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        try:
            for _ in range(100):
                try:
                    if b' 200 ' in req(19446,'/halo')[:20]: break
                except Exception: time.sleep(.1)
            awal=rss(p.pid)
            socks=[]
            for _ in range(400):
                s=socket.create_connection(('127.0.0.1',19446),timeout=10)
                s.sendall(b'GET /alon50 HTTP/1.1\r\nHost: 127.0.0.1:19446\r\nConnection: close\r\n\r\n'); socks.append(s)
            puncak=rss(p.pid); ok=0
            for s in socks:
                d=b''
                while True:
                    b=s.recv(4096)
                    if not b: break
                    d+=b
                ok+=b' 200 ' in d[:20]; s.close()
            cek('400 tunggu benar',ok==400,f'{ok}/400')
            # Beri reactor beberapa detik menganggur untuk sapuan idle.
            for _ in range(50):
                req(19446,'/halo'); time.sleep(.1)
            sesudah=rss(p.pid)
            cek('PSS idle surut dari puncak',sesudah<puncak-2,f'awal={awal:.1f} puncak={puncak:.1f} sesudah={sesudah:.1f} MiB')
            cek('gelombang berikut benar',b' 200 ' in req(19446,'/alon50')[:20])
        finally:
            p.terminate()
    print(f'ram_ukuran_044: {lulus} lulus, {gagal} gagal')
    return 1 if gagal else 0
if __name__=='__main__': sys.exit(main())
