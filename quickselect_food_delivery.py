import math
import random
import time
import re
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt


# 1. DATA CLEANING
def clean_target(value):
    value = str(value).strip()

    # Asumsi: 3.816.666.667 berarti 38.16666667.
    # Hanya terapkan pada pola 1.234.567.890 (10 digit).
    if re.fullmatch(r"[0-9]\.[0-9]{3}\.[0-9]{3}\.[0-9]{3}", value):
        value = value.replace(".", "")
        value = value[:2] + "." + value[2:]

    try:
        number = float(value)
        if math.isfinite(number) and number > 0:
            return number
    except ValueError:
        pass

    return None


def load_data(filename):
    df = pd.read_csv(filename, dtype={"ID": str, "TARGET": str})
    total = len(df)

    df["TARGET"] = df["TARGET"].apply(clean_target)
    df = df.dropna(subset=["ID", "TARGET"])
    df = df[df["ID"].str.strip() != ""]

    # Simpan ID dan waktu pengiriman sebagai tuple.
    data = list(zip(df["ID"], df["TARGET"]))

    print("\n=== DATASET ===")
    print("Data awal  :", total)
    print("Data valid :", len(data))
    print("Data dibuang:", total - len(data))
    return data


# 2. PARTITION (digunakan kedua algoritma)
def partition(data, left, right, rng):
    pivot = data[rng.randint(left, right)][1]
    low = left
    i = left
    high = right

    # Kelompok kiri < pivot, tengah == pivot, kanan > pivot.
    while i <= high:
        if data[i][1] < pivot:
            data[low], data[i] = data[i], data[low]
            low += 1
            i += 1
        elif data[i][1] > pivot:
            data[i], data[high] = data[high], data[i]
            high -= 1
        else:
            i += 1

    return low, high


# 3. QUICKSELECT ITERATIF
def quickselect_iterative(data, left, right, target, rng):
    while left < right:
        low, high = partition(data, left, right, rng)

        if target < low:
            right = low - 1
        elif target > high:
            left = high + 1
        else:
            return


# 4. QUICKSELECT REKURSIF
def quickselect_recursive(data, left, right, target, rng):
    if left >= right:
        return

    low, high = partition(data, left, right, rng)

    if target < low:
        quickselect_recursive(data, left, low - 1, target, rng)
    elif target > high:
        quickselect_recursive(data, high + 1, right, target, rng)


# 5. MENCARI TOP-K DAN MENGUKUR RUNNING TIME
def top_k(data, k, mode, algorithm, seed=42):
    # Copy agar data asli tidak berubah.
    arr = data.copy()
    rng = random.Random(seed)
    n = len(arr)

    if mode == "1":
        target = k - 1       # K tercepat
    else:
        target = n - k       # K terlambat

    # Timer hanya mengukur algoritma Quickselect.
    start = time.perf_counter()

    if algorithm == "1":
        quickselect_iterative(arr, 0, n - 1, target, rng)
    else:
        quickselect_recursive(arr, 0, n - 1, target, rng)

    end = time.perf_counter()

    if mode == "1":
        result = arr[:k]
    else:
        result = arr[n-k:]

    running_time = (end - start) * 1000  # milidetik
    return result, running_time


# 6. INPUT DAN OUTPUT TERMINAL
def input_number(message, minimum, maximum):
    while True:
        try:
            value = int(input(message))
            if minimum <= value <= maximum:
                return value
        except ValueError:
            pass
        print(f"Masukkan angka antara {minimum} dan {maximum}.")


def choose_mode():
    print("\n1. Pengiriman tercepat")
    print("2. Pengiriman terlambat")
    return str(input_number("Pilih: ", 1, 2))


def show_result(data, algorithm):
    n = input_number(f"Ukuran input (1-{len(data)}): ", 1, len(data))
    k = input_number(f"Nilai K (1-{n}): ", 1, n)
    mode = choose_mode()
    sample = random.Random(42).sample(data, n)
    result, running_time = top_k(sample, k, mode, algorithm)

    print("\n=== HASIL TOP-K ===")
    print(f"{'ID':<15} {'TARGET':>15}")
    print("-" * 31)
    for delivery_id, target in result:
        print(f"{delivery_id:<15} {target:>15.8f}")

    print("\nUkuran input :", n)
    print("Nilai K      :", k)
    print(f"Running time : {running_time:.6f} ms")
    print("Catatan: hasil Top-K belum diurutkan.")


# 7. BENCHMARK ITERATIF VS REKURSIF
def benchmark(data):
    max_n = input_number(f"Input maksimum (1-{len(data)}): ", 1, len(data))
    k = input_number(f"Nilai K tetap (1-{max_n}): ", 1, max_n)
    mode = choose_mode()
    repeats = 30

    # Hanya gunakan ukuran input yang tersedia dan n >= K.
    sizes = [10, 100, 500, 1000, 2000, 3000, 5000, 7500, 10000, max_n]
    sizes = sorted(set(n for n in sizes if k <= n <= max_n))

    results = []
    sampler = random.Random(42)

    print("\n=== PERBANDINGAN RUNNING TIME ===")
    print(f"K = {k}, pengulangan = {repeats}, satuan ms")
    print(f"{'Input Size':>12} {'Iteratif':>15} {'Rekursif':>15}")
    print("-" * 44)

    for n in sizes:
        total_iter = 0
        total_rec = 0

        for trial in range(repeats):
            sample = sampler.sample(data, n)

            # Data dan seed pivot sama untuk kedua algoritma.
            # Urutan eksekusi bergantian untuk mengurangi bias urutan.
            if trial % 2 == 0:
                _, t_iter = top_k(sample, k, mode, "1", trial)
                _, t_rec = top_k(sample, k, mode, "2", trial)
            else:
                _, t_rec = top_k(sample, k, mode, "2", trial)
                _, t_iter = top_k(sample, k, mode, "1", trial)

            total_iter += t_iter
            total_rec += t_rec

        avg_iter = total_iter / repeats
        avg_rec = total_rec / repeats
        results.append([n, avg_iter, avg_rec])
        print(f"{n:>12} {avg_iter:>15.6f} {avg_rec:>15.6f}")

    table = pd.DataFrame(results, columns=["Input Size", "Iteratif (ms)", "Rekursif (ms)"])
    table.to_csv("hasil_benchmark.csv", index=False)
    print("\nTabel disimpan ke hasil_benchmark.csv")
    return table, k, mode


# 8. VISUALISASI GRAFIK
def show_graph(table, k, mode):
    label = "Tercepat" if mode == "1" else "Terlambat"
    plt.figure(figsize=(9, 5))
    plt.plot(table["Input Size"], table["Iteratif (ms)"], marker="o", label="Iteratif")
    plt.plot(table["Input Size"], table["Rekursif (ms)"], marker="s", label="Rekursif")
    plt.xlabel("Input Size (n)")
    plt.ylabel("Rata-rata Running Time (ms)")
    plt.title(f"Quickselect Iteratif vs Rekursif | Top-{k} {label}")
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig("grafik_benchmark.png", dpi=200)
    print("Grafik disimpan ke grafik_benchmark.png")
    plt.show()
    plt.close()


# 9. MENU UTAMA
def main():
    filename = Path(__file__).with_name("Food_Time.csv")

    try:
        data = load_data(filename)
    except (FileNotFoundError, KeyError) as error:
        print("Dataset atau kolom ID/TARGET tidak ditemukan:", error)
        return

    if not data:
        print("Tidak ada data valid.")
        return

    table = None

    while True:
        print("\n======================================")
        print("       FOOD DELIVERY QUICKSELECT")
        print("======================================")
        print("1. Quickselect Iteratif")
        print("2. Quickselect Rekursif")
        print("3. Perbandingan Running Time")
        print("4. Visualisasi Grafik")
        print("0. Keluar")

        choice = input("Pilih menu: ")

        if choice == "1" or choice == "2":
            show_result(data, choice)
        elif choice == "3":
            table, k, mode = benchmark(data)
        elif choice == "4":
            if table is None:
                print("Jalankan menu 3 terlebih dahulu.")
            else:
                show_graph(table, k, mode)
        elif choice == "0":
            print("Program selesai.")
            break
        else:
            print("Pilihan tidak valid.")


if __name__ == "__main__":
    main()
