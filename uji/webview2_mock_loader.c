/* webview2_mock_loader.c — MOCK KANGGO UJI WAE, DUDU WebView2.
 *
 * DLL test double mawa loro ekspor sing padha karo WebView2Loader.dll
 * resmi lan obyek COM palsu (environment/controller/webview/settings/
 * args) sing nyathet saben panggilan menyang mock-cathetan.txt ing
 * wadhah kerja. Tujuane siji: mbuktekake jalur runtime Jowo dhewe —
 * slot vtable, QueryInterface handler, cacah rujukan, antrean
 * navigasi, settings aman, bounds, toolbar, popup, lan pembersihan —
 * ing Wine tanpa Runtime. Ora ana mesin browser ing kene, ora ana
 * situs sing dibukak, lan asile ORA oleh diwaca minangka bukti
 * WebView2 utawa PC Windows sungguhan. Berkas iki ora tau melu paket
 * rilis lan ora tau ngganti loader resmi ing pustaka/.
 *
 * Cara saka JOWO_WEBVIEW2_MOCK_CARA: lancar (gawan, skenario kebak),
 * cendhak (siji navigasi banjur tutup), pratinjau (undhakan beta),
 * gagal_environment, gagal_controller, trapan (mode trapan
 * v0.18.0: izin DENY, intercept aset fail-closed, jembatan
 * prentah/kadadeyan, navigasi njaba dibatalake, popup ditolak;
 * tetep MOCK, dudu Runtime lan dudu bukti PC/Winlator).
 *
 * Slot lan IID ing kene saka WebView2.idl resmi sing padha karo
 * native/webview2_windows.rs; yen kalorone drift bebarengan uji iki
 * ora nyekel, mula uji/webview2_e2e.py uga mriksa dhaptar slot IDL
 * kanthi statis.
 */
#include <windows.h>
#include <objbase.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <wchar.h>

typedef struct Obyek {
    void **vtbl;
    long refs;
    const char *jeneng;
    WCHAR *uri;
    int a;
    int b;
    /* Trapan: teks (cara/metode, pesen, sebab), sirah wangsulan,
     * lan awak wangsulan aset saka IStream. */
    WCHAR *teks;
    WCHAR *sirah;
    char *awak;
    long dawa_awak;
    void *panjaluk;
} Obyek;

static HWND jendela_mock = NULL;
static HWND induk = NULL;
static Obyek *obyek_env = NULL, *obyek_controller = NULL, *obyek_webview = NULL;
static void *handler_env = NULL, *handler_controller = NULL;
static void *handler_kadadeyan[8];
static void *handler_trapan[3];
static void *handler_skrip = NULL;
static WCHAR url_saiki[1024] = L"";
static WCHAR url_antre[1024] = L"";
static int langkah = 0;
static int bisa_bali = 0, bisa_maju = 0;
static HRESULT hr_env = S_OK, hr_controller = S_OK;

#define PESEN_ENV       (WM_APP + 101)
#define PESEN_CONTROLLER (WM_APP + 102)
#define PESEN_NAVIGASI  (WM_APP + 103)
#define PESEN_LANGKAH   (WM_APP + 104)
#define PESEN_MOMOT_WAE (WM_APP + 105)
#define PESEN_MANDHEG   (WM_APP + 106)
#define PESEN_DIMANDHEGAKE (WM_APP + 107)
#define PESEN_PROSES    (WM_APP + 108)
#define PESEN_TUTUP     (WM_APP + 109)
#define PESEN_SKRIP     (WM_APP + 110)
#define PESEN_TRAPAN    (WM_APP + 111)

static const char *cara(void) {
    const char *c = getenv("JOWO_WEBVIEW2_MOCK_CARA");
    return c && *c ? c : "lancar";
}

static void cathet(const char *wangun, ...) {
    FILE *f = fopen("mock-cathetan.txt", "a");
    if (!f) return;
    va_list ap;
    va_start(ap, wangun);
    vfprintf(f, wangun, ap);
    va_end(ap);
    fputc('\n', f);
    fclose(f);
}

static char *utf8(const WCHAR *w) {
    static char papan[4096];
    if (!w) return "(null)";
    WideCharToMultiByte(CP_UTF8, 0, w, -1, papan, sizeof(papan), NULL, NULL);
    return papan;
}

static LPWSTR salin_com(const WCHAR *w) {
    size_t n = (wcslen(w) + 1) * sizeof(WCHAR);
    LPWSTR p = (LPWSTR)CoTaskMemAlloc(n);
    if (p) memcpy(p, w, n);
    return p;
}

/* ---- IUnknown obyek palsu ------------------------------------------ */

static HRESULT WINAPI obyek_query(void *iki, const GUID *iid, void **weton) {
    static const GUID iid_unknown =
        {0, 0, 0, {0xc0, 0, 0, 0, 0, 0, 0, 0x46}};
    if (!weton) return E_POINTER;
    if (iid && memcmp(iid, &iid_unknown, sizeof(GUID)) == 0) {
        *weton = iki;
        ((Obyek *)iki)->refs++;
        return S_OK;
    }
    *weton = NULL;
    return E_NOINTERFACE;
}
static ULONG WINAPI obyek_tambah(void *iki) {
    Obyek *o = (Obyek *)iki;
    o->refs++;
    cathet("rujukan %s tambah=%ld", o->jeneng, o->refs);
    return (ULONG)o->refs;
}
static ULONG WINAPI obyek_bebas(void *iki) {
    Obyek *o = (Obyek *)iki;
    o->refs--;
    cathet("rujukan %s bebas=%ld", o->jeneng, o->refs);
    if (o->refs <= 0) {
        free(o->uri);
        free(o->teks);
        free(o->sirah);
        free(o->awak);
        free(o);
        return 0;
    }
    return (ULONG)o->refs;
}

static Obyek *gawe_obyek(void **vtbl, const char *jeneng) {
    Obyek *o = (Obyek *)calloc(1, sizeof(Obyek));
    o->vtbl = vtbl;
    o->refs = 1;
    o->jeneng = jeneng;
    return o;
}

/* Priksa QueryInterface handler runtime: IUnknown lan IID-e dhewe
 * kudu S_OK, IID asing kudu E_NOINTERFACE. Rujukan QI dibebasake
 * maneh ing kene. */
static void priksa_qi(const char *jeneng, void *handler, const GUID *dhewe) {
    static const GUID iid_unknown =
        {0, 0, 0, {0xc0, 0, 0, 0, 0, 0, 0, 0x46}};
    static const GUID iid_asing =
        {0x12345678, 0x1234, 0x1234, {0x12, 0x34, 0x56, 0x78, 0x9a, 0xbc, 0xde, 0xf0}};
    void **vtbl = *(void ***)handler;
    HRESULT (WINAPI *query)(void *, const GUID *, void **) =
        (HRESULT (WINAPI *)(void *, const GUID *, void **))vtbl[0];
    ULONG (WINAPI *bebas)(void *) = (ULONG (WINAPI *)(void *))vtbl[2];
    void *weton = NULL;
    HRESULT a = query(handler, &iid_unknown, &weton);
    if (weton) bebas(weton);
    weton = NULL;
    HRESULT b = query(handler, dhewe, &weton);
    if (weton) bebas(weton);
    weton = (void *)1;
    HRESULT c = query(handler, &iid_asing, &weton);
    cathet("qi %s unknown=%08lX dhewe=%08lX asing=%08lX weton_asing=%s",
           jeneng, (unsigned long)a, (unsigned long)b, (unsigned long)c,
           weton ? "ana" : "null");
}

static void tambah_handler(void *handler) {
    void **vtbl = *(void ***)handler;
    ((ULONG (WINAPI *)(void *))vtbl[1])(handler);
}
static void bebas_handler(void *handler) {
    if (!handler) return;
    void **vtbl = *(void ***)handler;
    ((ULONG (WINAPI *)(void *))vtbl[2])(handler);
}
static void invoke_kadadeyan(int i, void *args) {
    void *h = handler_kadadeyan[i];
    if (!h) return;
    void **vtbl = *(void ***)h;
    ((HRESULT (WINAPI *)(void *, void *, void *))vtbl[3])(h, obyek_webview, args);
}

/* IID handler saka IDL, urut handler_kadadeyan runtime. */
static const GUID iid_handler_env =
    {0x4e8a3389, 0xc9d8, 0x4bd2, {0xb6, 0xb5, 0x12, 0x4f, 0xee, 0x6c, 0xc1, 0x4d}};
static const GUID iid_handler_controller =
    {0x6c4819f3, 0xc9b7, 0x4260, {0x81, 0x27, 0xc9, 0xf5, 0xbd, 0xe7, 0xf6, 0x8c}};
static const GUID iid_kadadeyan[8] = {
    {0x9adbe429, 0xf36d, 0x432b, {0x9d, 0xdc, 0xf8, 0x88, 0x1f, 0xbd, 0x76, 0xe3}},
    {0xd33a35bf, 0x1c49, 0x4f98, {0x93, 0xab, 0x00, 0x6e, 0x05, 0x33, 0xfe, 0x1c}},
    {0x3c067f9f, 0x5388, 0x4772, {0x8b, 0x48, 0x79, 0xf7, 0xef, 0x1a, 0xb3, 0x7c}},
    {0xc79a420c, 0xefd9, 0x4058, {0x92, 0x95, 0x3e, 0x8b, 0x4b, 0xca, 0xb6, 0x45}},
    {0xf5f2b923, 0x953e, 0x4042, {0x9f, 0x95, 0xf3, 0xa1, 0x18, 0xe1, 0xaf, 0xd4}},
    {0xd4c185fe, 0xc81c, 0x4989, {0x97, 0xaf, 0x2d, 0x3f, 0xa7, 0xab, 0x56, 0x51}},
    {0x79e0aea4, 0x990b, 0x42d9, {0xaa, 0x1d, 0x0f, 0xcc, 0x2e, 0x5b, 0xc7, 0xf1}},
    {0x5c19e9e0, 0x092f, 0x486b, {0xaf, 0xfa, 0xca, 0x82, 0x31, 0x91, 0x30, 0x39}},
};
static const GUID iid_trapan[3] = {
    {0x15e1c6a3, 0xc72a, 0x4df3, {0x91, 0xd7, 0xd0, 0x97, 0xfb, 0xec, 0x6b, 0xfd}},
    {0x57213f19, 0x00e6, 0x49fa, {0x8e, 0x07, 0x89, 0x8e, 0xa0, 0x1e, 0xcb, 0xd2}},
    {0xab00b74c, 0x15f1, 0x4646, {0x80, 0xe8, 0xe7, 0x63, 0x41, 0xd2, 0x5d, 0x71}},
};
static const char *jeneng_trapan[3] = {
    "PermissionRequested", "WebMessageReceived", "WebResourceRequested",
};
static const GUID iid_skrip =
    {0xb99369f3, 0x9b11, 0x47b5, {0xbc, 0x6f, 0x8e, 0x78, 0x95, 0xfc, 0xea, 0x17}};
static void invoke_trapan(int i, void *args) {
    void *h = handler_trapan[i];
    if (!h) return;
    void **vtbl = *(void ***)h;
    ((HRESULT (WINAPI *)(void *, void *, void *))vtbl[3])(h, obyek_webview, args);
}
static const char *jeneng_kadadeyan[8] = {
    "NavigationStarting", "NavigationCompleted", "SourceChanged",
    "HistoryChanged", "DocumentTitleChanged", "NewWindowRequested",
    "ProcessFailed", "WindowCloseRequested",
};

/* ---- Args kadadeyan ------------------------------------------------- */

static HRESULT WINAPI args_get_uri(void *iki, LPWSTR *weton) {
    *weton = salin_com(((Obyek *)iki)->uri ? ((Obyek *)iki)->uri : L"");
    return S_OK;
}
static HRESULT WINAPI args_get_a(void *iki, int *weton) {
    *weton = ((Obyek *)iki)->a;
    return S_OK;
}
static HRESULT WINAPI args_get_b(void *iki, int *weton) {
    *weton = ((Obyek *)iki)->b;
    return S_OK;
}
static HRESULT WINAPI args_put_handled(void *iki, int nilai) {
    ((Obyek *)iki)->b = nilai;
    cathet("popup handled=%d", nilai);
    return S_OK;
}
static HRESULT WINAPI args_put_cancel(void *iki, int nilai) {
    ((Obyek *)iki)->b = nilai;
    cathet("navigasi cancel=%d", nilai);
    return S_OK;
}
static HRESULT WINAPI args_put_state(void *iki, int nilai) {
    ((Obyek *)iki)->b = nilai;
    cathet("izin state=%d", nilai);
    return S_OK;
}
static HRESULT WINAPI args_get_teks(void *iki, LPWSTR *weton) {
    *weton = salin_com(((Obyek *)iki)->teks ? ((Obyek *)iki)->teks : L"");
    return S_OK;
}
static HRESULT WINAPI args_get_request(void *iki, void **weton) {
    Obyek *o = (Obyek *)iki;
    Obyek *panjaluk = (Obyek *)o->panjaluk;
    if (panjaluk) panjaluk->refs++;
    *weton = panjaluk;
    return S_OK;
}
static HRESULT WINAPI args_put_response(void *iki, void *wangsulan) {
    (void)iki;
    Obyek *w = (Obyek *)wangsulan;
    if (!w) {
        cathet("wangsulan null");
        return S_OK;
    }
    cathet("wangsulan status=%d dawa=%ld", w->a, w->dawa_awak);
    cathet("wangsulan sebab=%s", utf8(w->teks));
    cathet("wangsulan sirah=%s", utf8(w->sirah));
    if (w->awak && w->dawa_awak > 0) {
        char papan[256];
        long n = w->dawa_awak < 200 ? w->dawa_awak : 200;
        memcpy(papan, w->awak, (size_t)n);
        papan[n] = 0;
        cathet("wangsulan awak=%s", papan);
    }
    return S_OK;
}

#define VTBL_WIWIT obyek_query, obyek_tambah, obyek_bebas
static void *vtbl_args_momot[10] = {
    VTBL_WIWIT, [3] = args_get_uri, [8] = args_put_cancel};
static void *vtbl_args_izin[8] = {VTBL_WIWIT, [7] = args_put_state};
static void *vtbl_args_pesen[6] = {
    VTBL_WIWIT, [3] = args_get_uri, [5] = args_get_teks};
static void *vtbl_args_aset[6] = {
    VTBL_WIWIT, [3] = args_get_request, [5] = args_put_response};
static void *vtbl_panjaluk[6] = {
    VTBL_WIWIT, [3] = args_get_uri, [5] = args_get_teks};
static void *vtbl_args_rampung[6] = {VTBL_WIWIT, [3] = args_get_a, [4] = args_get_b};
static void *vtbl_args_alamat[4] = {VTBL_WIWIT, [3] = args_get_a};
static void *vtbl_args_jendela_anyar[11] = {
    VTBL_WIWIT, [3] = args_get_uri, [6] = args_put_handled, [8] = args_get_a};
static void *vtbl_args_proses[4] = {VTBL_WIWIT, [3] = args_get_a};

static Obyek *gawe_args(void **vtbl, const char *jeneng, const WCHAR *uri,
                        int a, int b) {
    Obyek *o = gawe_obyek(vtbl, jeneng);
    if (uri) o->uri = _wcsdup(uri);
    o->a = a;
    o->b = b;
    return o;
}
static Obyek *gawe_args_teks(void **vtbl, const char *jeneng,
                             const WCHAR *uri, const WCHAR *teks) {
    Obyek *o = gawe_args(vtbl, jeneng, uri, 0, 0);
    if (teks) o->teks = _wcsdup(teks);
    return o;
}
static void kirim_args(int i, Obyek *args) {
    invoke_kadadeyan(i, args);
    obyek_bebas(args);
}

/* ---- Settings, webview, controller, environment --------------------- */

static HRESULT WINAPI settings_web_message(void *iki, int nilai) {
    (void)iki;
    cathet("settings IsWebMessageEnabled=%d", nilai);
    return S_OK;
}
static HRESULT WINAPI settings_host_objects(void *iki, int nilai) {
    (void)iki;
    cathet("settings AreHostObjectsAllowed=%d", nilai);
    return S_OK;
}
static void *vtbl_settings[21] = {
    VTBL_WIWIT, [6] = settings_web_message, [16] = settings_host_objects};

static HRESULT WINAPI webview_settings(void *iki, void **weton) {
    (void)iki;
    *weton = gawe_obyek(vtbl_settings, "settings");
    cathet("webview get_Settings");
    return S_OK;
}
static HRESULT WINAPI webview_source(void *iki, LPWSTR *weton) {
    (void)iki;
    *weton = salin_com(url_saiki);
    return S_OK;
}
static HRESULT WINAPI webview_judhul(void *iki, LPWSTR *weton) {
    (void)iki;
    WCHAR papan[1200];
    _snwprintf(papan, 1200, L"Judhul %s", url_saiki);
    *weton = salin_com(papan);
    return S_OK;
}
static HRESULT WINAPI webview_navigate(void *iki, const WCHAR *uri) {
    (void)iki;
    cathet("webview Navigate %s", utf8(uri));
    wcsncpy(url_antre, uri, 1023);
    if (strcmp(cara(), "trapan") == 0) {
        PostMessageW(jendela_mock, PESEN_TRAPAN, 0, 0);
        return S_OK;
    }
    PostMessageW(jendela_mock,
                 wcsstr(uri, L"/mandheg") ? PESEN_MOMOT_WAE : PESEN_NAVIGASI,
                 0, 0);
    return S_OK;
}
static HRESULT WINAPI webview_navigate_html(void *iki, const WCHAR *html) {
    (void)iki;
    cathet("webview NavigateToString %s", utf8(html));
    wcscpy(url_antre, L"about:blank");
    PostMessageW(jendela_mock, PESEN_NAVIGASI, 0, 0);
    return S_OK;
}
static HRESULT WINAPI webview_reload(void *iki) {
    (void)iki;
    cathet("webview Reload");
    wcscpy(url_antre, url_saiki);
    PostMessageW(jendela_mock, PESEN_NAVIGASI, 0, 0);
    return S_OK;
}
static HRESULT WINAPI webview_stop(void *iki) {
    (void)iki;
    cathet("webview Stop");
    PostMessageW(jendela_mock, PESEN_DIMANDHEGAKE, 0, 0);
    return S_OK;
}
static HRESULT WINAPI webview_bali(void *iki) {
    (void)iki;
    cathet("webview GoBack");
    wcscpy(url_antre, L"http://localhost:8080/toolbar");
    bisa_maju = 1;
    PostMessageW(jendela_mock, PESEN_NAVIGASI, 0, 0);
    return S_OK;
}
static HRESULT WINAPI webview_maju(void *iki) {
    (void)iki;
    cathet("webview GoForward");
    wcscpy(url_antre, L"https://example.org/popup");
    bisa_maju = 0;
    PostMessageW(jendela_mock, PESEN_NAVIGASI, 0, 0);
    return S_OK;
}
static HRESULT WINAPI webview_bisa_bali(void *iki, int *weton) {
    (void)iki; *weton = bisa_bali; return S_OK;
}
static HRESULT WINAPI webview_bisa_maju(void *iki, int *weton) {
    (void)iki; *weton = bisa_maju; return S_OK;
}

static HRESULT dhaftar_trapan(int i, void *handler, long long *token) {
    priksa_qi(jeneng_trapan[i], handler, &iid_trapan[i]);
    tambah_handler(handler);
    handler_trapan[i] = handler;
    *token = 2000 + i;
    cathet("kadadeyan add_%s tandha=%lld", jeneng_trapan[i], *token);
    return S_OK;
}
static HRESULT copot_trapan(int i, long long token) {
    cathet("kadadeyan remove_%s tandha=%lld", jeneng_trapan[i], token);
    bebas_handler(handler_trapan[i]);
    handler_trapan[i] = NULL;
    return S_OK;
}
#define KADADEYAN_TRAPAN(N, I) \
    static HRESULT WINAPI tambah_##N(void *iki, void *h, long long *t) \
        { (void)iki; return dhaftar_trapan(I, h, t); } \
    static HRESULT WINAPI copot_##N(void *iki, long long t) \
        { (void)iki; return copot_trapan(I, t); }
KADADEYAN_TRAPAN(izin, 0)
KADADEYAN_TRAPAN(pesen, 1)
KADADEYAN_TRAPAN(aset, 2)

static HRESULT WINAPI webview_tambah_skrip(void *iki, const WCHAR *skrip,
                                           void *handler) {
    (void)iki;
    cathet("webview AddScript origin=%d timbali=%d rungokake=%d",
           wcsstr(skrip, L"https://trapan.invalid") != NULL,
           wcsstr(skrip, L"timbali") != NULL,
           wcsstr(skrip, L"rungokake") != NULL);
    priksa_qi("AddScriptCompleted", handler, &iid_skrip);
    tambah_handler(handler);
    handler_skrip = handler;
    PostMessageW(jendela_mock, PESEN_SKRIP, 0, 0);
    return S_OK;
}
static HRESULT WINAPI webview_copot_skrip(void *iki, const WCHAR *id) {
    (void)iki;
    cathet("webview RemoveScript id=%s", utf8(id));
    return S_OK;
}
static HRESULT WINAPI webview_post_pesen(void *iki, const WCHAR *json) {
    (void)iki;
    cathet("webview PostWebMessageAsJson %s", utf8(json));
    return S_OK;
}
static HRESULT WINAPI webview_filter_aset(void *iki, const WCHAR *filter,
                                          int konteks) {
    (void)iki;
    cathet("webview AddWebResourceRequestedFilter %s konteks=%d",
           utf8(filter), konteks);
    return S_OK;
}

static HRESULT dhaftar(int i, void *handler, long long *token) {
    priksa_qi(jeneng_kadadeyan[i], handler, &iid_kadadeyan[i]);
    tambah_handler(handler);
    handler_kadadeyan[i] = handler;
    *token = 1000 + i;
    cathet("kadadeyan add_%s tandha=%lld", jeneng_kadadeyan[i], *token);
    return S_OK;
}
static HRESULT copot(int i, long long token) {
    cathet("kadadeyan remove_%s tandha=%lld", jeneng_kadadeyan[i], token);
    bebas_handler(handler_kadadeyan[i]);
    handler_kadadeyan[i] = NULL;
    return S_OK;
}
#define KADADEYAN(N, I) \
    static HRESULT WINAPI tambah_##N(void *iki, void *h, long long *t) \
        { (void)iki; return dhaftar(I, h, t); } \
    static HRESULT WINAPI copot_##N(void *iki, long long t) \
        { (void)iki; return copot(I, t); }
KADADEYAN(momot, 0)
KADADEYAN(rampung, 1)
KADADEYAN(alamat, 2)
KADADEYAN(sajarah, 3)
KADADEYAN(judhul, 4)
KADADEYAN(jendela_anyar, 5)
KADADEYAN(proses, 6)
KADADEYAN(tutup, 7)

static void *vtbl_webview[61] = {
    VTBL_WIWIT,
    [3] = webview_settings, [4] = webview_source,
    [5] = webview_navigate, [6] = webview_navigate_html,
    [7] = tambah_momot, [8] = copot_momot,
    [11] = tambah_alamat, [12] = copot_alamat,
    [13] = tambah_sajarah, [14] = copot_sajarah,
    [15] = tambah_rampung, [16] = copot_rampung,
    [23] = tambah_izin, [24] = copot_izin,
    [25] = tambah_proses, [26] = copot_proses,
    [27] = webview_tambah_skrip, [28] = webview_copot_skrip,
    [31] = webview_reload,
    [32] = webview_post_pesen,
    [34] = tambah_pesen, [35] = copot_pesen,
    [38] = webview_bisa_bali, [39] = webview_bisa_maju,
    [40] = webview_bali, [41] = webview_maju, [43] = webview_stop,
    [44] = tambah_jendela_anyar, [45] = copot_jendela_anyar,
    [46] = tambah_judhul, [47] = copot_judhul,
    [48] = webview_judhul,
    [55] = tambah_aset, [56] = copot_aset,
    [57] = webview_filter_aset,
    [59] = tambah_tutup, [60] = copot_tutup,
};

static HRESULT WINAPI controller_katon(void *iki, int nilai) {
    (void)iki;
    cathet("controller put_IsVisible=%d", nilai);
    return S_OK;
}
static HRESULT WINAPI controller_bounds(void *iki, RECT r) {
    (void)iki;
    cathet("controller put_Bounds %ld,%ld,%ld,%ld",
           r.left, r.top, r.right, r.bottom);
    return S_OK;
}
static HRESULT WINAPI controller_fokus(void *iki, int sebab) {
    (void)iki;
    cathet("controller MoveFocus=%d", sebab);
    return S_OK;
}
static HRESULT WINAPI controller_pindhah(void *iki) {
    (void)iki;
    cathet("controller NotifyParentWindowPositionChanged");
    return S_OK;
}
static HRESULT WINAPI controller_tutup(void *iki) {
    (void)iki;
    cathet("controller Close");
    return S_OK;
}
static HRESULT WINAPI controller_core(void *iki, void **weton) {
    (void)iki;
    if (!obyek_webview) obyek_webview = gawe_obyek(vtbl_webview, "webview");
    else obyek_tambah(obyek_webview);
    *weton = obyek_webview;
    cathet("controller get_CoreWebView2");
    return S_OK;
}
static void *vtbl_controller[26] = {
    VTBL_WIWIT, [4] = controller_katon, [6] = controller_bounds,
    [12] = controller_fokus, [23] = controller_pindhah,
    [24] = controller_tutup, [25] = controller_core,
};

static HRESULT WINAPI env_controller(void *iki, HWND wong_tuwa, void *handler) {
    (void)iki;
    induk = wong_tuwa;
    priksa_qi("controller", handler, &iid_handler_controller);
    tambah_handler(handler);
    handler_controller = handler;
    hr_controller = strcmp(cara(), "gagal_controller") == 0 ? E_FAIL : S_OK;
    cathet("environment CreateCoreWebView2Controller induk=%s",
           induk ? "ana" : "null");
    PostMessageW(jendela_mock, PESEN_CONTROLLER, 0, 0);
    return S_OK;
}
static HRESULT WINAPI env_undhakan(void *iki, LPWSTR *weton) {
    (void)iki;
    *weton = salin_com(L"999.0.0.0 (mock uji)");
    return S_OK;
}
static HRESULT WINAPI env_wangsulan_aset(void *iki, void *stream,
                                         int status, const WCHAR *sebab,
                                         const WCHAR *sirah, void **weton) {
    (void)iki;
    Obyek *w = gawe_obyek(vtbl_args_izin, "wangsulan-aset");
    w->a = status;
    if (sebab) w->teks = _wcsdup(sebab);
    if (sirah) w->sirah = _wcsdup(sirah);
    if (stream) {
        /* IStream::Read slot 3. */
        void **vtbl = *(void ***)stream;
        HRESULT (WINAPI *maca)(void *, void *, unsigned long,
                               unsigned long *) =
            (HRESULT (WINAPI *)(void *, void *, unsigned long,
                                unsigned long *))vtbl[3];
        size_t papan = 65536, isi = 0;
        w->awak = (char *)malloc(papan);
        for (;;) {
            unsigned long diwaca = 0;
            if (isi + 8192 > papan) {
                papan *= 2;
                w->awak = (char *)realloc(w->awak, papan);
            }
            HRESULT hr = maca(stream, w->awak + isi, 8192, &diwaca);
            if (hr != S_OK || diwaca == 0) break;
            isi += diwaca;
        }
        w->dawa_awak = (long)isi;
    }
    cathet("environment CreateWebResourceResponse status=%d dawa=%ld",
           status, w->dawa_awak);
    *weton = w;
    return S_OK;
}
static void *vtbl_env[8] = {
    VTBL_WIWIT, [3] = env_controller, [4] = env_wangsulan_aset,
    [5] = env_undhakan};

/* ---- Toolbar jendela runtime ---------------------------------------- */

typedef struct { const WCHAR *kelas; const WCHAR *teks; HWND ketemu; } Golekan;
static BOOL CALLBACK golek_anak(HWND h, LPARAM p) {
    Golekan *g = (Golekan *)p;
    WCHAR kelas[64] = L"", teks[256] = L"";
    GetClassNameW(h, kelas, 64);
    GetWindowTextW(h, teks, 256);
    if (_wcsicmp(kelas, g->kelas) == 0 && (!g->teks || wcscmp(teks, g->teks) == 0)) {
        g->ketemu = h;
        return FALSE;
    }
    return TRUE;
}
static HWND kontrol(const WCHAR *kelas, const WCHAR *teks) {
    Golekan g = {kelas, teks, NULL};
    EnumChildWindows(induk, golek_anak, (LPARAM)&g);
    return g.ketemu;
}
static void klik(const WCHAR *teks) {
    HWND h = kontrol(L"BUTTON", teks);
    cathet("toolbar klik %s ketemu=%d urip=%d", utf8(teks), h != NULL,
           h ? IsWindowEnabled(h) : 0);
    if (h) SendMessageW(h, BM_CLICK, 0, 0);
}
static void isi_alamat(const WCHAR *teks) {
    HWND h = kontrol(L"EDIT", NULL);
    cathet("toolbar isi alamat %s ketemu=%d urip=%d", utf8(teks), h != NULL,
           h ? IsWindowEnabled(h) : 0);
    if (h) {
        SetWindowTextW(h, teks);
        SetFocus(h);
    }
}

/* ---- Skenario async ing putaran pesen runtime ------------------------ */

static void kadadeyan_navigasi(void) {
    wcscpy(url_saiki, url_antre);
    if (langkah > 0) bisa_bali = 1;
    kirim_args(0, gawe_args(vtbl_args_momot, "args-momot", url_saiki, 0, 0));
    kirim_args(2, gawe_args(vtbl_args_alamat, "args-alamat", NULL, 1, 0));
    invoke_kadadeyan(3, NULL);
    invoke_kadadeyan(4, NULL);
    kirim_args(1, gawe_args(vtbl_args_rampung, "args-rampung", NULL, 1, 0));
    langkah++;
    PostMessageW(jendela_mock, PESEN_LANGKAH, 0, 0);
}

static void langkah_sabanjure(void) {
    if (strcmp(cara(), "cendhak") == 0) {
        PostMessageW(jendela_mock, PESEN_TUTUP, 0, 0);
        return;
    }
    switch (langkah) {
    case 1: /* pindhah + owahi ukuran, banjur kolom alamat tanpa
             * skema + Enter saka EDIT */
        cathet("mock pindhah lan owahi ukuran jendela");
        SetWindowPos(induk, NULL, 30, 30, 1000, 700, SWP_NOZORDER);
        isi_alamat(L"localhost:8080/toolbar");
        PostMessageW(kontrol(L"EDIT", NULL), WM_KEYDOWN, VK_RETURN, 0);
        break;
    case 2:
        klik(L"Momot maneh");
        break;
    case 3: /* popup gestur pangguna http/https */
        kirim_args(5, gawe_args(vtbl_args_jendela_anyar, "args-popup",
                                L"https://example.org/popup", 1, 0));
        break;
    case 4: /* popup tanpa gestur kudu diblokir, banjur Bali */
        kirim_args(5, gawe_args(vtbl_args_jendela_anyar, "args-popup",
                                L"https://jahat.example/", 0, 0));
        klik(L"Bali");
        break;
    case 5:
        klik(L"Maju");
        break;
    case 6: /* tombol Bukak, navigasi sing ora rampung dhewe */
        isi_alamat(L"example.com/mandheg");
        klik(L"Bukak");
        break;
    default:
        PostMessageW(jendela_mock, PESEN_TUTUP, 0, 0);
        break;
    }
}

/* Skenario trapan (MOCK): navigasi index, intercept aset,
 * jembatan prentah, izin, popup, navigasi njaba, banjur tutup. */
static int langkah_trapan = 0;
static void panjaluk_aset(const WCHAR *uri, const WCHAR *cara_http) {
    Obyek *panjaluk = gawe_args_teks(vtbl_panjaluk, "panjaluk", uri, cara_http);
    Obyek *args = gawe_args(vtbl_args_aset, "args-aset", NULL, 0, 0);
    args->panjaluk = panjaluk;
    cathet("aset panjaluk cara=%s", utf8(cara_http));
    cathet("aset panjaluk uri=%s", utf8(uri));
    invoke_trapan(2, args);
    obyek_bebas(panjaluk);
    obyek_bebas(args);
}
static void pesen_js(const WCHAR *sumber, const WCHAR *teks) {
    Obyek *args = gawe_args_teks(vtbl_args_pesen, "args-pesen", sumber, teks);
    cathet("pesen saka %s", utf8(sumber));
    invoke_trapan(1, args);
    obyek_bebas(args);
}
static void langkah_trapan_sabanjure(void) {
    switch (langkah_trapan++) {
    case 0: {
        cathet("trapan toolbar tombol=%d kolom=%d",
               kontrol(L"BUTTON", NULL) != NULL,
               kontrol(L"EDIT", NULL) != NULL);
        wcscpy(url_saiki, url_antre);
        kirim_args(0, gawe_args(vtbl_args_momot, "args-momot", url_saiki, 0, 0));
        panjaluk_aset(L"https://trapan.invalid/index.html", L"GET");
        panjaluk_aset(L"https://trapan.invalid/gaya.css", L"GET");
        panjaluk_aset(L"https://trapan.invalid/utama.js", L"HEAD");
        panjaluk_aset(L"https://trapan.invalid/../rahasia.txt", L"GET");
        panjaluk_aset(L"https://trapan.invalid/%2e%2e/rahasia.txt", L"GET");
        panjaluk_aset(L"https://trapan.invalid/.ndhelik", L"GET");
        panjaluk_aset(L"https://example.org/jahat.js", L"GET");
        panjaluk_aset(L"https://trapan.invalid/index.html", L"POST");
        panjaluk_aset(L"https://trapan.invalid/ora-ana.png", L"GET");
        kirim_args(2, gawe_args(vtbl_args_alamat, "args-alamat", NULL, 1, 0));
        kirim_args(1, gawe_args(vtbl_args_rampung, "args-rampung", NULL, 1, 0));
        break;
    }
    case 1:
        pesen_js(L"https://trapan.invalid/index.html",
                 L"{\"id\":1,\"jeneng\":\"simpen\",\"data\":{\"jeneng\":\"Budi\",\"jam\":3.5,\"upah\":25000}}");
        pesen_js(L"https://trapan.invalid/index.html",
                 L"{\"id\":2,\"jeneng\":\"ora-ana\",\"data\":null}");
        pesen_js(L"https://trapan.invalid/index.html",
                 L"{\"id\":3,\"jeneng\":\"simpen\",\"data\":{\"jeneng\":\"\",\"jam\":1,\"upah\":1}}");
        pesen_js(L"https://example.org/",
                 L"{\"id\":4,\"jeneng\":\"simpen\",\"data\":{\"jeneng\":\"Jahat\",\"jam\":1,\"upah\":1}}");
        break;
    case 2: {
        Obyek *izin = gawe_args(vtbl_args_izin, "args-izin", NULL, 0, 0);
        invoke_trapan(0, izin);
        obyek_bebas(izin);
        kirim_args(5, gawe_args(vtbl_args_jendela_anyar, "args-popup",
                                L"https://example.org/popup", 1, 0));
        kirim_args(0, gawe_args(vtbl_args_momot, "args-momot",
                                L"https://example.org/", 0, 0));
        kirim_args(0, gawe_args(vtbl_args_momot, "args-momot",
                                L"about:blank", 0, 0));
        break;
    }
    default:
        PostMessageW(jendela_mock, PESEN_TUTUP, 0, 0);
        return;
    }
    PostMessageW(jendela_mock, PESEN_TRAPAN, 0, 0);
}

static LRESULT CALLBACK proc_mock(HWND h, UINT pesen, WPARAM w, LPARAM l) {
    void **vtbl;
    switch (pesen) {
    case PESEN_ENV:
        vtbl = *(void ***)handler_env;
        ((HRESULT (WINAPI *)(void *, HRESULT, void *))vtbl[3])(
            handler_env, hr_env, hr_env == S_OK ? (void *)obyek_env : NULL);
        bebas_handler(handler_env);
        handler_env = NULL;
        return 0;
    case PESEN_CONTROLLER:
        if (hr_controller == S_OK && !obyek_controller)
            obyek_controller = gawe_obyek(vtbl_controller, "controller");
        vtbl = *(void ***)handler_controller;
        ((HRESULT (WINAPI *)(void *, HRESULT, void *))vtbl[3])(
            handler_controller, hr_controller,
            hr_controller == S_OK ? (void *)obyek_controller : NULL);
        bebas_handler(handler_controller);
        handler_controller = NULL;
        return 0;
    case PESEN_NAVIGASI:
        kadadeyan_navigasi();
        return 0;
    case PESEN_LANGKAH:
        langkah_sabanjure();
        return 0;
    case PESEN_MOMOT_WAE:
        kirim_args(0, gawe_args(vtbl_args_momot, "args-momot", url_antre, 0, 0));
        PostMessageW(jendela_mock, PESEN_MANDHEG, 0, 0);
        return 0;
    case PESEN_MANDHEG:
        klik(L"Mandheg");
        return 0;
    case PESEN_DIMANDHEGAKE:
        /* OperationCanceled = 14 */
        kirim_args(1, gawe_args(vtbl_args_rampung, "args-rampung", NULL, 0, 14));
        PostMessageW(jendela_mock, PESEN_PROSES, 0, 0);
        return 0;
    case PESEN_PROSES:
        /* GpuProcessExited = 6 */
        kirim_args(6, gawe_args(vtbl_args_proses, "args-proses", NULL, 6, 0));
        PostMessageW(jendela_mock, PESEN_TUTUP, 0, 0);
        return 0;
    case PESEN_TUTUP:
        invoke_kadadeyan(7, NULL);
        return 0;
    case PESEN_SKRIP: {
        void **vtbl = *(void ***)handler_skrip;
        ((HRESULT (WINAPI *)(void *, HRESULT, const WCHAR *))vtbl[3])(
            handler_skrip, S_OK, L"mock-skrip-1");
        bebas_handler(handler_skrip);
        handler_skrip = NULL;
        return 0;
    }
    case PESEN_TRAPAN:
        langkah_trapan_sabanjure();
        return 0;
    }
    return DefWindowProcW(h, pesen, w, l);
}

static void siyapake_jendela_mock(void) {
    if (jendela_mock) return;
    WNDCLASSW c;
    memset(&c, 0, sizeof(c));
    c.lpfnWndProc = proc_mock;
    c.hInstance = GetModuleHandleW(NULL);
    c.lpszClassName = L"JowoMockWebView2Uji";
    RegisterClassW(&c);
    jendela_mock = CreateWindowExW(0, c.lpszClassName, L"mock", 0,
                                   0, 0, 0, 0, HWND_MESSAGE, NULL,
                                   c.hInstance, NULL);
}

/* ---- Loro ekspor sing padha karo loader resmi ------------------------ */

__declspec(dllexport) HRESULT WINAPI GetAvailableCoreWebView2BrowserVersionString(
    const WCHAR *wadhah_browser, LPWSTR *weton)
{
    cathet("loader GetAvailableCoreWebView2BrowserVersionString wadhah=%s cara=%s",
           wadhah_browser ? utf8(wadhah_browser) : "(null)", cara());
    *weton = salin_com(strcmp(cara(), "pratinjau") == 0
                           ? L"999.0.0.0 beta (mock uji)"
                           : L"999.0.0.0 (mock uji)");
    return S_OK;
}

__declspec(dllexport) HRESULT WINAPI CreateCoreWebView2EnvironmentWithOptions(
    const WCHAR *wadhah_browser, const WCHAR *wadhah_data,
    void *options, void *handler)
{
    static const char *variabel[5] = {
        "WEBVIEW2_BROWSER_EXECUTABLE_FOLDER", "WEBVIEW2_USER_DATA_FOLDER",
        "WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS", "WEBVIEW2_CHANNEL_SEARCH_KIND",
        "WEBVIEW2_RELEASE_CHANNELS",
    };
    int i;
    siyapake_jendela_mock();
    cathet("loader CreateCoreWebView2EnvironmentWithOptions browser=%s data=%s options=%s",
           wadhah_browser ? utf8(wadhah_browser) : "(null)",
           wadhah_data ? utf8(wadhah_data) : "(null)",
           options ? "ana" : "(null)");
    /* GetEnvironmentVariableA, dudu getenv: cache CRT ora owah nalika
     * runtime mbusak variabel saka proses-e, dene loader resmi maca
     * sakubeng proses sing tenan. */
    for (i = 0; i < 5; i++) {
        char papan[512];
        DWORD n = GetEnvironmentVariableA(variabel[i], papan, sizeof(papan));
        cathet("sakubeng %s=%s", variabel[i], n ? papan : "(ora ana)");
    }
    priksa_qi("environment", handler, &iid_handler_env);
    tambah_handler(handler);
    handler_env = handler;
    hr_env = strcmp(cara(), "gagal_environment") == 0 ? E_FAIL : S_OK;
    if (hr_env == S_OK && !obyek_env)
        obyek_env = gawe_obyek(vtbl_env, "environment");
    PostMessageW(jendela_mock, PESEN_ENV, 0, 0);
    return S_OK;
}
