# Desktop Nailong

Nailong si dino kuning kecil buat nemenin di desktop Windows. Dia jalan-jalan sendiri dari ujung desktop ke ujung desktop, bisa diajak main ngejar cursor, main petak umpet ngintip dari pinggir, dan kalau capek dia tidur rebah di bantal kecilnya.

![demo](demo.gif)

Project ini saudaraan sama Desktop Cat, mesinnya sama tapi code dan skin-nya dipisah biar perilaku Nailong bisa diatur sendiri tanpa ngutak-atik kucingnya.

## Fitur

- Jalan sendiri di bawah layar, berbalik arah kalau mentok
- Klik buat elus, klik kebanyakan dia marah
- Drag buat mindahin, dilepas di udara dia jatuh
- Tiap 5 menit tidur sekitar 1 menit, langsung rebah di bantal. Klik buat bangunin lebih cepat
- Bosan kalau sekitar 25 detik nggak diajak main, dia milih sendiri secara random:
  - Ngumpet ngintip dari pinggir layar
  - Main petasan di tangan, meledak, mukanya gosong item berasap, terus bersih lagi
  - Meringkuk jadi bola terus gelinding ke ujung desktop, berhenti sambil pusing bintang muter
  - Naik sepeda roda tiga merah keliling desktop, diam-diam aja tanpa bunyi
- Menu klik kanan: ajak main dengan cursor, lempar bola, ganti skin, ganti nama
- Autostart nyala sendiri tiap Windows nyala
- Tutup pet: klik tengah mouse, atau klik nailong-nya terus tekan Esc

## Skin

Skin bawaan cuma satu: `nailong`. Skin itu folder PNG di `assets/`, jadi tetap bisa nambah skin sendiri:

1. Copy folder `assets/nailong`, ganti namanya jadi nama skin kamu
2. Ganti gambar PNG di dalamnya, nama file-nya jangan diubah
3. Klik kanan petnya, skin baru langsung muncul di menu **Ganti skin**. Nggak perlu restart

Kalau pakai versi `.exe`, bikin folder `assets` di sebelah `DesktopNailong.exe`, terus taruh folder skin kamu di dalamnya.

## Jalanin

Paling gampang pakai Python:

```bat
python main.py
```

atau klik 2x `JALANKAN_PET.bat`. Buat jadi `.exe`, klik 2x `BUAT_EXE.bat`, nanti `DesktopNailong.exe`-nya muncul di folder `dist`.

Kalau muncul "Windows protected your PC" pas pertama jalan, klik **More info** terus **Run anyway**. Itu karena exe-nya belum punya tanda tangan digital.

Nggak perlu `pip install` apa-apa.

## Data

Skin dan nama tersimpan di `data_pet.json`, dibuat otomatis pas pet pertama kali jalan.
