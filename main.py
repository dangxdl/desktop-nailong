import json
import math
import os
import random
import sys
import tkinter as tk
from random import randint
from tkinter import Menu, messagebox, simpledialog

# desktop nailong, dino kuning kecil yang jalan-jalan di desktop
# aslinya project Desktop-Cat punya day (MIT), ini gue recode + tambahin fitur
# skin-nya folder PNG di assets/, default-nya nailong,
# jadi orang bisa ganti-ganti atau bikin skin sendiri

# kalau udah jadi exe, gambar bawaan nempel di dalam exe,
# tapi data nailong tetap disimpan di sebelah exe-nya.
# skin bikinan sendiri juga taruh aja di folder assets sebelah exe,
# nanti kebaca dan nggak ikut ilang pas exe-nya ditutup
if getattr(sys, "frozen", False):
    FOLDER = os.path.dirname(os.path.abspath(sys.executable))
    ASSETS_BAWAAN = os.path.join(sys._MEIPASS, "assets")
else:
    FOLDER = os.path.dirname(os.path.abspath(__file__))
    ASSETS_BAWAAN = os.path.join(FOLDER, "assets")
ASSETS_LUAR = os.path.join(FOLDER, "assets")
SAVE = os.path.join(FOLDER, "data_pet.json")

# transparannya jangan hitam, nanti bagian yang hitam ikut ilang
TRANSPARAN = "#ff00ff"

# nomor event buat animasi tidur/bangun, warisan dari kode aslinya
sleep_num = [19, 20, 21, 22, 23, 24, 25]  # 12 = mau tidur, 26 = bangun


def folder_skin(nama):
    # skin di sebelah exe menang, jadi skin bawaan bisa ditimpa bikinan sendiri
    luar = os.path.join(ASSETS_LUAR, nama)
    if os.path.isfile(os.path.join(luar, "idle1.png")):
        return luar
    return os.path.join(ASSETS_BAWAAN, nama)


def cari_skin():
    # skin = folder di assets yang punya idle1.png,
    # jadi folder baru otomatis muncul di menu tanpa restart
    skin = []
    for assets in [ASSETS_BAWAAN, ASSETS_LUAR]:
        try:
            for nama in os.listdir(assets):
                if nama not in skin and os.path.isfile(os.path.join(assets, nama, "idle1.png")):
                    skin.append(nama)
        except:
            pass
    skin.sort()
    if "nailong" in skin:  # nailong taruh paling depan, itu default-nya
        skin.remove("nailong")
        skin.insert(0, "nailong")
    return skin


def load_data():
    data = {"nama": "Nailong", "skin": "nailong"}
    try:
        lama = json.load(open(SAVE, encoding="utf-8"))
        data["nama"] = lama.get("nama", data["nama"])
        data["skin"] = lama.get("skin", data["skin"])
    except:
        pass
    return data


def save_data(data):
    try:
        json.dump(data, open(SAVE, "w", encoding="utf-8"), indent=2)
    except:
        pass


class Ket:
    def __init__(self):
        self.window = tk.Tk()
        self.data = load_data()
        self.skin_list = cari_skin()
        if self.data["skin"] not in self.skin_list:
            self.data["skin"] = self.skin_list[0] if self.skin_list else "nailong"

        self.lebar, self.tinggi = 84, 72  # nailong-nya tampil sekitar 56x50
        self.load_frames()

        # area layar tanpa taskbar, kalau pywin32 ga ada ya layar penuh aja
        self.screen_width = self.window.winfo_screenwidth()
        self.work_height = self.window.winfo_screenheight() - 48
        try:
            from win32api import GetMonitorInfo, MonitorFromPoint
            area = GetMonitorInfo(MonitorFromPoint((0, 0))).get("Work")
            self.screen_width, self.work_height = area[2], area[3]
        except:
            pass

        self.x = int(self.screen_width * 0.8)
        self.y = self.work_height - self.tinggi

        self.i_frame = 0
        self.state = 0
        self.event_number = 1
        self.frame = self.idle[0]
        self.frame_timer = 0
        self.tick = 0
        self.arah_jalan = 1  # 1 ke kanan, -1 ke kiri
        self.geser_y = 0

        self.main_cursor = False
        self.diam_timer = 0
        self.timer_bangun = 0
        self.timer_tidur = 0
        self.ngulet_timer = 0
        self.timer_istirahat = 0
        self.bosan_timer = 0

        self.sepeda = False

        self.gelinding = False
        self.fase_gelinding = ""
        self.timer_gelinding = 0

        self.petasan = False
        self.fase_petasan = ""
        self.timer_petasan = 0

        self.ngintip = False
        self.fase_ngintip = ""
        self.target_pinggir = 0
        self.timer_ngintip = 0
        self.loncat_vx = self.loncat_vy = 0

        self.jatuh = False
        self.jatuh_vy = 0
        self.lompat = False
        self.lompat_vy = 0
        self.lompat_sisa = 0

        self.bola_aktif = False
        self.bola_window = None
        self.bola_canvas = None
        self.bola_x = self.bola_y = 0
        self.bola_vx = self.bola_vy = 0
        self.bola_timer = 0
        self.bola_cooldown = 0

        self.partikel = []
        self.klik_terakhir = []
        self.marah_sampai = 0
        self.drag_x = self.drag_y = 0
        self.sedang_drag = False

        self.window.overrideredirect(True)
        self.window.attributes("-topmost", True)
        self.window.configure(bg=TRANSPARAN)
        try:
            self.window.wm_attributes("-transparentcolor", TRANSPARAN)
        except:
            pass
        self.canvas = tk.Canvas(self.window, width=self.lebar, height=self.tinggi,
                                bg=TRANSPARAN, highlightthickness=0, bd=0)
        self.canvas.pack()
        self.window.geometry(f"{self.lebar}x{self.tinggi}+{self.x}+{self.y}")

        self.canvas.bind("<ButtonPress-1>", self.mulai_klik)
        self.canvas.bind("<B1-Motion>", self.drag)
        self.canvas.bind("<ButtonRelease-1>", self.lepas_klik)
        self.canvas.bind("<Button-3>", self.tampil_menu)
        self.canvas.bind("<Button-2>", self.keluar)  # klik tengah buat nutup
        self.window.bind("<Escape>", self.keluar)

        self.pasang_autostart()
        self.window.after(50, self.update)
        self.window.mainloop()

    def load_frames(self):
        folder = folder_skin(self.data["skin"])

        def ambil(nama):
            # kalau frame-nya kurang di skin bikinan sendiri, pinjam punya bawaan
            # biar nailong-nya nggak langsung error
            path = os.path.join(folder, nama)
            if not os.path.isfile(path):
                path = os.path.join(ASSETS_BAWAAN, self.data["skin"], nama)
            if not os.path.isfile(path):
                path = os.path.join(ASSETS_BAWAAN, "nailong", nama)
            # zoom 7x terus subsample 9x, 72x64 jadi 56x50 pixelnya tetap kotak
            return tk.PhotoImage(file=path).zoom(7, 7).subsample(9, 9)

        self.idle = [ambil(f"idle{i}.png") for i in range(1, 5)]
        self.idle_to_sleeping = [ambil(f"sleeping{i}.png") for i in range(1, 7)]
        self.sleeping = [ambil(f"zzz{i}.png") for i in range(1, 5)]
        self.sleeping_to_idle = list(reversed(self.idle_to_sleeping))
        self.walking_left = [ambil(f"walkingleft{i}.png") for i in range(1, 5)]
        self.walking_right = [ambil(f"walkingright{i}.png") for i in range(1, 5)]
        self.angry = ambil("angry.png")
        self.gosong = [ambil("gosong1.png"), ambil("gosong2.png")]  # muka gosong habis main petasan
        self.bola_nailong = [ambil(f"bola{i}.png") for i in range(1, 5)]  # meringkuk jadi bola
        self.sepeda_kanan = ambil("sepeda-kanan.png")  # naik sepeda roda tiga
        self.sepeda_kiri = ambil("sepeda-kiri.png")

    def frame_jalan(self, ke_kanan):
        jalan = self.walking_right if ke_kanan else self.walking_left
        self.state = 5 if ke_kanan else 4
        self.frame = jalan[(self.tick // 3) % len(jalan)]

    def animate(self, array, a, b):
        if self.i_frame < len(array) - 1:
            self.i_frame += 1
        else:
            self.i_frame = 0
            self.event_number = randint(a, b)

    def update(self):
        self.tick += 1
        if self.event_number not in [12, 26] and self.event_number not in sleep_num:
            self.timer_bangun += 1
            self.timer_istirahat += 1
            # tiap 5 menit bangun, tidur dulu sekitar 1 menit, lagi ngapain pun
            # (kecuali lagi diangkat/dijatuhin)
            if self.timer_bangun >= 6000 and not self.sedang_drag and not self.jatuh:
                self.mulai_tidur()
        self.update_bola()
        mouse_x = self.window.winfo_pointerx()
        mouse_y = self.window.winfo_pointery()
        jarak_mouse = math.hypot(mouse_x - (self.x + self.lebar / 2),
                                 mouse_y - (self.y + self.tinggi / 2))

        if self.sedang_drag:
            # diangkat, kakinya goyang-goyang
            self.state = 8
            jalan = self.walking_left if (self.tick // 2) % 2 == 0 else self.walking_right
            self.frame = jalan[self.tick % len(jalan)]

        elif self.tick < self.marah_sampai:
            self.state = 0  # lagi marah berhenti dulu, jangan tetap jalan
            self.frame = self.angry

        elif self.event_number == 12:  # proses mau tidur
            self.state = 1
            self.frame = self.idle_to_sleeping[self.i_frame % len(self.idle_to_sleeping)]
            if self.frame_timer >= 3:
                self.frame_timer = 0
                self.animate(self.idle_to_sleeping, 19, 19)

        elif self.event_number in sleep_num:  # lagi tidur
            self.state = 2
            self.frame = self.sleeping[self.i_frame % len(self.sleeping)]
            self.timer_tidur -= 1
            if self.timer_tidur <= 0:
                self.bangun()
            elif self.main_cursor and jarak_mouse > 220:
                self.bangun()  # mouse-nya pergi jauh, bangun ngejar lagi
            elif self.frame_timer >= 8:
                self.frame_timer = 0
                self.i_frame = (self.i_frame + 1) % len(self.sleeping)

        elif self.event_number == 26:  # proses bangun
            self.state = 3
            self.frame = self.sleeping_to_idle[self.i_frame % len(self.sleeping_to_idle)]
            if self.frame_timer >= 3:
                self.frame_timer = 0
                self.animate(self.sleeping_to_idle, 1, 1)
                if self.event_number == 1:
                    self.ngulet_timer = 40  # ngulet dulu sekitar 2 detik

        elif self.ngulet_timer > 0:
            self.state = 9
            self.ngulet_timer -= 1
            self.frame = self.sleeping_to_idle[(self.tick // 5) % len(self.sleeping_to_idle)]

        elif self.jatuh:
            self.update_jatuh()
        elif self.lompat:
            self.update_lompat()
        elif self.bola_aktif:
            self.kejar_bola()

        elif self.main_cursor:
            if not self.kejar_mouse(mouse_x, mouse_y):
                # udah deket mouse, diam aja. kelamaan diam dia tidur
                self.state = 0
                self.frame = self.idle[(self.tick // 8) % len(self.idle)]
                self.diam_timer += 1
                if self.diam_timer > 600:  # sekitar 30 detik
                    self.diam_timer = 0
                    self.mulai_tidur()

        elif self.sepeda:
            self.update_sepeda()
        elif self.gelinding:
            self.update_gelinding()
        elif self.petasan:
            self.update_petasan()
        elif self.ngintip:
            self.update_ngintip()

        else:
            # ga diajak main, jalan-jalan sendiri. lama-lama bosan
            self.jalan_sendiri()
            self.bosan_timer += 1
            if self.timer_istirahat >= 72000:  # 1 jam, pengingat istirahat
                self.timer_istirahat = 0
                self.lompat = True
                self.lompat_sisa = 3
                self.lompat_vy = -11
            elif self.bosan_timer > 500:  # sekitar 25 detik ga diajak main
                # bosan: ngintip, main petasan, gelinding, atau naik sepeda roda tiga
                pilihan = random.choice(["ngintip", "petasan", "gelinding", "sepeda"])
                if pilihan == "ngintip":
                    self.mulai_ngintip()
                elif pilihan == "petasan":
                    self.mulai_petasan()
                elif pilihan == "gelinding":
                    self.mulai_gelinding()
                else:
                    self.mulai_sepeda()

        self.frame_timer += 1
        if not self.sedang_drag:
            self.window.geometry(f"+{self.x}+{self.y}")
        self.gambar()
        self.window.after(50, self.update)

    def kejar_mouse(self, mouse_x, mouse_y):
        # targetnya di bawah cursor dikit biar ga nutupin mouse-nya
        target_x = max(0, min(mouse_x - self.lebar // 2, self.screen_width - self.lebar))
        target_y = max(0, min(mouse_y + 8, self.work_height - self.tinggi))
        dx, dy = target_x - self.x, target_y - self.y
        jarak = math.hypot(dx, dy)
        if jarak < 35:
            return False
        self.diam_timer = 0
        kecepatan = min(14, max(3, jarak / 12))
        self.x += round(dx / jarak * kecepatan)
        self.y += round(dy / jarak * kecepatan)
        self.frame_jalan(dx >= 0)
        return True

    def update_jatuh(self):
        bawah = self.work_height - self.tinggi
        self.state = 7
        self.frame = self.walking_right[(self.tick // 3) % len(self.walking_right)]
        self.y += round(self.jatuh_vy)
        self.jatuh_vy = min(22, self.jatuh_vy + 2.2)
        if self.y >= bawah:
            self.y = bawah
            self.jatuh = False
            self.state = 0
            self.frame = self.idle[0]

    def update_lompat(self):
        # lompat-lompat kecil buat pengingat istirahat
        bawah = self.work_height - self.tinggi
        self.state = 7
        self.frame = self.idle[0]
        self.y += round(self.lompat_vy)
        self.lompat_vy = min(22, self.lompat_vy + 2.2)
        if self.y >= bawah:
            self.y = bawah
            self.lompat_sisa -= 1
            if self.lompat_sisa > 0:
                self.lompat_vy = -11
            else:
                self.lompat = False
                self.state = 0

    def window_kecil(self, lebar, tinggi):
        # window transparan buat bola
        win = tk.Toplevel(self.window)
        win.overrideredirect(True)
        win.attributes("-topmost", True)
        win.configure(bg=TRANSPARAN)
        try:
            win.wm_attributes("-transparentcolor", TRANSPARAN)
        except:
            pass
        canvas = tk.Canvas(win, width=lebar, height=tinggi, bg=TRANSPARAN,
                           highlightthickness=0, bd=0)
        canvas.pack()
        return win, canvas

    def lempar_bola(self):
        if self.lagi_tidur():
            self.bangun()
        self.ngintip = False
        self.geser_y = 0
        self.bosan_timer = 0
        self.bola_aktif = True
        self.bola_timer = 600  # main sekitar 30 detik
        self.bola_cooldown = 0
        self.bola_x = self.x + self.lebar // 2
        self.bola_y = self.y
        self.bola_vx = random.choice([-10, 10])
        self.bola_vy = -12
        if self.bola_window is None:
            self.bola_window, c = self.window_kecil(22, 22)
            self.bola_canvas = c
            c.create_oval(2, 2, 20, 20, fill="#f472b6", outline="#be185d", width=2)
            c.create_arc(2, 5, 20, 17, start=0, extent=180, outline="#be185d", width=1)
            c.create_arc(5, 2, 17, 20, start=90, extent=180, outline="#be185d", width=1)
            c.create_line(4, 16, 18, 6, fill="#be185d", width=1)
        self.bola_window.deiconify()
        self.bola_window.geometry(f"22x22+{int(self.bola_x)}+{int(self.bola_y)}")

    def update_bola(self):
        if not self.bola_aktif:
            return
        self.bola_timer -= 1
        if self.bola_cooldown > 0:
            self.bola_cooldown -= 1
        self.bola_x += self.bola_vx
        self.bola_y += self.bola_vy
        self.bola_vy = min(18, self.bola_vy + 1.4)
        lantai = self.work_height - 22
        if self.bola_y >= lantai:
            self.bola_y = lantai
            self.bola_vy = -abs(self.bola_vy) * 0.65
            self.bola_vx *= 0.92
            if abs(self.bola_vy) < 2:
                self.bola_vy = 0
        if self.bola_x <= 0:
            self.bola_x = 0
            self.bola_vx = abs(self.bola_vx)
        elif self.bola_x >= self.screen_width - 22:
            self.bola_x = self.screen_width - 22
            self.bola_vx = -abs(self.bola_vx)
        if self.bola_window is not None:
            self.bola_window.geometry(f"+{int(self.bola_x)}+{int(self.bola_y)}")
        if self.bola_timer <= 0:
            self.bola_aktif = False
            if self.bola_window is not None:
                self.bola_window.withdraw()

    def kejar_bola(self):
        target_x = max(0, min(self.bola_x + 11 - self.lebar // 2,
                              self.screen_width - self.lebar))
        target_y = max(0, min(self.bola_y + 11 - self.tinggi // 2,
                              self.work_height - self.tinggi))
        dx, dy = target_x - self.x, target_y - self.y
        jarak = math.hypot(dx, dy)
        if jarak < 35:
            self.state = 0
            self.frame = self.idle[(self.tick // 8) % len(self.idle)]
            if self.bola_cooldown == 0:  # pukul bolanya biar mantul lagi
                self.bola_vx = random.choice([-10, -8, 8, 10])
                self.bola_vy = -11
                self.bola_cooldown = 25
            return
        kecepatan = min(12, max(3, jarak / 12))
        self.x += round(dx / jarak * kecepatan)
        self.y += round(dy / jarak * kecepatan)
        self.frame_jalan(dx >= 0)

    def jalan_sendiri(self):
        bawah = self.work_height - self.tinggi
        if self.y < bawah:  # turun dulu kalau habis main cursor di atas
            self.y = min(bawah, self.y + 4)
            self.frame = self.idle[(self.tick // 8) % len(self.idle)]
            return
        self.y = bawah
        # jalan terus dari ujung desktop ke ujung desktop
        self.x += 3 * self.arah_jalan
        if self.x <= 0:
            self.x = 0
            self.arah_jalan = 1
        elif self.x >= self.screen_width - self.lebar:
            self.x = self.screen_width - self.lebar
            self.arah_jalan = -1
        self.frame_jalan(self.arah_jalan > 0)

    def jalan_ke(self, tujuan, kecepatan=5):
        # jalan horizontal ke tujuan, balikin True kalau udah sampai
        if self.x < tujuan:
            self.frame_jalan(True)
            self.x = min(tujuan, self.x + kecepatan)
        elif self.x > tujuan:
            self.frame_jalan(False)
            self.x = max(tujuan, self.x - kecepatan)
        return self.x == tujuan

    def mulai_ngintip(self):
        # sembunyi di pinggir layar, cuma sebagian badannya yang nongol
        self.ngintip = True
        self.fase_ngintip = "ngintip jalan"
        self.target_pinggir = -self.lebar + 30 if self.x < self.screen_width / 2 else self.screen_width - 30

    def update_ngintip(self):
        bawah = self.work_height - self.tinggi

        if self.fase_ngintip == "ngintip jalan":
            self.y = bawah
            if self.jalan_ke(self.target_pinggir):
                self.fase_ngintip = "ngintip"
                self.timer_ngintip = 70

        elif self.fase_ngintip == "ngintip":
            self.state = 0
            self.frame = self.idle[(self.tick // 8) % len(self.idle)]
            arah_masuk = 1 if self.target_pinggir < 0 else -1
            nongol = 7 if (self.tick // 12) % 2 == 0 else 0
            self.x = self.target_pinggir + arah_masuk * nongol
            self.timer_ngintip -= 1
            if self.timer_ngintip <= 0:
                self.fase_ngintip = "ngintip balik"

        elif self.fase_ngintip == "ngintip balik":
            tujuan = 0 if self.target_pinggir < 0 else self.screen_width - self.lebar
            if self.jalan_ke(tujuan):
                self.ngintip = False
                self.bosan_timer = 0

    def mulai_petasan(self):
        # megang petasan di tangan, dinyalain, meledak, mukanya gosong
        self.petasan = True
        self.fase_petasan = "nyalain"
        self.timer_petasan = 70  # sumbunya nyala sekitar 3,5 detik

    def update_petasan(self):
        self.y = self.work_height - self.tinggi
        self.state = 0
        self.timer_petasan -= 1
        if self.fase_petasan == "nyalain":
            self.frame = self.idle[(self.tick // 10) % len(self.idle)]
            if self.timer_petasan <= 0:
                self.fase_petasan = "meledak"
                self.timer_petasan = 16
        elif self.fase_petasan == "meledak":
            self.frame = self.angry
            self.geser_y = -4 if self.timer_petasan > 8 else 0  # kaget keloncat dikit
            if self.timer_petasan <= 0:
                self.fase_petasan = "gosong"
                self.timer_petasan = 120  # bengong gosong sekitar 6 detik
                self.geser_y = 0
        elif self.fase_petasan == "gosong":
            self.frame = self.gosong[(self.tick // 14) % len(self.gosong)]
            if self.timer_petasan <= 0:
                self.fase_petasan = "bersih"
                self.timer_petasan = 36
        elif self.fase_petasan == "bersih":
            # goyang-goyang badan, mukanya bersih lagi
            self.frame = self.idle[(self.tick // 3) % len(self.idle)]
            self.geser_y = -3 if (self.tick // 3) % 2 == 0 else 0
            if self.timer_petasan <= 0:
                self.petasan = False
                self.fase_petasan = ""
                self.geser_y = 0
                self.bosan_timer = 0

    def mulai_gelinding(self):
        # meringkuk jadi bola, gelinding ke ujung seberang, berhenti pusing
        self.gelinding = True
        self.fase_gelinding = "meringkuk"
        self.timer_gelinding = 24
        self.arah_jalan = 1 if self.x < self.screen_width / 2 else -1

    def update_gelinding(self):
        self.y = self.work_height - self.tinggi
        self.state = 0
        self.timer_gelinding -= 1
        if self.fase_gelinding == "meringkuk":
            self.frame = self.idle[(self.tick // 6) % len(self.idle)]
            self.geser_y = 3 if self.timer_gelinding < 12 else 0
            if self.timer_gelinding <= 0:
                self.fase_gelinding = "gelinding"
                self.geser_y = 0
        elif self.fase_gelinding == "gelinding":
            self.x += 9 * self.arah_jalan
            putaran = (self.tick // 3) % 4
            if self.arah_jalan < 0:
                putaran = (-putaran) % 4
            self.frame = self.bola_nailong[putaran]
            if self.x <= 0 or self.x >= self.screen_width - self.lebar:
                self.x = max(0, min(self.x, self.screen_width - self.lebar))
                self.fase_gelinding = "pusing"
                self.timer_gelinding = 70  # pusing bintang muter sekitar 3,5 detik
        elif self.fase_gelinding == "pusing":
            self.frame = self.idle[(self.tick // 10) % len(self.idle)]
            if self.timer_gelinding <= 0:
                self.gelinding = False
                self.fase_gelinding = ""
                self.bosan_timer = 0

    def mulai_sepeda(self):
        # naik sepeda roda tiga ke ujung desktop seberang, diam-diam aja
        self.sepeda = True
        self.arah_jalan = 1 if self.x < self.screen_width / 2 else -1

    def update_sepeda(self):
        self.y = self.work_height - self.tinggi
        self.state = 0
        self.x += 6 * self.arah_jalan
        self.frame = self.sepeda_kanan if self.arah_jalan > 0 else self.sepeda_kiri
        self.geser_y = -2 if (self.tick // 3) % 2 == 0 else 0  # ngayuh goyang dikit
        if self.x <= 0 or self.x >= self.screen_width - self.lebar:
            self.x = max(0, min(self.x, self.screen_width - self.lebar))
            self.sepeda = False
            self.geser_y = 0
            self.bosan_timer = 0

    def gambar(self):
        c = self.canvas
        c.delete("all")
        tengah = self.lebar / 2

        dasar = self.tinggi - 10 + self.geser_y
        c.create_image(tengah, dasar, image=self.frame, anchor="s")

        if self.petasan and self.fase_petasan in ("nyalain", "gosong"):
            # petasan dipegang di tangan kanannya, tangan nutupin bagian bawahnya
            px, py = tengah + 17, dasar - 34
            hangus = self.fase_petasan == "gosong"
            c.create_rectangle(px, py, px + 9, py + 20,
                               fill="#28231f" if hangus else "#dc2626",
                               outline="#5a1414", width=1)
            if not hangus:
                c.create_rectangle(px, py + 5, px + 9, py + 10, fill="#facc15", outline="")
                c.create_line(px + 4, py, px + 8, py - 6, fill="#d97706", width=2)
                # percikan api di sumbu
                sx, sy = px + 8, py - 7
                for k in range(6):
                    ang = k * 1.05 + self.tick * 0.7
                    c.create_line(sx, sy, sx + 6 * math.cos(ang), sy + 6 * math.sin(ang),
                                  fill="#fbbf24", width=2)
                c.create_oval(sx - 2, sy - 2, sx + 2, sy + 2, fill="#ffffff", outline="")
            c.create_oval(px - 3, py + 13, px + 12, py + 25, fill="#facc15",
                          outline="#ca8a04", width=1)  # tangannya megang
            if hangus:
                # asap naik dari kepala sama sisa petasan
                for j in range(3):
                    ax = tengah - 8 + j * 10 + (self.tick // 4 + j * 5) % 6
                    ay = dasar - 58 - ((self.tick * 2 + j * 16) % 22)
                    c.create_oval(ax, ay, ax + 12, ay + 8, fill="#9ca3af", outline="")
                ax = px + (self.tick // 3) % 5
                ay = py - 8 - ((self.tick * 2) % 16)
                c.create_oval(ax, ay, ax + 10, ay + 7, fill="#9ca3af", outline="")
        elif self.petasan and self.fase_petasan == "meledak":
            # ledakan tepat di tangannya
            cx, cy = tengah + 21, dasar - 26
            r = 30 if self.timer_petasan > 10 else 20
            for k in range(10):
                ang = k * 0.63
                c.create_line(cx, cy, cx + r * math.cos(ang), cy + r * 0.85 * math.sin(ang),
                              fill="#f97316", width=3)
            c.create_oval(cx - r * 0.55, cy - r * 0.45, cx + r * 0.55, cy + r * 0.45,
                          fill="#fbbf24", outline="")
            c.create_oval(cx - r * 0.3, cy - r * 0.24, cx + r * 0.3, cy + r * 0.24,
                          fill="#ffffff", outline="")

        if self.gelinding and self.fase_gelinding == "gelinding":
            for j in range(3):  # debu beterbangan di belakangnya
                dx = tengah - self.arah_jalan * (26 + j * 12)
                dy = dasar - 4 - ((self.tick * 2 + j * 7) % 10)
                c.create_oval(dx - 5, dy - 3, dx + 5, dy + 3, fill="#9ca3af", outline="")
        elif self.gelinding and self.fase_gelinding == "pusing":
            for j in range(3):  # bintang muter di atas kepala
                ang = self.tick * 0.25 + j * 2.1
                sx = tengah + 20 * math.cos(ang)
                sy = dasar - 56 + 5 * math.sin(ang)
                c.create_text(sx, sy, text="★", fill="#facc15", font=("Segoe UI", 10))

        sisa = []  # hati pas dielus
        for p in self.partikel:
            p["y"] -= p["naik"]
            p["umur"] -= 1
            if p["umur"] > 0:
                sisa.append(p)
                c.create_text(p["x"], p["y"], text="♥", fill="#f472b6", font=("Segoe UI", 11))
        self.partikel = sisa

    def mulai_klik(self, event):
        self.ngintip = False
        self.petasan = False
        self.gelinding = False
        self.sepeda = False
        self.geser_y = 0
        self.bosan_timer = 0
        self.drag_x, self.drag_y = event.x, event.y
        self.sedang_drag = False

    def drag(self, event):
        if abs(event.x - self.drag_x) > 4 or abs(event.y - self.drag_y) > 4:
            self.sedang_drag = True
        if self.sedang_drag:
            self.x = self.window.winfo_pointerx() - self.drag_x
            self.y = self.window.winfo_pointery() - self.drag_y
            self.window.geometry(f"+{self.x}+{self.y}")

    def lepas_klik(self, event):
        if self.sedang_drag:
            self.sedang_drag = False
            if not self.main_cursor and self.y < self.work_height - self.tinggi:
                self.jatuh = True  # dilepas di udara, jatuh ke bawah
                self.jatuh_vy = 0
        else:
            self.elus()

    def tampil_menu(self, event):
        self.skin_list = cari_skin()  # siapa tau baru nambah folder skin
        menu = Menu(self.window, tearoff=0)
        label_main = "Ajak main dengan cursor"
        if self.main_cursor:
            label_main += " ✓"
        menu.add_command(label=label_main, command=self.toggle_main)
        menu.add_command(label="Lempar bola benang 🧶", command=self.lempar_bola)
        menu.add_separator()

        menu_skin = Menu(menu, tearoff=0)
        for skin in self.skin_list:
            label = skin.replace("-", " ").replace("_", " ").title()
            if skin == self.data["skin"]:
                label += " ✓"
            menu_skin.add_command(label=label, command=lambda skin=skin: self.ganti_skin(skin))
        menu_skin.add_separator()
        menu_skin.add_command(label="Buka folder skin", command=self.buka_folder_skin)
        menu.add_cascade(label="Ganti skin 🦖", menu=menu_skin)

        menu.add_command(label="Ganti nama", command=self.ganti_nama)
        menu.tk_popup(event.x_root, event.y_root)

    def toggle_main(self):
        self.main_cursor = not self.main_cursor
        self.bosan_timer = 0
        self.diam_timer = 0
        if self.main_cursor:
            self.ngintip = False
            self.geser_y = 0
            if self.lagi_tidur():
                self.bangun()
            self.event_number = 1
            self.i_frame = 0

    def ganti_skin(self, skin):
        self.data["skin"] = skin
        self.load_frames()
        self.i_frame = 0
        save_data(self.data)

    def buka_folder_skin(self):
        # buka folder assets sebelah exe/main.py, bukan yang di dalam exe
        # (yang di dalam exe itu folder sementara, isinya ilang pas ditutup)
        try:
            os.makedirs(ASSETS_LUAR, exist_ok=True)
            os.startfile(ASSETS_LUAR)  # windows
        except:
            messagebox.showinfo("Folder skin", ASSETS_LUAR, parent=self.window)

    def ganti_nama(self):
        nama = simpledialog.askstring("Ganti nama", "Nama nailong-nya jadi apa?",
                                      initialvalue=self.data["nama"], parent=self.window)
        if nama and nama.strip():
            self.data["nama"] = nama.strip()[:20]
            save_data(self.data)

    def lagi_tidur(self):
        return self.state in (1, 2)

    def elus(self):
        self.bosan_timer = 0
        if self.lagi_tidur():
            self.bangun()  # diklik pas tidur langsung bangun
            return
        self.klik_terakhir = [t for t in self.klik_terakhir if self.tick - t < 100]
        self.klik_terakhir.append(self.tick)
        if len(self.klik_terakhir) >= 6:  # diklik 6x dalam 5 detik, dia kesel
            self.klik_terakhir = []
            self.marah_sampai = self.tick + 40
            return
        for _ in range(4):
            self.partikel.append({
                "x": self.lebar / 2 + random.randint(-16, 16),
                "y": self.tinggi - 34 + random.randint(-6, 6),
                "naik": random.uniform(0.7, 1.4),
                "umur": random.randint(20, 35),
            })

    def keluar(self, event=None):
        save_data(self.data)
        self.window.destroy()

    def mulai_tidur(self):
        self.petasan = False
        self.gelinding = False
        self.sepeda = False
        self.ngintip = False
        self.geser_y = 0
        self.y = self.work_height - self.tinggi  # tidur rebah di bantal di bawah
        self.event_number = 12
        self.i_frame = 0
        self.timer_tidur = 1200  # tidur sekitar 1 menit
        self.bosan_timer = 0

    def bangun(self):
        self.event_number = 26
        self.i_frame = 0
        self.diam_timer = 0
        self.timer_bangun = 0
        self.timer_tidur = 0

    def pasang_autostart(self):
        # autostart selalu nyala, tiap pet jalan file startup-nya dipasang lagi
        if not os.environ.get("APPDATA"):
            return
        try:
            folder = os.path.join(os.environ["APPDATA"], "Microsoft", "Windows",
                                  "Start Menu", "Programs", "Startup")
            os.makedirs(folder, exist_ok=True)
            if getattr(sys, "frozen", False):
                jalan = 'start "" "{}"'.format(os.path.abspath(sys.executable))
            else:
                jalan = 'start "" pythonw "{}"'.format(os.path.join(FOLDER, "main.py"))
            isi = "@echo off\n" + jalan + "\n"
            open(os.path.join(folder, "DesktopNailong.bat"), "w", encoding="utf-8").write(isi)
        except:
            pass


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--cek":
        assert "nailong" in cari_skin()
        print("aman, skin ketemu:", ", ".join(cari_skin()))
    else:
        ket = Ket()
