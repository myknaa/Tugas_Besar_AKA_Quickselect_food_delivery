import sys
import time

import pandas as pd

# Program utama dipakai apa adanya (tidak diubah).
from quickselect_food_delivery import quickselect_iterative, quickselect_recursive

sys.setrecursionlimit(5000)  # jaga-jaga untuk rekursi pada worst case

K = 100                      # nilai K tetap
SIZES = [100, 300, 500, 750]
REPEATS = 30


# Pengganti random.Random supaya pivot bisa ditentukan sendiri.
# partition() hanya memanggil rng.randint(left, right).
class PivotTetap:
    def __init__(self, aturan):
        self.aturan = aturan

    def randint(self, left, right):
        return self.aturan(left, right)


def buat_data(n):
    # Data terurut naik dan unik: (ID, TARGET) = (1, 1.0), (2, 2.0), ...
    return [(str(i), float(i)) for i in range(1, n + 1)]


def ukur(algoritma, n, aturan_pivot):
    # Mengembalikan rata-rata running time (ms) dari REPEATS kali jalan.
    target = K - 1                      # mode tercepat
    total = 0
    for _ in range(REPEATS):
        data = buat_data(n)
        rng = PivotTetap(aturan_pivot)
        start = time.perf_counter()
        if algoritma == "iteratif":
            quickselect_iterative(data, 0, n - 1, target, rng)
        else:
            quickselect_recursive(data, 0, n - 1, target, rng)
        end = time.perf_counter()
        total += (end - start) * 1000
        # Cek hasil: K data pertama harus berisi nilai 1 sampai K.
        assert sorted(x[1] for x in data[:K]) == [float(i) for i in range(1, K + 1)]
    return total / REPEATS


# Best case : pivot selalu tepat di indeks target -> hanya 1 kali partisi.
# Worst case: pivot selalu elemen terbesar (paling kanan) -> tiap partisi
#             hanya menyisihkan 1 elemen.
kasus = {
    "Best case": lambda left, right: K - 1,
    "Worst case": lambda left, right: right,
}

hasil = []
for nama, aturan in kasus.items():
    print(f"\n=== {nama} (K = {K}, pengulangan = {REPEATS}, satuan ms) ===")
    print(f"{'Input Size':>12} {'Iteratif':>15} {'Rekursif':>15}")
    print("-" * 44)
    for n in SIZES:
        t_iter = ukur("iteratif", n, aturan)
        t_rek = ukur("rekursif", n, aturan)
        hasil.append([nama, n, t_iter, t_rek])
        print(f"{n:>12} {t_iter:>15.6f} {t_rek:>15.6f}")

tabel = pd.DataFrame(hasil, columns=["Kasus", "Input Size", "Iteratif (ms)", "Rekursif (ms)"])
tabel.to_csv("hasil_benchmark_best_worst.csv", index=False)
print("\nTabel disimpan ke hasil_benchmark_best_worst.csv")
