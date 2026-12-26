/* Harness UJI Win32 untuk uji/editor_windows_e2e.py — bukan bagian
 * produk Jowo dan tidak pernah masuk paket. Dijalankan di Wine yang
 * sama dengan editor supaya suite bisa membaca kontrol asli
 * (EnumChildWindows, teks RichEdit/EDIT/STATIC lewat WM_GETTEXT,
 * geometri layar, baris SysTreeView32) alih-alih menebak dari
 * piksel saja. Interaksi pengguna (ketik, klik tab/pohon/tombol/
 * menu, seret paned, pintasan) tetap lewat XTEST sungguhan;
 * satu-satunya aksi harness adalah SetFocus. HMENU lintas proses
 * tidak bisa dibaca di Wine, jadi menu memang diklik sungguhan.
 *
 * Perintah:
 *   harness list            semua jendela editor/dialog + anaknya
 *   harness wit <hwnd>      cacah/tinggi baris/baris terlihat pohon
 *   harness fokus <hwnd>    SetFocus (AttachThreadInput)
 *   harness pilihan <hwnd>  EM_GETSEL (awal akhir, unit UTF-16)
 * Keluaran teks ASCII: karakter di luar ASCII cetak ditulis \uXXXX
 * per unit UTF-16, jadi tidak tergantung codepage konsol Wine.
 */
#define UNICODE
#define _UNICODE
#include <windows.h>
#include <commctrl.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <wchar.h>

static HWND utama = NULL;

static void cetak_teks(const WCHAR *s) {
    for (; *s; s++) {
        if (*s == L'\\') fputs("\\\\", stdout);
        else if (*s >= 32 && *s < 127) putchar((char)*s);
        else printf("\\u%04x", (unsigned)*s);
    }
}

/* WM_GETTEXT dengan batas waktu: jendela yang macet tidak boleh
 * menggantung suite. Lintas proses dimarshal Win32/Wine. */
static void teks_jendela(HWND h, WCHAR *buf, int max) {
    DWORD_PTR asil = 0;
    buf[0] = 0;
    SendMessageTimeoutW(h, WM_GETTEXT, (WPARAM)max, (LPARAM)buf,
                        SMTO_ABORTIFHUNG, 3000, &asil);
    buf[max - 1] = 0;
}

static void cetak_jendela(HWND h) {
    WCHAR kelas[128], teks[16384];
    RECT r;
    GetClassNameW(h, kelas, 128);
    GetWindowRect(h, &r);
    teks_jendela(h, teks, 16384);
    printf("W\t%llu\t%llu\t", (unsigned long long)(UINT_PTR)h,
           (unsigned long long)(UINT_PTR)GetParent(h));
    cetak_teks(kelas);
    printf("\t%d\t%ld,%ld,%ld,%ld\t%d\t", IsWindowVisible(h) ? 1 : 0,
           r.left, r.top, r.right, r.bottom, GetDlgCtrlID(h));
    cetak_teks(teks);
    putchar('\n');
}

static BOOL CALLBACK anak_cb(HWND h, LPARAM p) {
    (void)p;
    cetak_jendela(h);
    return TRUE;
}

static int kelas_sama(HWND h, const WCHAR *jeneng) {
    WCHAR kelas[128];
    GetClassNameW(h, kelas, 128);
    return wcscmp(kelas, jeneng) == 0;
}

static BOOL CALLBACK pucuk_cb(HWND h, LPARAM p) {
    WCHAR teks[512];
    (void)p;
    /* Judul editor selalu berakhiran "Jowo IDE"; jendela Jowo
     * lain di prefix yang sama tidak boleh ikut terpilih. */
    if (kelas_sama(h, L"JowoJendela")) {
        teks_jendela(h, teks, 512);
        if (wcsstr(teks, L"Jowo IDE")) utama = h;
    }
    return TRUE;
}

static BOOL CALLBACK dhaptar_cb(HWND h, LPARAM p) {
    (void)p;
    /* Jendela editor dan dialog modalnya (#32770) saja; jendela
     * Wine lain (IME, desktop) hanya membuat bising. */
    if (h == utama || kelas_sama(h, L"#32770")) {
        cetak_jendela(h);
        EnumChildWindows(h, anak_cb, 0);
    }
    return TRUE;
}

static LRESULT kirim(HWND h, UINT pesen, WPARAM w, LPARAM l) {
    DWORD_PTR asil = 0;
    if (!SendMessageTimeoutW(h, pesen, w, l, SMTO_ABORTIFHUNG, 3000, &asil))
        return -1;
    return (LRESULT)asil;
}

int main(int argc, char **argv) {
    if (argc < 2) return 2;
    EnumWindows(pucuk_cb, 0);
    if (!strcmp(argv[1], "list")) {
        EnumWindows(dhaptar_cb, 0);
        return 0;
    }
    if (argc < 3) return 2;
    HWND h = (HWND)(UINT_PTR)strtoull(argv[2], NULL, 10);
    if (!strcmp(argv[1], "wit")) {
        printf("cacah\t%lld\n", (long long)kirim(h, TVM_GETCOUNT, 0, 0));
        printf("dhuwur\t%lld\n", (long long)kirim(h, TVM_GETITEMHEIGHT, 0, 0));
        printf("kapilih\t%llu\n", (unsigned long long)(UINT_PTR)
               kirim(h, TVM_GETNEXTITEM, TVGN_CARET, 0));
        HTREEITEM it = (HTREEITEM)kirim(h, TVM_GETNEXTITEM, TVGN_FIRSTVISIBLE, 0);
        int nomer = 0;
        while (it && nomer < 200) {
            /* TVM_GETITEMRECT/TVM_GETITEM membawa penunjuk; Wine
             * mungkin tidak memarshalnya lintas proses, jadi
             * hasilnya dilaporkan apa adanya (0 = tidak bisa) dan
             * suite memakai urutan baris terlihat + tinggi baris. */
            RECT r;
            memset(&r, 0, sizeof r);
            memcpy(&r, &it, sizeof it);
            LRESULT ana = kirim(h, TVM_GETITEMRECT, TRUE, (LPARAM)&r);
            WCHAR teks[512];
            TVITEMW item;
            memset(&item, 0, sizeof item);
            teks[0] = 0;
            item.mask = TVIF_TEXT | TVIF_HANDLE;
            item.hItem = it;
            item.pszText = teks;
            item.cchTextMax = 512;
            LRESULT ana_teks = kirim(h, TVM_GETITEMW, 0, (LPARAM)&item);
            printf("baris\t%d\t%llu\t%lld\t%ld,%ld,%ld,%ld\t%lld\t", nomer,
                   (unsigned long long)(UINT_PTR)it, (long long)ana,
                   r.left, r.top, r.right, r.bottom, (long long)ana_teks);
            cetak_teks(teks);
            putchar('\n');
            it = (HTREEITEM)kirim(h, TVM_GETNEXTITEM, TVGN_NEXTVISIBLE,
                                  (LPARAM)it);
            nomer++;
        }
        return 0;
    }
    if (!strcmp(argv[1], "fokus")) {
        DWORD tujuan = GetWindowThreadProcessId(h, NULL);
        AttachThreadInput(GetCurrentThreadId(), tujuan, TRUE);
        SetForegroundWindow(GetAncestor(h, GA_ROOT));
        SetFocus(h);
        AttachThreadInput(GetCurrentThreadId(), tujuan, FALSE);
        return 0;
    }
    if (!strcmp(argv[1], "pilihan")) {
        LRESULT r = kirim(h, EM_GETSEL, 0, 0);
        printf("%d %d\n", (int)LOWORD(r), (int)HIWORD(r));
        return 0;
    }
    return 2;
}
