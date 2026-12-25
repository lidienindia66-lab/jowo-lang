# Spec RPM Jowo 0.45.2 untuk Fedora aarch64.
# Paket RPM rilis dibangun penulis RPM murni deterministik di
# paket-0.45.py dari pohon usr/ yang sama persis dengan .deb
# aarch64 (VM pembangunan tidak punya rpmbuild); spec ini
# menyatakan metadata, dependensi, scriptlet, dan %files yang
# sama, dan bisa dipakai membangun ulang RPM dari .deb aarch64
# di Fedora aarch64 dengan dpkg terpasang:
#   rpmbuild -bb jowo.spec
# Dependensi Fedora dipadankan dari Depends/Suggests .deb
# (libc6->glibc, libgcc-s1->libgcc, libgtk-3-0->gtk3,
# libglib2.0-0->glib2, libcairo2->cairo,
# libgdk-pixbuf-2.0-0->gdk-pixbuf2; Suggests menjadi
# Recommends). Lisensi Jowo belum dinyatakan di repositori,
# jadi License ditulis apa adanya, tidak dikarang.
Name:           jowo
Version:        0.45.2
Release:        1
Summary:        Bahasa pemrograman Jowo dan IDE Editor Jowo Hitam Perak
License:        Unspecified
BuildArch:      aarch64
Source0:        jowo-0.45.2-aarch64.deb
BuildRequires:  dpkg
Requires:       glibc >= 2.39
Requires:       libgcc
Requires:       gtk3
Requires:       glib2
Requires:       cairo
Requires:       gdk-pixbuf2
Requires:       /bin/sh
Recommends:     webkit2gtk4.1
Recommends:     openssl-libs
Recommends:     sqlite-libs
Recommends:     libargon2
Recommends:     libpq
Recommends:     ca-certificates
Recommends:     dejavu-sans-fonts
Recommends:     dejavu-sans-mono-fonts
Recommends:     ffmpeg

%description
Jowo 0.45.2 nol Rust: paket, source, dan build pengguna nol
Rust/rustc/Cargo; backend asli satu-satunya jalur kompilasi dan
flag lama --backend=rust/--rust adalah galat migrasi. Laras
hanya framework. IDE Hitam Perak mode Raster, native cadangan
GTK3; mode HTML butuh webkit2gtk4.1 yang hanya Recommends.
Ikon menu menjalankan peluncur jowo-editor-luncur yang
menormalkan lingkungan menu, mencatat ke
~/.cache/jowo/launcher.log, dan menampilkan dialog galat
Indonesia bila editor gagal dibuka. Bukan klaim aman
mutlak/audit independen; batas bukti di CATATAN-JOWO-0.45.2.md.

%prep
%setup -q -c -T
cp %{SOURCE0} .

%build
# Tidak ada kompilasi di sini: binari aarch64 sudah dibangun
# bootstrap Jowo dari source dan dikemas di .deb Source0.

%install
rm -rf %{buildroot}
mkdir -p %{buildroot}
dpkg-deb -x jowo-0.45.2-aarch64.deb %{buildroot}

%post
update-desktop-database /usr/share/applications >/dev/null 2>&1 || :
gtk-update-icon-cache -f -t /usr/share/icons/hicolor >/dev/null 2>&1 || :

%postun
if [ "$1" -eq 0 ]; then
  update-desktop-database /usr/share/applications >/dev/null 2>&1 || :
  gtk-update-icon-cache -f -t /usr/share/icons/hicolor >/dev/null 2>&1 || :
fi

%files
/usr/bin/jowo
/usr/bin/jowo-ngarep
/usr/bin/jowo-editor
/usr/bin/jowo-editor-luncur
/usr/lib/jowo/
/usr/share/applications/jowo-editor.desktop
/usr/share/icons/hicolor/512x512/apps/jowo.png
/usr/share/jowo/
/usr/share/doc/jowo/
%dir /usr/share/mime/packages
/usr/share/mime/packages/jowo.xml

%changelog
* Fri Dec 25 2026 Jowo <jowo@localhost> - 0.45.2-1
- Rilis 0.45.2: peluncur menu jowo-editor-luncur dan paket
  RPM Fedora aarch64.
