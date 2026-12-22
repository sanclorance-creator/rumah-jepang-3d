# Rumah Jepang 3D

Rumah Jepang satu lantai lengkap dengan taman rumput, kolam koi, dan semua ruangan di dalamnya. Bisa dijelajahi langsung di browser dengan jalan kaki, siang atau malam. Modelnya juga tersedia sebagai satu berkas GLB untuk Blender, Unity, Godot, dan sejenisnya.

![Rumah dari jalan setapak](foto/taman-siang.jpg)

| | |
|---|---|
| ![Ruang tamu tatami](foto/ruang-tamu.jpg) | ![Ruang keluarga](foto/ruang-keluarga.jpg) |
| ![Dapur dan ruang makan](foto/dapur.jpg) | ![Kamar utama](foto/kamar-utama.jpg) |
| ![Kamar mandi ofuro](foto/kamar-mandi.jpg) | ![Malam hari](foto/taman-malam.jpg) |
| ![Tampilan tanpa atap](foto/tanpa-atap.jpg) | ![Dari atas gerbang](foto/dari-luar.jpg) |

## Cara membuka

**Lewat GitHub Pages.** Buka **Settings → Pages**, pilih **Deploy from a branch**, lalu **main** dan **/ (root)**. Beberapa menit kemudian rumahnya ada di `https://sanclorance-creator.github.io/rumah-jepang-3d/`.

**Di laptop.** Unduh repo ini, buka terminal di foldernya, jalankan `python -m http.server 8000`, lalu buka `http://localhost:8000`. Klik dua kali `index.html` tidak akan jalan karena browser memblokir modul JavaScript dari `file://`.

Unduhan pertama sekitar 25 MB.

## Kontrol

| Laptop | HP | Fungsi |
|---|---|---|
| W A S D atau panah | Lingkaran di kanan bawah | Jalan |
| Shift | | Lari |
| Mouse, atau seret | Seret layar | Melihat sekeliling |
| Klik pintu, atau E | Ketuk pintu | Buka tutup pintu |
| Klik lantai (saat mouse lepas) | Ketuk lantai | Jalan otomatis ke titik itu |
| M, T, O, R, N | Menu di atas | Denah, tur, luar, atap, malam |

Pintu yang ditabrak akan bergeser sendiri. Tombol **Gambar** di kanan bawah mengganti mutu gambar (tinggi, sedang, ringan) kalau terasa berat.

## Ruangan

Semua ruangan ini bisa dimasuki:

- **Genkan**, lalu **lorong** dengan jendela bundar di ujungnya
- **Ruang tamu** (zashiki) 10 tatami dengan tokonoma dan rak bertingkat
- **Ruang keluarga** dengan langit-langit terbuka sampai bubungan
- **Ruang makan** dan **dapur** dengan meja pulau dan jendela atap
- **Kamar utama** dan **kamar kedua** (futon di atas tatami)
- **Toilet**, **ruang cuci** dengan cermin, dan **kamar mandi** dengan bak ofuro
- **Taman dalam** (tsuboniwa), **engawa**, dan **taman** depan

## Model 3D

[`model/rumah-jepang.glb`](model/rumah-jepang.glb) berisi 72 objek bernama sesuai ruangannya (misalnya `Ruang Tamu`, `Dapur`, `Atap`, `Rumput`), jadi gampang disembunyikan atau diubah satu per satu. Satuannya meter.

Di Blender: **File → Import → glTF 2.0**. Tiap daun pintu adalah objek terpisah, dan arah gesernya tersimpan di properti `geser`.

## Isi folder

| Folder | Isi |
|---|---|
| `index.html`, `js/` | Penjelajah web (three.js, tanpa proses build) |
| `aset/` | Geometri terkompresi, lightmap siang dan malam, tekstur |
| `model/` | Model GLB utuh |
| `tools/` | Skrip pembuat rumah: denah, perabot, taman, tekstur, dan penghitung cahaya |
| `vendor/`, `huruf/` | Pustaka dan huruf pihak ketiga |

Mau ubah rumahnya? Denah dan struktur ada di `tools/house.py`, perabot di `tools/interior.py`, taman di `tools/garden.py`, dan warna material di `tools/materials.py`. Setelah itu jalankan `bash tools/bangun.sh` di Linux atau WSL (butuh Python 3, Node.js, dan gcc).

## Acuan rancangan

Tata ruang dan unsurnya mengikuti rumah Jepang tradisional: genkan yang lebih rendah dari lantai rumah, tatami, shoji dan fusuma, tokonoma, engawa, serta tiang dan balok yang dibiarkan terlihat.

- [Nippon.com: Traditional Japanese Houses](https://www.nippon.com/en/features/jg00082/)
- [Kementerian Pertanahan Jepang (MLIT): unsur rumah Jepang](https://www.mlit.go.jp/jutakukentiku/house/content/english.pdf)
- [Dezeen: House in Saidera, Akio Isshiki Architects](https://www.dezeen.com/2026/01/20/akio-isshiki-architects-house-in-saidera/)

Semua geometri dan tekstur dibuat dari nol lewat kode di folder `tools/`, tanpa foto atau aset 3D orang lain.

## Lisensi pihak ketiga

- [three.js](https://threejs.org) dan [meshoptimizer](https://github.com/zeux/meshoptimizer): MIT
- Huruf [Shippori Mincho](https://github.com/fontdasu/ShipporiMincho) dan [Zen Kaku Gothic New](https://github.com/googlefonts/zen-kakugothic): SIL Open Font License 1.1
