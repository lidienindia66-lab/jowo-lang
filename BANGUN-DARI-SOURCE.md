# Bangun Jowo 0.45.2 dari source (nol Rust)

Tidak perlu Rust, rustc, Cargo, atau compiler C. Yang perlu hanya
binari `jowo` 0.45.2 (atau seed jowo v0.42.0 final hasil bootstrap; seed/historis)
dengan folder `pustaka/` sejajar di sampingnya, satu versi.

Dari folder hasil ekstraksi source ini:

    ./jowo kompiler/utama.jowo -o jowo-gen1
    ./jowo-gen1 kompiler/utama.jowo -o jowo-gen2
    ./jowo-gen2 kompiler/utama.jowo -o jowo-gen3
    ./jowo-gen3 kompiler/utama.jowo -o jowo-gen4
    cmp jowo-gen2 jowo-gen3 && cmp jowo-gen3 jowo-gen4

`pustaka/` hasil ekstraksi harus disalin ke samping tiap binari
gen. Di HP cukup satu perintah `bash bootstrap-jowo-0.45.2.sh`
(skrip mencari .deb + source sendiri, memverifikasi sha256,
menjalankan gen1-gen4, menulis HASIL-BOOTSTRAP.txt).
Flag lama `--backend=rust`/`--rust` adalah galat migrasi.
