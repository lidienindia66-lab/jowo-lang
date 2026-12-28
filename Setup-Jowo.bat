@echo off
setlocal EnableExtensions
title Setup Jowo
rem ============================================================
rem Setup Jowo untuk Windows - urutan yang benar:
rem   1. Pasang sertifikat publik Jowo (Trusted Root + Publishers)
rem   2. Salin binari + pustaka satu versi ke folder tujuan
rem   3. Buat shortcut Jowo Editor dan Pedaringan di Desktop dan Start Menu (ikon aksara Jawa); Pedaringan dan asosiasi .pdn membuka Pedaringan Explorer
rem   4. Verifikasi: jowo --version lalu kompile contoh GPU
rem Jalankan berkas ini dari folder hasil ekstrak paket Windows
rem Jowo (satu folder dengan jowo.exe dan sertifikat-publik-jowo.cer).
rem Klik kanan - Run as administrator supaya sertifikat terpasang
rem untuk semua pengguna; tanpa administrator sertifikat dipasang
rem untuk pengguna ini saja.
rem ============================================================

set "SUMBER=%~dp0"
set "TUJUAN=%LOCALAPPDATA%\Programs\Jowo"

echo === Setup Jowo ===
echo Sumber : %SUMBER%
echo Tujuan : %TUJUAN%
echo.

rem --- Periksa berkas sumber lengkap, satu versi ---
for %%F in (jowo.exe jowo-editor.exe pedaringan-explorer.exe jowo.ico pedaringan.ico sertifikat-publik-jowo.cer) do (
  if not exist "%SUMBER%%%F" (
    echo [GAGAL] %%F tidak ada di folder ini. Ekstrak paket Windows Jowo dulu, lalu jalankan Setup-Jowo.bat dari folder hasil ekstrak.
    pause
    exit /b 1
  )
)
if not exist "%SUMBER%pustaka\gpu\utama.jowo" (
  echo [GAGAL] Folder pustaka tidak lengkap. Binari dan pustaka harus satu versi dari paket yang sama.
  pause
  exit /b 1
)

rem --- 1. Pasang sertifikat ---
echo [1/4] Memasang sertifikat publik Jowo...
net session >nul 2>&1
if %errorlevel%==0 (
  certutil -addstore -f Root "%SUMBER%sertifikat-publik-jowo.cer" >nul
  certutil -addstore -f TrustedPublisher "%SUMBER%sertifikat-publik-jowo.cer" >nul
  echo       Sertifikat terpasang untuk semua pengguna.
) else (
  certutil -user -addstore -f Root "%SUMBER%sertifikat-publik-jowo.cer" >nul
  certutil -user -addstore -f TrustedPublisher "%SUMBER%sertifikat-publik-jowo.cer" >nul
  echo       Sertifikat terpasang untuk pengguna ini. Untuk semua pengguna, jalankan sebagai administrator.
)
rem Lepas tanda unduhan internet supaya SmartScreen tidak menghalangi.
powershell -NoProfile -Command "Get-ChildItem -LiteralPath '%SUMBER%' -Recurse -File | Unblock-File -ErrorAction SilentlyContinue" >nul 2>&1

rem --- 2. Salin binari + pustaka satu versi ---
echo [2/4] Menyalin Jowo ke %TUJUAN% ...
if not exist "%TUJUAN%" mkdir "%TUJUAN%"
robocopy "%SUMBER%." "%TUJUAN%" /E /XD .git /NFL /NDL /NJH /NJS /NC /NS >nul
if %errorlevel% GEQ 8 (
  echo [GAGAL] Penyalinan gagal. Tutup editor Jowo yang sedang berjalan lalu ulangi.
  pause
  exit /b 1
)
echo       Binari dan pustaka tersalin satu versi.

rem --- 3. Shortcut editor + Pedaringan Explorer di Desktop dan Start Menu ---
echo [3/4] Membuat shortcut Jowo Editor dan Pedaringan...
powershell -NoProfile -Command "$s=(New-Object -ComObject WScript.Shell); foreach($d in @([Environment]::GetFolderPath('Desktop'), (Join-Path $env:APPDATA 'Microsoft\Windows\Start Menu\Programs'))) { $l=$s.CreateShortcut((Join-Path $d 'Jowo Editor.lnk')); $l.TargetPath='%TUJUAN%\jowo-editor.exe'; $l.WorkingDirectory='%TUJUAN%'; $l.Description='Editor Jowo'; $l.IconLocation='%TUJUAN%\jowo.ico,0'; $l.Save(); $l=$s.CreateShortcut((Join-Path $d 'Pedaringan.lnk')); $l.TargetPath='%TUJUAN%\pedaringan-explorer.exe'; $l.WorkingDirectory='%TUJUAN%'; $l.Description='Pedaringan Explorer - penyimpanan data Jowo (.pdn)'; $l.IconLocation='%TUJUAN%\pedaringan.ico,0'; $l.Save() }"
if %errorlevel% NEQ 0 (
  echo [GAGAL] Shortcut tidak bisa dibuat.
  pause
  exit /b 1
)
echo       Shortcut "Jowo Editor" dan "Pedaringan" ada di Desktop dan Start Menu.
rem Asosiasi .pdn Pedaringan untuk pengguna ini (HKCU, tanpa administrator).
reg add "HKCU\Software\Classes\.pdn" /ve /d "Pedaringan.Jowo" /f >nul
reg add "HKCU\Software\Classes\Pedaringan.Jowo" /ve /d "Berkas Pedaringan Jowo" /f >nul
reg add "HKCU\Software\Classes\Pedaringan.Jowo\DefaultIcon" /ve /d "%TUJUAN%\pedaringan.ico,0" /f >nul
reg add "HKCU\Software\Classes\Pedaringan.Jowo\shell\open\command" /ve /d "\"%TUJUAN%\pedaringan-explorer.exe\" \"%%1\"" /f >nul
echo       Berkas .pdn memakai ikon Pedaringan dan dibuka Pedaringan Explorer.

rem --- 4. Verifikasi kompile ---
echo [4/4] Verifikasi...
"%TUJUAN%\jowo.exe" --version
if %errorlevel% NEQ 0 (
  echo [GAGAL] jowo.exe tidak jalan. Kode: %errorlevel%
  pause
  exit /b 1
)
set "UJI=%TEMP%\jowo-setup-uji"
if not exist "%UJI%" mkdir "%UJI%"
pushd "%UJI%"
"%TUJUAN%\jowo.exe" --target x86_64-pc-windows-gnu "%TUJUAN%\contoh-gpu\inti.jowo" -o inti-windows-x86_64.exe
set "KODE=%errorlevel%"
popd
if not "%KODE%"=="0" (
  echo [GAGAL] Kompile contoh GPU gagal. Kode: %KODE%
  pause
  exit /b 1
)
if not exist "%UJI%\inti-windows-x86_64.exe" (
  echo [GAGAL] Kompile selesai tetapi binari hasil tidak ada.
  pause
  exit /b 1
)
echo.
echo === Selesai. Jowo terpasang dan kompile contoh GPU berhasil. ===
echo Buka "Jowo Editor" dari Desktop.
pause
endlocal
