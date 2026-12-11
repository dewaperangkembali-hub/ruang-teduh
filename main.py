# -*- coding: utf-8 -*-
"""
RUANG TEDUH - Game Santai Bimbingan Konseling
Jalankan di Android: Pydroid 3 -> pip -> install pygame -> buka file ini -> tombol Play.
Semua gambar dan musik dibuat oleh kode ini (tidak perlu file tambahan).
"""
import array, datetime, json, math, os, random, wave
import pygame

W, H = 540, 960
DI_ANDROID = "ANDROID_ARGUMENT" in os.environ or "ANDROID_ROOT" in os.environ
# Di APK, simpan data di folder privat agar tidak hilang saat aplikasi diperbarui.
FOLDER = os.environ.get("ANDROID_PRIVATE") or os.path.dirname(os.path.abspath(__file__))
FILE_DATA = os.path.join(FOLDER, "data_ruang_teduh.json")
FILE_MUSIK = os.path.join(FOLDER, "musik_teduh.wav")

TINTA = (66, 56, 92)
PUTIH = (255, 255, 255)
KREM = (255, 249, 238)
PINK = (255, 168, 186)
UNGU = (178, 160, 232)
BIRU = (150, 205, 240)
HIJAU = (160, 215, 170)
KUNING = (255, 214, 120)
ORANYE = (255, 180, 130)
ABU = (205, 200, 215)

# ------------------------------------------------------------------ MUSIK
def buat_musik(path, rate=22050):
    """Menulis loop musik lembut (akor + kotak musik) ke file wav."""
    ketuk = 0.75
    akor = [(261.63, 329.63, 392.00), (220.00, 261.63, 329.63),
            (174.61, 220.00, 261.63), (196.00, 246.94, 293.66)]
    melodi = [659, 0, 784, 659, 587, 0, 523, 0, 440, 0, 523, 587,
              523, 0, 587, 0]
    n = int(rate * ketuk * 16)
    buf = [0.0] * n
    def nada(frek, mulai, lama, keras, serang, redam):
        awal = int(mulai * rate)
        for i in range(int(lama * rate)):
            t = i / rate
            env = min(1.0, t / serang) * math.exp(-t * redam)
            env *= min(1.0, (lama - t) / 0.1)
            buf[(awal + i) % n] += keras * env * math.sin(2 * math.pi * frek * t)
    for b, kord in enumerate(akor):
        for f in kord:
            nada(f / 2, b * 4 * ketuk, 4 * ketuk + 0.6, 0.11, 0.8, 0.25)
    for i, f in enumerate(melodi):
        if f:
            nada(f, i * ketuk, 2.0, 0.13, 0.01, 2.4)
            nada(f * 2, i * ketuk, 1.0, 0.025, 0.01, 4.0)
    data = array.array("h", (int(max(-1, min(1, v)) * 30000) for v in buf))
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate)
        w.writeframes(data.tobytes())

# ------------------------------------------------------------------ DATA
def muat_data():
    data = {"bintang": 0, "mood": [], "bunga": [], "musik": True}
    try:
        with open(FILE_DATA, encoding="utf-8") as f:
            data.update(json.load(f))
    except (OSError, ValueError):
        pass
    return data

def simpan_data(data):
    try:
        with open(FILE_DATA, "w", encoding="utf-8") as f:
            json.dump(data, f)
    except OSError:
        pass

# (kategori, cerita, [(pilihan, nilai, penjelasan)])  nilai 2 = paling sehat
KASUS = [
 ("Belajar", "Besok ada ujian, tapi materimu masih banyak dan kamu mulai panik.", [
   ("Begadang semalaman tanpa istirahat", 0, "Kurang tidur membuat ingatan dan fokus menurun."),
   ("Pilih materi inti, belajar 25 menit, jeda 5 menit", 2, "Teknik Pomodoro membuat tugas besar terasa lebih ringan."),
   ("Pasrah saja dan main HP", 0, "Menghindar menenangkan sebentar, tapi cemasnya kembali.")]),
 ("Belajar", "Nilai matematikamu turun, padahal kamu sudah belajar.", [
   ("Aku memang bodoh", 0, "Satu nilai bukan ukuran dirimu."),
   ("Cek bagian yang salah, lalu tanya guru atau teman", 2, "Tahu letak kesulitan adalah langkah pertama membaik."),
   ("Belajar lebih lama dengan cara yang sama", 1, "Usahanya bagus, tapi cara belajarnya perlu dicoba diubah.")]),
 ("Belajar", "Tugas menumpuk dan kamu terus menundanya.", [
   ("Tunggu sampai mood datang", 0, "Mood sering datang setelah kita mulai, bukan sebelumnya."),
   ("Kerjakan semuanya sekaligus", 1, "Semangatnya bagus, tapi mudah kewalahan."),
   ("Mulai dari satu tugas kecil selama 5 menit", 2, "Memulai kecil mematahkan kebiasaan menunda.")]),
 ("Pribadi", "Kamu merasa sedih tanpa tahu sebabnya sejak beberapa hari.", [
   ("Cerita pada orang yang dipercaya atau guru BK", 2, "Bercerita membantu mengenali perasaan. Meminta bantuan itu berani."),
   ("Pura-pura ceria terus", 0, "Perasaan yang dipendam bisa makin berat."),
   ("Menulis apa yang dirasakan", 1, "Bagus! Kalau sedihnya berlanjut, ceritakan juga pada seseorang.")]),
 ("Pribadi", "Kamu melihat unggahan teman dan merasa hidupmu biasa saja.", [
   ("Bandingkan terus sampai larut", 0, "Media sosial hanya menampilkan sebagian cerita."),
   ("Batasi layar dan ingat 3 hal baik milikmu", 2, "Syukur dan jeda layar menjaga harga diri."),
   ("Unggah sesuatu agar terlihat keren", 0, "Mengejar penilaian orang bisa melelahkan.")]),
 ("Pribadi", "Kamu sangat marah dan ingin membalas dengan kata-kata kasar.", [
   ("Langsung balas saat itu juga", 0, "Kata saat marah sering disesali."),
   ("Tarik napas, menjauh sebentar, bicara saat tenang", 2, "Jeda memberi otak waktu untuk memilih."),
   ("Diam dan memendam selamanya", 1, "Menahan diri itu baik, tapi perasaanmu tetap perlu disampaikan.")]),
 ("Sosial", "Temanmu sering diejek di kelas.", [
   ("Ikut tertawa supaya aman", 0, "Tertawa membuat perundungan terasa boleh."),
   ("Temani dia dan laporkan ke guru BK", 2, "Dukungan dan bantuan orang dewasa melindungi korban."),
   ("Diam saja, bukan urusanku", 0, "Satu orang yang peduli bisa membuat perbedaan besar.")]),
 ("Sosial", "Sahabatmu tiba-tiba menjauh.", [
   ("Sindir lewat status", 0, "Sindiran memperlebar jarak."),
   ("Tanya baik-baik: apa ada yang mengganggumu?", 2, "Komunikasi langsung dan lembut mencegah salah paham."),
   ("Beri waktu dulu tanpa bertanya", 1, "Memberi ruang boleh, asal tetap buka pintu bicara.")]),
 ("Sosial", "Teman memaksamu melakukan hal yang tidak kamu mau.", [
   ("Ikut saja daripada dijauhi", 0, "Teman baik menghargai batasanmu."),
   ("Bilang: Tidak, aku nggak mau. Lalu pergi", 2, "Berkata tidak dengan tegas disebut sikap asertif."),
   ("Cari-cari alasan", 1, "Bisa menolong sesaat. Berlatihlah menolak dengan jujur.")]),
 ("Karier", "Kamu bingung memilih jurusan atau pekerjaan.", [
   ("Ikut pilihan teman", 0, "Minat dan kemampuan tiap orang berbeda."),
   ("Kenali minat, cari info, lalu konsultasi ke BK", 2, "Keputusan baik berasal dari kenal diri dan kenal pilihan."),
   ("Putuskan nanti saja", 1, "Tidak harus buru-buru, tapi mulailah mencari info.")]),
 ("Karier", "Orang tuamu ingin jurusan A, kamu ingin jurusan B.", [
   ("Diam-diam memilih sendiri", 0, "Menyembunyikan keputusan bisa merusak kepercayaan."),
   ("Siapkan info dan alasan, lalu diskusi baik-baik", 2, "Data dan sikap tenang membantu mencari jalan tengah."),
   ("Menurut saja walau tertekan", 1, "Hormat itu baik, tapi suaramu juga penting.")]),
 ("Karier", "Kamu gagal dalam seleksi yang sangat kamu inginkan.", [
   ("Berhenti mencoba selamanya", 0, "Satu pintu tertutup bukan akhir jalan."),
   ("Terima kecewanya, evaluasi, susun rencana baru", 2, "Inilah resiliensi: jatuh, istirahat, bangkit."),
   ("Menyalahkan orang lain", 0, "Sulit belajar kalau semua salah di luar diri.")]),
]

MOODS = [("Senang", KUNING, 5), ("Tenang", HIJAU, 4), ("Biasa", BIRU, 3),
         ("Cemas", ORANYE, 2), ("Marah", PINK, 2), ("Sedih", UNGU, 1)]
SARAN = {
 "Senang": ("Asyik! Simpan rasa senangmu di Taman Syukur.", "syukur"),
 "Tenang": ("Bagus. Yuk latih bijak lewat Kartu Kasus.", "kasus"),
 "Biasa": ("Hari biasa juga berharga. Coba tanam satu syukur.", "syukur"),
 "Cemas": ("Pelan-pelan ya. Kita atur napas bersama.", "napas"),
 "Marah": ("Marah itu wajar. Lepaskan lewat Gelembung Beban.", "gelembung"),
 "Sedih": ("Aku temani. Coba kembali ke saat ini dulu.", "grounding"),
}
SYUKUR = ["Keluarga", "Teman baik", "Badan sehat", "Makanan enak", "Tidur nyenyak",
          "Guru yang sabar", "Bisa belajar", "Musik", "Udara segar",
          "Aku sudah berusaha", "Hewan lucu", "Hari yang baru"]
BEBAN = [("PR numpuk", "Cicil satu-satu"), ("Takut gagal", "Gagal = belajar"),
         ("Overthinking", "Fokus saat ini"), ("Minder", "Kamu unik"),
         ("Capek", "Boleh istirahat"), ("Iri", "Jalanmu sendiri"),
         ("Kesepian", "Sapa seseorang"), ("Cemas ujian", "Siapkan sedikit"),
         ("Dimarahi", "Tenang, dengarkan"), ("Ragu", "Coba dulu")]
GROUNDING = [(5, "hal yang bisa kamu LIHAT", BIRU), (4, "hal yang bisa kamu SENTUH", HIJAU),
             (3, "suara yang bisa kamu DENGAR", KUNING), (2, "aroma yang bisa kamu CIUM", ORANYE),
             (1, "hal yang kamu SUKAI dari dirimu", PINK)]
PESAN = ["Kamu tidak harus sempurna.", "Pelan-pelan juga sampai.",
         "Perasaanmu itu penting.", "Istirahat bukan berarti kalah.",
         "Minta tolong itu berani.", "Hari ini kamu sudah berusaha."]

# ------------------------------------------------------------------ GAMBAR
_font = {}
def font(ukuran):
    if ukuran not in _font:
        _font[ukuran] = pygame.font.Font(None, ukuran)
    return _font[ukuran]

def bungkus(teks, f, lebar):
    baris, sekarang = [], ""
    for kata in teks.split():
        coba = (sekarang + " " + kata).strip()
        if f.size(coba)[0] <= lebar or not sekarang:
            sekarang = coba
        else:
            baris.append(sekarang); sekarang = kata
    return baris + [sekarang]

def tulis(s, teks, x, y, ukuran=32, warna=TINTA, lebar=480):
    """Teks rata tengah di x; y adalah tengah blok teks."""
    f = font(ukuran)
    baris = bungkus(teks, f, lebar)
    t = f.get_linesize() + 2
    atas = y - t * len(baris) / 2
    for i, b in enumerate(baris):
        g = f.render(b, True, warna)
        s.blit(g, g.get_rect(center=(x, atas + t * i + t / 2)))

def kotak(s, rect, warna, r=24):
    r_ = pygame.Rect(rect)
    pygame.draw.rect(s, (190, 170, 190), r_.move(0, 5), border_radius=r)
    pygame.draw.rect(s, warna, r_, border_radius=r)

def wajah(s, x, y, r, warna, rasa="Senang", t=0.0):
    """Maskot Momo: bulat lucu dengan ekspresi."""
    pygame.draw.circle(s, warna, (x, y), r)
    for sx in (-1, 1):
        pygame.draw.circle(s, warna, (int(x + sx * r * .65), int(y - r * .75)), int(r * .28))
        pygame.draw.circle(s, PINK, (int(x + sx * r * .62), int(y + r * .22)), int(r * .15))
        mx, my = int(x + sx * r * .35), int(y - r * .08)
        if int(t * 10) % 40 == 0:                      # berkedip
            pygame.draw.line(s, TINTA, (mx - r * .1, my), (mx + r * .1, my), max(2, r // 18))
        else:
            pygame.draw.circle(s, TINTA, (mx, my), max(3, int(r * .11)))
            pygame.draw.circle(s, PUTIH, (mx + int(r * .04), my - int(r * .04)), max(1, int(r * .04)))
        if rasa == "Marah":
            pygame.draw.line(s, TINTA, (mx - sx * r * .15, my - r * .13),
                             (mx + sx * r * .15, my - r * .30), max(2, r // 14))
    tebal = max(3, r // 14)
    mulut = pygame.Rect(int(x - r * .25), int(y + r * .12), int(r * .5), int(r * .36))
    if rasa in ("Senang", "Tenang"):
        pygame.draw.arc(s, TINTA, mulut, math.pi, 2 * math.pi, tebal)
    elif rasa in ("Sedih", "Marah"):
        pygame.draw.arc(s, TINTA, mulut.move(0, int(r * .18)), 0, math.pi, tebal)
    elif rasa == "Cemas":
        titik = [(x - r * .25 + i * r * .125, y + r * .32 + (i % 2) * r * .08) for i in range(5)]
        pygame.draw.lines(s, TINTA, False, titik, tebal)
    else:
        pygame.draw.line(s, TINTA, (x - r * .18, y + r * .3), (x + r * .18, y + r * .3), tebal)

def bunga(s, x, y, warna, r=14):
    pygame.draw.line(s, (90, 160, 100), (x, y), (x, y + r * 3), 4)
    pygame.draw.ellipse(s, (120, 190, 120), (x, y + r * 1.6, r * 1.3, r * .6))
    for i in range(6):
        a = i * math.pi / 3
        pygame.draw.circle(s, warna, (int(x + math.cos(a) * r), int(y + math.sin(a) * r)), int(r * .75))
    pygame.draw.circle(s, KUNING, (x, y), int(r * .65))

def latar(s, t):
    """Ruang BK: dinding pastel, jendela, papan, rak buku, tanaman."""
    for y in range(0, H, 6):
        p = y / H
        pygame.draw.rect(s, (int(255 - 20 * p), int(232 - 6 * p), int(225 + 20 * p)), (0, y, W, 6))
    kotak(s, (24, 74, 170, 130), PUTIH, 18)                         # jendela
    pygame.draw.rect(s, BIRU, (34, 84, 150, 110), border_radius=10)
    pygame.draw.circle(s, KUNING, (158, 108), 17)
    for i in range(2):
        cx = int(50 + (t * 8 + i * 80) % 105)
        cy = 130 + i * 35
        for dx, rr in ((0, 11), (13, 15), (27, 10)):
            pygame.draw.circle(s, PUTIH, (cx + dx - 6, cy), rr)
    pygame.draw.line(s, PUTIH, (109, 84), (109, 194), 6)
    kotak(s, (346, 78, 172, 100), (140, 190, 165), 10)              # papan BK
    tulis(s, "RUANG BK", 432, 108, 36, PUTIH)
    tulis(s, "kamu didengar", 432, 148, 25, PUTIH)
    pygame.draw.rect(s, (235, 215, 200), (0, 860, W, 100))           # lantai
    pygame.draw.rect(s, (210, 170, 140), (16, 850, 130, 12))         # rak buku
    for i, wr in enumerate((PINK, UNGU, HIJAU, KUNING, BIRU)):
        pygame.draw.rect(s, wr, (24 + i * 23, 790 + (i % 2) * 12, 19, 60 - (i % 2) * 12), border_radius=3)
    pygame.draw.polygon(s, ORANYE, [(450, 830), (505, 830), (495, 875), (460, 875)])
    for dx, dy in ((-22, -22), (0, -40), (22, -20), (-10, -12), (12, -10)):
        pygame.draw.circle(s, HIJAU, (478 + dx, 830 + dy), 18)

# ------------------------------------------------------------------ GAME
class Game:
    def __init__(self):
        self.data = muat_data()
        self.t = 0.0
        self.tombol = []
        self.suara = None
        self.jeda_musik = False
        self.layar = "beranda"
        self.pesan = random.choice(PESAN)
        self.buka("beranda")

    def siapkan_musik(self):
        try:
            if not os.path.exists(FILE_MUSIK):
                buat_musik(FILE_MUSIK)
            self.suara = pygame.mixer.Sound(FILE_MUSIK)
            self.suara.set_volume(0.6)
            if self.data["musik"]:
                self.suara.play(loops=-1)
        except (pygame.error, OSError):
            self.suara = None

    def ganti_musik(self):
        self.data["musik"] = not self.data["musik"]
        if self.suara:
            self.suara.play(loops=-1) if self.data["musik"] else self.suara.stop()
        simpan_data(self.data)

    def hadiah(self, n):
        self.data["bintang"] += n
        simpan_data(self.data)

    def buka(self, nama):
        self.layar = nama
        self.mulai = self.t
        self.selesai = False
        if nama == "kasus":
            self.soal = random.sample(KASUS, 5)
            self.no, self.skor, self.jawab = 0, 0, None
        elif nama == "gelembung":
            self.bola = []
            for i, (beban, ganti) in enumerate(random.sample(BEBAN, 8)):
                self.bola.append({"x": 90 + (i % 3) * 180, "y": 390 + (i // 3) * 160,
                                  "r": 74, "teks": beban, "ganti": ganti,
                                  "pecah": None, "fase": random.random() * 6})
        elif nama == "syukur":
            self.pilih = []
            self.opsi = random.sample(SYUKUR, 8)
        elif nama == "grounding":
            self.tahap, self.hitung = 0, 0
        elif nama == "beranda":
            self.pesan = random.choice(PESAN)

    def catat_mood(self, nama, nilai):
        hari = datetime.date.today().isoformat()
        self.data["mood"] = (self.data["mood"] + [[hari, nama, nilai]])[-60:]
        simpan_data(self.data)
        self.mood = nama
        self.buka("saran")

    # ---------- tombol ----------
    def btn(self, s, rect, teks, warna, aksi, ukuran=34):
        r = pygame.Rect(rect)
        kotak(s, r, warna)
        tulis(s, teks, r.centerx, r.centery, ukuran, TINTA, r.w - 24)
        self.tombol.append((r, aksi))

    def ke(self, nama):
        return lambda: self.buka(nama)

    def sentuh(self, pos):
        for r, aksi in reversed(self.tombol):
            if r.collidepoint(pos):
                aksi(); return
        if self.layar == "gelembung":
            for b in self.bola:
                if b["pecah"] is None and math.dist(pos, (b["x"], self.posisi(b))) <= b["r"]:
                    b["pecah"] = self.t
                    if all(x["pecah"] is not None for x in self.bola):
                        self.selesai = True
                        self.hadiah(3)
                    return

    def posisi(self, b):
        return b["y"] + math.sin(self.t * 1.3 + b["fase"]) * 10

    # ---------- layar ----------
    def gambar(self, s):
        self.tombol = []
        latar(s, self.t)
        tulis(s, "Bintang: %d" % self.data["bintang"], 270, 40, 32)
        getattr(self, "l_" + self.layar)(s)
        if self.layar != "beranda":
            self.btn(s, (170, 882, 200, 60), "Beranda", KREM, self.ke("beranda"))

    def judul(self, s, teks, sub=""):
        kotak(s, (24, 218, 492, 82), KREM)
        tulis(s, teks, 270, 244 if sub else 259, 44)
        if sub:
            tulis(s, sub, 270, 278, 25)

    def l_beranda(self, s):
        tulis(s, "Ruang", 270, 90, 52)
        tulis(s, "Teduh", 270, 132, 66)
        y = 235 + int(math.sin(self.t * 2) * 5)
        wajah(s, 270, y, 62, KREM, "Senang", self.t)
        kotak(s, (40, 318, 460, 60), PUTIH)
        tulis(s, self.pesan, 270, 348, 31, lebar=440)
        self.btn(s, (40, 400, 460, 82), "Bagaimana perasaanmu?", KUNING, self.ke("mood"), 40)
        menu = [("Napas Tenang", BIRU, "napas"), ("Gelembung Beban", PINK, "gelembung"),
                ("Kartu Kasus BK", UNGU, "kasus"), ("Taman Syukur", HIJAU, "syukur"),
                ("Tenang 5-4-3-2-1", ORANYE, "grounding"), ("Catatan Mood", KREM, "catatan")]
        for i, (nama, wr, tujuan) in enumerate(menu):
            self.btn(s, (40 + (i % 2) * 235, 502 + (i // 2) * 92, 225, 76), nama, wr, self.ke(tujuan), 31)
        self.btn(s, (40, 786, 225, 56), "Butuh Bantuan?", PUTIH, self.ke("bantuan"), 30)
        self.btn(s, (275, 786, 225, 56), "Musik: " + ("ON" if self.data["musik"] else "OFF"),
                 PUTIH, self.ganti_musik, 30)

    def l_mood(self, s):
        self.judul(s, "Cek Suasana Hati", "Pilih yang paling mirip denganmu sekarang")
        for i, (nama, wr, nilai) in enumerate(MOODS):
            x, y = 40 + (i % 2) * 235, 325 + (i // 2) * 175
            r = pygame.Rect(x, y, 225, 160)
            kotak(s, r, KREM)
            wajah(s, x + 112, y + 70, 48, wr, nama, self.t)
            tulis(s, nama, x + 112, y + 138, 34)
            self.tombol.append((r, lambda n=nama, v=nilai: self.catat_mood(n, v)))

    def l_saran(self, s):
        teks, tujuan = SARAN[self.mood]
        warna = dict((m[0], m[1]) for m in MOODS)[self.mood]
        self.judul(s, "Kamu merasa " + self.mood)
        wajah(s, 270, 420, 80, warna, self.mood, self.t)
        kotak(s, (40, 525, 460, 110), PUTIH)
        tulis(s, teks, 270, 580, 34, lebar=430)
        self.btn(s, (90, 660, 360, 76), "Ayo mulai", HIJAU, self.ke(tujuan), 40)
        if self.mood in ("Sedih", "Cemas", "Marah"):
            self.btn(s, (40, 760, 460, 76), "Rasanya berat sekali / ingin menyakiti diri",
                     PINK, self.ke("bantuan"), 30)

    def l_napas(self, s):
        self.judul(s, "Napas Tenang", "Ikuti gelembungnya. Berhenti jika pusing.")
        fase = [("Tarik napas", 4), ("Tahan sebentar", 2), ("Hembuskan", 6)]
        lewat = self.t - self.mulai
        putaran = int(lewat // 12)
        if putaran >= 5:
            if not self.selesai:
                self.selesai = True
                self.hadiah(3)
            wajah(s, 270, 500, 100, HIJAU, "Tenang", self.t)
            tulis(s, "Hebat! Kamu menyelesaikan 5 napas. +3 bintang", 270, 660, 38, lebar=440)
            self.btn(s, (140, 740, 260, 70), "Ulangi", BIRU, self.ke("napas"))
            return
        sisa = lewat % 12
        for nama, lama in fase:
            if sisa < lama:
                break
            sisa -= lama
        p = sisa / lama
        skala = p if nama == "Tarik napas" else 1.0 if nama == "Tahan sebentar" else 1 - p
        r = int(80 + 100 * (0.5 - 0.5 * math.cos(math.pi * skala)))
        pygame.draw.circle(s, PUTIH, (270, 520), r + 16)
        wajah(s, 270, 520, r, BIRU, "Tenang", self.t)
        kotak(s, (90, 735, 360, 110), KREM)
        tulis(s, nama + "  " + str(int(lama - sisa) + 1), 270, 772, 46)
        tulis(s, "Napas ke-%d dari 5" % (putaran + 1), 270, 818, 28)

    def l_gelembung(self, s):
        self.judul(s, "Gelembung Beban", "Sentuh beban untuk mengubahnya jadi harapan")
        for b in self.bola:
            x, y = b["x"], int(self.posisi(b))
            if b["pecah"] is None:
                pygame.draw.circle(s, UNGU, (x, y), b["r"])
                pygame.draw.circle(s, (225, 218, 250), (x, y), b["r"] - 6)
                pygame.draw.circle(s, PUTIH, (x - 28, y - 32), 11)
                tulis(s, b["teks"], x, y, 28, lebar=125)
            else:
                umur = self.t - b["pecah"]
                if umur < 0.6:
                    for i in range(10):
                        a = i * math.pi / 5
                        d = 30 + umur * 110
                        pygame.draw.circle(s, KUNING, (int(x + math.cos(a) * d), int(y + math.sin(a) * d)), 7)
                kotak(s, (x - 74, y - 45, 148, 90), KUNING, 40)
                tulis(s, b["ganti"], x, y, 29, lebar=130)
        if self.selesai:
            self.btn(s, (60, 790, 420, 70), "Lega! +3 bintang. Main lagi", HIJAU, self.ke("gelembung"))

    def l_kasus(self, s):
        if self.no >= len(self.soal):
            self.judul(s, "Selesai!")
            wajah(s, 270, 420, 90, KUNING, "Senang", self.t)
            tulis(s, "Skor bijakmu: %d dari %d" % (self.skor, 2 * len(self.soal)), 270, 570, 44)
            tulis(s, "Tidak ada yang langsung ahli. Pilihan sehat bisa dilatih setiap hari.",
                  270, 650, 34, lebar=440)
            self.btn(s, (110, 730, 320, 76), "Kasus baru", UNGU, self.ke("kasus"))
            return
        kat, cerita, pilihan = self.soal[self.no]
        self.judul(s, "Kasus %s  %d/%d" % (kat, self.no + 1, len(self.soal)))
        kotak(s, (24, 318, 492, 136), PUTIH)
        tulis(s, cerita, 270, 386, 35, lebar=455)
        for i, (teks, nilai, jelas) in enumerate(pilihan):
            wr = KREM
            if self.jawab is not None:
                wr = HIJAU if nilai == 2 else KUNING if i == self.jawab else KREM
            self.btn(s, (40, 474 + i * 96, 460, 82), teks, wr,
                     lambda i=i, n=nilai: self.pilih_jawaban(i, n), 31)
        if self.jawab is not None:
            _, nilai, jelas = pilihan[self.jawab]
            kotak(s, (24, 766, 492, 100), PUTIH)
            kepala = {2: "Pilihan bijak! ", 1: "Lumayan. ", 0: "Yuk pikir lagi. "}[nilai]
            tulis(s, kepala + jelas, 270, 816, 29, lebar=460)
            self.btn(s, (390, 882, 126, 60), "Lanjut", HIJAU, self.lanjut, 32)

    def pilih_jawaban(self, i, nilai):
        if self.jawab is None:
            self.jawab = i
            self.skor += nilai
            if nilai == 2:
                self.hadiah(1)

    def lanjut(self):
        self.no += 1
        self.jawab = None

    def l_syukur(self, s):
        self.judul(s, "Taman Syukur", "Pilih 3 hal yang kamu syukuri hari ini")
        kotak(s, (24, 318, 492, 196), (205, 235, 245))
        pygame.draw.rect(s, HIJAU, (34, 470, 472, 34), border_radius=12)
        warna = [PINK, UNGU, ORANYE, BIRU, PUTIH]
        for i, k in enumerate(self.data["bunga"][-21:]):
            bunga(s, 62 + (i % 11) * 42, 440 - (i // 11) * 65, warna[k % 5])
        if not self.data["bunga"]:
            tulis(s, "Tamanmu menunggu bunga pertama", 270, 395, 31)
        for i, teks in enumerate(self.opsi):
            wr = KUNING if teks in self.pilih else KREM
            self.btn(s, (40 + (i % 2) * 235, 532 + (i // 2) * 70, 225, 60), teks, wr,
                     lambda x=teks: self.pilih_syukur(x), 29)
        if self.selesai:
            kotak(s, (60, 815, 420, 52), PUTIH)
            tulis(s, "3 bunga mekar! +2 bintang", 270, 841, 36)

    def pilih_syukur(self, teks):
        if self.selesai or teks in self.pilih:
            return
        self.pilih.append(teks)
        self.data["bunga"] = (self.data["bunga"] + [random.randrange(5)])[-60:]
        simpan_data(self.data)
        if len(self.pilih) == 3:
            self.selesai = True
            self.hadiah(2)

    def l_grounding(self, s):
        self.judul(s, "Tenang 5-4-3-2-1", "Kembali ke saat ini, satu per satu")
        if self.tahap >= len(GROUNDING):
            wajah(s, 270, 470, 100, HIJAU, "Tenang", self.t)
            tulis(s, "Kamu sudah di sini, saat ini. +3 bintang", 270, 640, 40, lebar=440)
            return
        n, apa, wr = GROUNDING[self.tahap]
        kotak(s, (40, 325, 460, 110), PUTIH)
        tulis(s, "Temukan %d %s" % (n, apa), 270, 380, 40, lebar=430)
        for i in range(n):
            x = 270 + int((i - (n - 1) / 2) * 90)
            if i < self.hitung:
                bunga(s, x, 500, wr, 22)
            else:
                pygame.draw.circle(s, ABU, (x, 500), 30, 5)
        pygame.draw.circle(s, PUTIH, (270, 690), 112)
        wajah(s, 270, 690, 95, wr, "Tenang", self.t)
        kotak(s, (130, 808, 280, 58), KREM)
        tulis(s, "Sudah ketemu satu", 270, 837, 32)
        self.tombol.append((pygame.Rect(130, 570, 280, 296), self.temukan))

    def temukan(self):
        self.hitung += 1
        if self.hitung >= GROUNDING[self.tahap][0]:
            self.tahap, self.hitung = self.tahap + 1, 0
            if self.tahap == len(GROUNDING):
                self.hadiah(3)

    def l_catatan(self, s):
        self.judul(s, "Catatan Mood", "7 catatan terakhirmu")
        kotak(s, (24, 325, 492, 420), PUTIH)
        riwayat = self.data["mood"][-7:]
        if not riwayat:
            tulis(s, "Belum ada catatan. Isi dari tombol perasaan di beranda.", 270, 530, 34, lebar=420)
        warna = dict((m[0], m[1]) for m in MOODS)
        for i, (hari, nama, nilai) in enumerate(riwayat):
            x, tinggi = 62 + i * 69, nilai * 58
            pygame.draw.rect(s, warna.get(nama, BIRU), (x - 26, 660 - tinggi, 52, tinggi), border_radius=12)
            wajah(s, x, 660 - tinggi, 22, warna.get(nama, BIRU), nama, self.t)
            tulis(s, nama, x, 688, 23)
            tulis(s, hari[8:10] + "/" + hari[5:7], x, 718, 23)
        kotak(s, (24, 765, 492, 80), PUTIH)
        tulis(s, "Jika sedih atau cemas berlangsung 2 minggu atau lebih, temui guru BK atau psikolog.",
              270, 805, 29, lebar=460)

    def l_bantuan(self, s):
        self.judul(s, "Kamu Tidak Sendirian")
        isi = [("Sedang dalam bahaya sekarang?", "Segera temui orang di dekatmu atau telepon 112.", PINK),
               ("Krisis perasaan / ingin menyakiti diri", "Healing119: telepon 119 ekstensi 8 atau buka healing119.id", KUNING),
               ("Mengalami kekerasan / perundungan", "SAPA 129: telepon 129 atau WhatsApp 08111-129-129", BIRU),
               ("Ingin bercerita", "Datangi guru BK, orang tua, atau orang dewasa yang kamu percaya.", HIJAU)]
        for i, (kepala, badan, wr) in enumerate(isi):
            y = 320 + i * 132
            kotak(s, (24, y, 492, 118), wr)
            tulis(s, kepala, 270, y + 28, 32, lebar=465)
            tulis(s, badan, 270, y + 78, 30, lebar=455)

# ------------------------------------------------------------------ UTAMA
def main():
    pygame.mixer.pre_init(22050, -16, 1, 1024)
    pygame.init()
    if DI_ANDROID:
        layar = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
    else:
        layar = pygame.display.set_mode((360, 640), pygame.RESIZABLE)
    pygame.display.set_caption("Ruang Teduh")
    kanvas = pygame.Surface((W, H))
    kanvas.fill((255, 232, 225))
    tulis(kanvas, "Menyiapkan musik santai...", W // 2, H // 2, 40)
    def tampil():
        lw, lh = layar.get_size()
        k = min(lw / W, lh / H)
        ukuran = (int(W * k), int(H * k))
        geser = ((lw - ukuran[0]) // 2, (lh - ukuran[1]) // 2)
        layar.fill((235, 215, 225))
        layar.blit(pygame.transform.smoothscale(kanvas, ukuran), geser)
        pygame.display.flip()
        return k, geser
    k, geser = tampil()
    game = Game()
    game.siapkan_musik()
    jam = pygame.time.Clock()
    jalan = True
    latar_belakang = (getattr(pygame, "APP_WILLENTERBACKGROUND", -1), getattr(pygame, "WINDOWMINIMIZED", -1))
    kembali = (getattr(pygame, "APP_DIDENTERFOREGROUND", -1), getattr(pygame, "WINDOWRESTORED", -1))
    while jalan:
        game.t += jam.tick(30) / 1000.0
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                jalan = False
            elif e.type == pygame.KEYDOWN and e.key in (pygame.K_ESCAPE, getattr(pygame, "K_AC_BACK", -1)):
                if game.layar == "beranda":
                    jalan = False
                else:
                    game.buka("beranda")
            elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                game.sentuh(((e.pos[0] - geser[0]) / k, (e.pos[1] - geser[1]) / k))
            elif e.type in latar_belakang:
                pygame.mixer.pause()
            elif e.type in kembali:
                pygame.mixer.unpause()
        game.gambar(kanvas)
        k, geser = tampil()
    simpan_data(game.data)
    pygame.quit()

if __name__ == "__main__":
    main()
