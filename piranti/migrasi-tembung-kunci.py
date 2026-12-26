#!/usr/bin/env python3
"""Migrasi tembung kunci lawas (Jawascript v0.8 nganti v0.14) -> v0.15.0.

Nggarap layang `.jowo`; layang `.jawa` lawas dimigrasikake dhisik
nganggo piranti/migrasi-jowo.py, lagi alat iki yen tembung kuncine
isih lawas.

Deleng catatan migrasi lama kanggo owahan v0.15.0 (`ayo` -> `iki`,
`kriya`/`fungsi` -> `fungsi`), KAMUS.md kanggo jeneng baku, lan
catatan migrasi lama kanggo riwayat v0.8 -> v0.9. Siji lakon skrip iki
nggarap loro-lorone: berkas v0.8 langsung dadi v0.15.0, berkas
v0.9-v0.14 mung tembung kuncine sing ganti, berkas sing wis v0.15.0
ora owah (idempoten, kejaba wates jinising ing ngisor).

Aman sacara rancangan:
- Tulisan ("...") lan komentar (# ...) ORA tau diowahi, kalebu tembung
  `ayo`/`kriya` ing njerone; nilai tulisan sing bisa owah ("muat",
  "audio", "video") mung dielingake ing stderr.
- Tembung kunci lawas (ayo/kriya/fungsi/tulis/balekake/struktur/mut) iku
  tembung sing dipesen ing lexer lawas — ora tau sah dadi jeneng
  variabel, perangan, cara, utawa alias — dadi aman diganti ing ngendi
  wae ing njaba tulisan/komentar: fungsi, cekelan, jinising
  `fungsi(...) -> ...`, cara watak/nglakoni, `iki (a, b) = ...`.
- `iki` lan `fungsi` ing berkas lawas sing dienggo minangka JENENG
  (variabel, perangan, parameter, alias, lan sakpiturute) iku tabrakan:
  loro-lorone saiki tembung kunci sing dipesen. Skrip NOLAK kabeh lakon
  (ora ana berkas siji-sijia sing ditulis, metu kode 1) lan nyebut saben
  panggonane, amarga ngganti jeneng dhewe kanthi otomatis bisa ngrusak
  rujukan antar modul sing ora katon saka siji berkas. Ganti jenenge
  dhisik, banjur lakokake maneh. Wates jujur: jinising `fungsi(utuh)`
  tanpa `->` ora bisa dibedakake saka panggilan jeneng `fungsi`
  lawas, dadi uga ditolak — tulisen `fungsi(utuh) -> kosong`.
- Jeneng tipe mung diganti ing panggonan tipe: tandha tangan fungsi
  lan bageyan wangun. `iki teks = ...` utawa `{ jeneng: teks }` ora
  disentuh. `angka` dadi `pecahan` (makna lawas), ORA `utuh` — milih
  utuh iku gaweyan tangan.
- Builtin mung diganti yen diceluk (`jeneng(`), ora didhisiki `.`, lan
  berkas iku ora nemtokake fungsi kanthi jeneng padha.
- Deklarasi pustaka mung diganti liwat alias saka `nganggo` ing berkas
  iku dhewe, kalebu alias dhewe (`nganggo media dadi m` -> `m.suwene(...)`).

Panganggone:
    piranti/migrasi-tembung-kunci.py berkas.jowo            # asil menyang stdout
    piranti/migrasi-tembung-kunci.py --tulis a.jowo b.jowo  # nulis ing panggonane
"""
import re
import sys

TEMBUNG_KUNCI = {
    # v0.15.0: ayo -> iki, kriya (lan alias v0.8-ne fungsi) -> fungsi.
    "ayo": "iki", "kriya": "fungsi", "fungsi": "fungsi",
    "tulis": "nulis", "balekake": "mbalekake",
    "struktur": "wangun", "mut": "owah",
}
# Kabeh tembung kunci lawas lan anyar. Jeneng sawise `iki`/`fungsi`
# sing ana ing kene dudu jeneng anyar (tuladhane `kanggo iki ing ...`
# utawa `iki lan bener` ing berkas lawas), dadi dudu sintaks anyar.
KUNCI = {"nulis", "tulis", "iki", "ayo", "yen", "liyane", "nalika",
         "kanggo", "ing", "nganti", "fungsi", "kriya", "fungsi",
         "mbalekake", "balekake", "bener", "salah", "lan", "utawa",
         "ora", "wangun", "struktur", "pamilih", "cocogake", "owah",
         "mut", "nganggo", "dadi"}
# Tembung sing miwiti fungsi ing undhakan apa wae.
WIWIT_DEKLARASI = ("fungsi", "kriya", "fungsi")
TIPE = {
    "angka": "pecahan", "teks": "tulisan", "bool": "bolean",
    "socket": "sambungan", "tabel": "papan", "daftar": "dhaptar",
}
BUILTIN = {
    "dengarkan": "ngrungokake", "terima": "nampa", "metode": "cara",
    "dadi_angka": "tulisan_dadi_pecahan", "metode_http": "cara_http",
    "query_http": "pitakon_http", "header_http": "sirah_http",
    "param_query": "isi_pitakon", "form_http": "isian_http",
    "kuki_http": "titipan_http", "rute_cocog": "dalan_cocog",
    "param_rute": "isi_dalan", "json_teks": "json_tulisan",
    "json_angka": "json_pecahan", "json_bool": "json_bolean",
    "kirim_respons": "kirim_wangsulan", "kirim_teks": "kirim_tulisan",
    "layani_statis": "layani_ajeg", "lingkungan": "sakubeng",
    "lingkungan_angka": "sakubeng_pecahan",
}
PUSTAKA_ANYAR = {"data": "dhata", "media": "gambar_swara", "gui": "pandeleng",
                 "web": "jagad_maya", "webkit": "webkit", "layanan": "layanan",
                 "dhata": "dhata", "gambar_swara": "gambar_swara",
                 "pandeleng": "pandeleng", "jagad_maya": "jagad_maya"}
DEKLARASI_PUSTAKA = {
    "dhata": {"sel": "kothak", "sel_angka": "kothak_pecahan",
              "jumlah": "gunggung", "rata_rata": "pukul_rata",
              "kelompokake": "grombolake", "sel_csv": "kothak_csv",
              "tabel": "papan"},
    "gambar_swara": {"info": "katrangan", "durasi": "suwene",
                     "jenis": "rupane", "owahi_format": "owahi_wujud",
                     "potong_audio": "potong_swara",
                     "potong_video": "potong_tontonan",
                     "ekstrak_audio": "jupuk_swara"},
    "pandeleng": {"label": "tandha", "input": "isian", "nilai": "isine",
                  "atur_nilai": "atur_isi", "klik": "nutul",
                  "jalan": "mlaku", "tema": "gaya", "petunjuk": "pituduh"},
    "jagad_maya": {"alat": "prabote", "kompile_ts": "rakit_ts",
                   "bangun_situs": "rakit_panggonan",
                   "jalankan": "lakokake", "bukak_browser": "bukak_maya"},
    "webkit": {"versi": "nomer_undhakan", "render": "carane_gambar",
               "tema": "gaya", "muat_html": "momot_html",
               "muat_maneh": "momot_maneh", "lagi_muat": "lagi_momot",
               "url": "alamat", "kemajuan": "majune",
               "kode_http": "nomer_http", "status": "kahanan",
               "jalanake_js": "lakokake_js",
               "status_unduhan": "kahanan_unduhan",
               "kemajuan_unduhan": "majune_unduhan",
               "folder_unduhan": "wadhah_unduhan", "jalan": "mlaku"},
    "layanan": {},
}
# Entri hantu gui v0.8: kadhaptar ing pustaka.rs, ora ana runtime-ne.
HANTU_PANDELENG = {"atur_omah", "omah", "unduh", "status_unduhan",
                   "kemajuan_unduhan", "berkas_unduhan", "galat_unduhan",
                   "folder_unduhan", "cacah_unduhan", "batalake_unduhan"}
NILAI_TULISAN = {"muat": "momot", "audio": "swara", "video": "tontonan"}

TOKEN = re.compile(r'''
    (?P<tulisan>"(?:\\.|[^"\\])*")
  | (?P<komentar>\#.*)
  | (?P<jeneng>[^\W\d]\w*)
  | (?P<angka>[0-9]+(?:\.[0-9]+)?)
  | (?P<spasi>\s+)
  | (?P<simbol>->|==|!=|<=|>=|.)
''', re.VERBOSE)


def tokenisasi(baris):
    return [(m.lastgroup, m.group()) for m in TOKEN.finditer(baris)]


def wigati(token):
    """Indeks token sing wigati (dudu spasi/komentar)."""
    return [i for i, (j, _) in enumerate(token) if j not in ("spasi", "komentar")]


def sintaks_anyar(w, j, pos):
    """`iki`/`fungsi` ing w[pos] iku sintaks v0.15.0 sing cetha?

    Sing cetha: `iki jeneng`, `iki (a, b) = ...`, `fungsi jeneng`
    (fungsi lan cara), cekelan `fungsi (x: utuh) ...` / `fungsi
    ():`, lan jinising utawa cekelan mawa `->` sawise kurunge. Loro
    jeneng jejer ora tau sah ing basa lawas, dadi `iki jeneng` mesthi
    sintaks anyar; `kanggo iki ing ...` lan `iki lan bener` ora, amarga
    sing ngetutake tembung kunci. Liyane — kalebu jinising
    `fungsi(utuh)` tanpa `->`, sing wujude padha persis karo
    panggilan jeneng lawas — dianggep tabrakan lan ditolak, dudu ditebak.
    """
    sabanjure = w[pos + 1] if pos + 1 < len(w) else None
    if sabanjure is not None and j[pos + 1] == "jeneng" and sabanjure not in KUNCI:
        return True
    if sabanjure != "(":
        return False
    jero, tutup = 0, None
    for i in range(pos + 1, len(w)):
        if w[i] == "(":
            jero += 1
        elif w[i] == ")":
            jero -= 1
            if jero == 0:
                tutup = i
                break
    if tutup is None:
        return False
    sawise_tutup = w[tutup + 1] if tutup + 1 < len(w) else None
    if w[pos] == "iki":
        return sawise_tutup == "="
    if sawise_tutup == "->" or (tutup == pos + 2 and sawise_tutup == ":"):
        return True
    # Cekelan: parameter tansah mawa jinising, dadi ana ':' ing tataran
    # ndhuwur njero kurung. ':' ing njero peta/literal isian panggilan
    # lawas luwih jero lan ora dietung.
    jero = 0
    for teks in w[pos + 2:tutup]:
        if teks in ("(", "[", "{"):
            jero += 1
        elif teks in (")", "]", "}"):
            jero -= 1
        elif teks == ":" and jero == 0:
            return True
    return False


def migrasi(sumber, jeneng_berkas="<sumber>"):
    """Mbalekake (asil, eling, tabrakan); tabrakan ora kosong = aja ditulis."""
    eling, tabrakan = [], []
    baris_kabeh = sumber.split("\n")
    token_kabeh = [tokenisasi(b) for b in baris_kabeh]

    # Alias pustaka lan fungsi gawean dhewe ing berkas iki.
    alias = {}          # alias -> pustaka baku
    alias_ganti = {}    # alias lawas sing kudu diganti jenenge
    fungsi_dhewe = set()
    for token in token_kabeh:
        w = [token[i][1] for i in wigati(token)]
        j = [token[i][0] for i in wigati(token)]
        if len(w) >= 2 and w[0] == "nganggo" and j[1] == "jeneng" \
                and w[1] in PUSTAKA_ANYAR:
            baku = PUSTAKA_ANYAR[w[1]]
            a = w[3] if len(w) >= 4 and w[2] == "dadi" else w[1]
            alias[a] = baku
            if a == w[1] and a != baku:
                alias_ganti[a] = baku
        if len(w) >= 2 and w[0] in WIWIT_DEKLARASI:
            fungsi_dhewe.add(w[1])

    # Tabrakan v0.15.0 dhisik, sadurunge ngowahi apa-apa: `iki` utawa
    # `fungsi` sing dudu sintaks anyar sing cetha iku jeneng lawas
    # (utawa jinising fungsi tanpa `->`). Tulisan lan komentar ora
    # tau mrene, amarga dudu token jeneng.
    for no, token in enumerate(token_kabeh, 1):
        w_idx = wigati(token)
        w = [token[i][1] for i in w_idx]
        j = [token[i][0] for i in w_idx]
        for pos, teks in enumerate(w):
            if j[pos] == "jeneng" and teks in ("iki", "fungsi") \
                    and not sintaks_anyar(w, j, pos):
                tabrakan.append(
                    f"{jeneng_berkas}:{no}: '{teks}' ing kene jeneng lawas"
                    + (" (utawa jinising fungsi tanpa '->')"
                       if teks == "fungsi" else "")
                    + f", nanging '{teks}' saiki tembung kunci v0.15.0 sing "
                    f"dipesen; ganti jenenge dhisik"
                    + (" (jinising tulisen fungsi(...) -> kosong)"
                       if teks == "fungsi" else "")
                    + ", banjur lakokake maneh")

    indent_wangun = None
    asil = []
    for no, (mentah, token) in enumerate(zip(baris_kabeh, token_kabeh), 1):
        w_idx = wigati(token)
        w = [token[i][1] for i in w_idx]
        indent = len(mentah) - len(mentah.lstrip(" "))
        if w and indent_wangun is not None and indent <= indent_wangun:
            indent_wangun = None
        ing_wangun = indent_wangun is not None
        if w and w[0] in ("struktur", "wangun"):
            indent_wangun = indent
        tandha_tangan = bool(w) and w[0] in WIWIT_DEKLARASI
        # Panggonan tipe ing bageyan wangun: sawuse ':' kapisan.
        sawise_titikloro = False
        anyar = list(token)
        for pos, i in enumerate(w_idx):
            jinis, teks = token[i]
            if jinis == "tulisan" and teks[1:-1] in NILAI_TULISAN:
                eling.append(f"{jeneng_berkas}:{no}: nilai tulisan {teks} "
                             f"bisa dadi \"{NILAI_TULISAN[teks[1:-1]]}\" ing v0.9 "
                             f"— priksa tangan, ora diganti skrip")
            sadurunge = w[pos - 1] if pos else None
            sawise = w[pos + 1] if pos + 1 < len(w) else None
            if ing_wangun and teks == ":" and sadurunge is not None:
                sawise_titikloro = True
                continue
            if jinis != "jeneng":
                continue
            if teks in TEMBUNG_KUNCI and sadurunge != ".":
                anyar[i] = (jinis, TEMBUNG_KUNCI[teks])
            elif sadurunge == "nganggo" and teks in PUSTAKA_ANYAR:
                anyar[i] = (jinis, PUSTAKA_ANYAR[teks])
            elif sadurunge == "." and pos >= 2 and w[pos - 2] in alias:
                pustaka = alias[w[pos - 2]]
                if pustaka == "pandeleng" and teks in HANTU_PANDELENG:
                    eling.append(f"{jeneng_berkas}:{no}: {w[pos-2]}.{teks} iku "
                                 f"entri hantu gui v0.8 (ora ana runtime) — ora diganti")
                elif teks in DEKLARASI_PUSTAKA[pustaka]:
                    anyar[i] = (jinis, DEKLARASI_PUSTAKA[pustaka][teks])
            elif teks in alias_ganti and sawise == ".":
                anyar[i] = (jinis, alias_ganti[teks])
            elif teks in TIPE and sadurunge != "." and (
                    (tandha_tangan and sadurunge in (":", "->", "&", "<", "owah", "mut"))
                    or (ing_wangun and sawise_titikloro)):
                anyar[i] = (jinis, TIPE[teks])
                if teks == "angka":
                    eling.append(f"{jeneng_berkas}:{no}: angka -> pecahan; "
                                 f"yen kudu utuh, ganti tangan")
            elif teks in BUILTIN and sadurunge != "." and sawise == "(" \
                    and teks not in fungsi_dhewe and sadurunge not in WIWIT_DEKLARASI:
                anyar[i] = (jinis, BUILTIN[teks])
        asil.append("".join(t for _, t in anyar))
    return "\n".join(asil), eling, tabrakan


def main():
    arg = [a for a in sys.argv[1:] if a != "--tulis"]
    tulis = "--tulis" in sys.argv[1:]
    if not arg:
        print(__doc__, file=sys.stderr)
        return 2
    # Kabeh berkas digarap dhisik: siji tabrakan nolak kabeh lakon,
    # supaya proyek ora keri setengah lawas setengah anyar.
    gaweyan, tabrakan_kabeh = [], []
    for jalur in arg:
        with open(jalur, encoding="utf-8") as f:
            sumber = f.read()
        asil, eling, tabrakan = migrasi(sumber, jalur)
        for e in eling:
            print("ELING:", e, file=sys.stderr)
        tabrakan_kabeh += tabrakan
        gaweyan.append((jalur, asil))
    if tabrakan_kabeh:
        for t in tabrakan_kabeh:
            print("TABRAKAN:", t, file=sys.stderr)
        print("migrasi ditolak: ora ana berkas sing ditulis", file=sys.stderr)
        return 1
    for jalur, asil in gaweyan:
        if tulis:
            with open(jalur, "w", encoding="utf-8") as f:
                f.write(asil)
        else:
            sys.stdout.write(asil)
    return 0


if __name__ == "__main__":
    sys.exit(main())
