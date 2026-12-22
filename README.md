# Quickselect Iteratif vs Rekursif: Top-K Pengiriman Makanan

Tugas Besar Analisis Kompleksitas Algoritma (AKA), Kelompok 43
Kelas DS-49-01, Telkom University, Semester Ganjil 2026/2027

## Deskripsi
Program ini mencari **Top-K pengiriman tercepat** dan **terlambat** dari data waktu
pengiriman makanan tanpa mengurutkan seluruh data. Algoritma yang dipakai adalah
Quickselect dengan pivot acak dan three-way partition, dalam dua versi
(iteratif dan rekursif). Kedua versi dibandingkan secara teoretis (kompleksitas)
dan empiris (running time).

## Dataset
[Food Delivery Time (Kaggle)](https://www.kaggle.com/datasets/willianoliveiragibin/food-delivery-time)
- Berkas: `Food_Time.csv` (10.000 baris, 17 kolom)
- Kolom yang dipakai: `ID` dan `TARGET` (waktu pengiriman)
- Setelah pembersihan data tersisa 9.040 data valid (aturan cleaning dijelaskan di laporan)

## Fitur
1. Menu utama di terminal
2. Pilihan algoritma iteratif atau rekursif
3. Input ukuran data (n), nilai K, dan mode tercepat/terlambat
4. Tabel perbandingan running time (disimpan ke `hasil_benchmark.csv`)
5. Grafik perbandingan (disimpan ke `grafik_benchmark.png`)

## Cara Menjalankan
```bash
pip install pandas matplotlib
python quickselect_food_delivery.py
```
Pastikan `Food_Time.csv` berada di folder yang sama dengan program.

## Ringkasan Hasil
| Kasus | Waktu | Ruang iteratif | Ruang rekursif |
|---|---|---|---|
| Terbaik | Θ(n) | O(1) | O(1) |
| Rata-rata | Θ(n) | O(1) | O(log n) |
| Terburuk | Θ(n²) | O(1) | O(n) |

Kasus terbaik dan terburuk berasal dari analisis teoretis. Pada pengujian
(K = 100, mode tercepat, n = 100 sampai 9.040, 30 pengulangan), running time
kedua versi hampir sama dan naik mendekati linear.

## Struktur Repo
- `quickselect_food_delivery.py`: program utama
- `Food_Time.csv`: dataset
- `hasil_benchmark.csv`, `grafik_benchmark.png`: hasil benchmark
- `Laporan_Akhir_AKA_Quickselect.docx`: laporan

## Anggota
- Kadek Adikananda Esaputra (103052500070)
- Marco Syahin Maulana Mafau (103052500097)
