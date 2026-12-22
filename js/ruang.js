// Data ruangan: kotak denah [x0,y0,x1,y1] (meter), titik masuk [x,y,arah,tunduk], dan keterangan.
export const RUANG = [
  { id: 'genkan', nama: 'Genkan', jp: '玄関', k: [5.63, 0, 8.03, 3.76], t: [6.30, .55, -8, -4], ket: 'Lantai batu lebih rendah untuk melepas sandal, lalu naik ke lantai kayu.' },
  { id: 'tamu', nama: 'Ruang tamu', jp: '座敷', k: [0, 0, 5.58, 3.76], t: [5.12, 2.95, 112, -11], ket: 'Sepuluh tatami, tokonoma dengan gulungan lukisan, dan meja teh rendah.' },
  { id: 'lorong', nama: 'Lorong', jp: '廊下', k: [0, 3.76, 8.08, 4.90], t: [7.55, 4.33, 90, -4], ket: 'Menghubungkan semua ruangan di sisi barat, ujungnya jendela bundar.' },
  { id: 'dalam', nama: 'Taman dalam', jp: '坪庭', k: [5.63, 4.95, 8.03, 8.6], t: [6.45, 5.35, -14, -4], ket: 'Tsuboniwa: halaman mungil berlumut di tengah rumah.' },
  { id: 'kedua', nama: 'Kamar kedua', jp: '和室', k: [0, 4.90, 4.20, 8.6], t: [3.75, 5.35, 47, -14], ket: 'Futon di atas tatami, meja belajar rendah menghadap jendela barat.' },
  { id: 'toilet', nama: 'Toilet', jp: 'お手洗い', k: [4.20, 4.90, 5.58, 6.92], t: [4.80, 5.13, -4, -20], ket: 'Berlapis bilah kayu, jendelanya ke taman dalam.' },
  { id: 'keluarga', nama: 'Ruang keluarga', jp: '居間', k: [8.08, 0, 14.28, 4.55], t: [8.62, 4.25, -128, -5], ket: 'Langit-langit terbuka sampai bubungan, pintu kacanya langsung ke engawa.' },
  { id: 'makan', nama: 'Ruang makan', jp: '食堂', k: [8.08, 4.55, 10.62, 8.6], t: [10.68, 4.70, 34, -10], ket: 'Meja untuk empat orang di samping jendela taman dalam.' },
  { id: 'dapur', nama: 'Dapur', jp: '台所', k: [10.62, 4.55, 14.28, 8.6], t: [10.62, 7.32, -80, -9], ket: 'Meja pulau, kompor tanam, dan rak keramik terbuka.' },
  { id: 'utama', nama: 'Kamar utama', jp: '寝室', k: [14.28, 0, 18.6, 4.40], t: [17.75, 2.72, 97, -11], ket: 'Ranjang rendah kayu, shoji yukimi, dan lemari di balik fusuma.' },
  { id: 'timur', nama: 'Lorong timur', jp: '廊下', k: [14.28, 4.40, 16.4, 5.5], t: [14.62, 4.95, -90, -6], ket: 'Jalan ke kamar utama dan ruang cuci.' },
  { id: 'cuci', nama: 'Ruang cuci', jp: '洗面所', k: [14.28, 5.5, 16.4, 8.6], t: [16.02, 6.15, 50, -8], ket: 'Wastafel, cermin, dan mesin cuci sebelum masuk ofuro.' },
  { id: 'mandi', nama: 'Kamar mandi', jp: '浴室', k: [16.4, 5.5, 18.6, 8.6], t: [16.74, 8.15, -146, -14], ket: 'Bak ofuro kayu hinoki menghadap rumpun bambu.' },
  { id: 'engawa', nama: 'Engawa', jp: '縁側', k: [-.2, -1.35, 18.8, 0], t: [.35, -.66, -98, -6], ket: 'Serambi kayu di sepanjang sisi selatan, tempat duduk menghadap taman.' },
  { id: 'taman', nama: 'Taman', jp: '庭', k: [-7, -15, 26, 13.5], t: [6.85, -12.9, -2, 2], ket: 'Rumput, kolam koi, kerikil sapu, dan jalan batu dari gerbang.' },
];
export const cariRuang = (x, y) => RUANG.find(r => x >= r.k[0] && x < r.k[2] && y >= r.k[1] && y < r.k[3]) ?? RUANG[RUANG.length - 1];

/** Urutan tur: tempat berhenti + arah pandang berturut-turut [arah, tunduk, detik]. */
export const TUR = [
  { r: 'taman', x: 6.85, y: -9.3, lihat: [[-40, -4, 3.2], [18, 0, 2.6]] },
  { r: 'genkan', x: 6.35, y: 1.95, lihat: [[-30, -6, 2.4], [-3, -4, 2.4]] },
  { r: 'tamu', x: 4.62, y: 3.05, lihat: [[108, -10, 3.4], [172, -6, 2.6]] },
  { r: 'lorong', x: 5.0, y: 4.33, lihat: [[90, -2, 2.4]] },
  { r: 'dalam', x: 6.5, y: 5.3, lihat: [[-16, 0, 3]] },
  { r: 'kedua', x: 3.55, y: 5.5, lihat: [[58, -12, 2.8], [8, -16, 2.4]] },
  { r: 'toilet', x: 4.72, y: 5.35, lihat: [[-6, -18, 2.2]] },
  { r: 'keluarga', x: 8.75, y: 4.15, lihat: [[-125, -4, 3.4], [-88, 14, 2.6]] },
  { r: 'makan', x: 10.55, y: 5.05, lihat: [[36, -10, 3]] },
  { r: 'dapur', x: 10.72, y: 7.32, lihat: [[-72, -8, 3], [-118, -6, 2.2]] },
  { r: 'timur', x: 14.9, y: 4.95, lihat: [[-90, -6, 1.8]] },
  { r: 'utama', x: 16.9, y: 3.35, lihat: [[118, -14, 3.2], [190, -4, 2.6]] },
  { r: 'cuci', x: 15.75, y: 6.25, lihat: [[58, -6, 3]] },
  { r: 'mandi', x: 16.78, y: 7.1, lihat: [[-90, -14, 3], [-140, -8, 2.2]] },
  { r: 'engawa', x: 13.3, y: -.66, lihat: [[176, -6, 3], [98, -4, 2.8]] },
  { r: 'taman', x: 12.6, y: -9.2, lihat: [[8, 0, 3.6], [-62, -4, 2.8]] },
];
