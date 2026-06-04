# 3 Prinsip Recursive Self-Improvement (RSI)

## Prinsip 1: The Loop (Closed-Loop Continuum)

Inti dari RSI adalah siklus tertutup empat langkah yang berjalan terus-menerus:

```
┌──────────────────────────────────────────────────┐
│                                                    │
│   COLLECT → EVALUATE → IMPROVE → VERIFY           │
│      ↑                                      │     │
│      └──────────────────────────────────────┘     │
│                                                    │
└──────────────────────────────────────────────────┘
```

### Detail Setiap Langkah

| Langkah | Deskripsi | Output |
|---------|-----------|--------|
| **COLLECT** | Mengumpulkan data dari session log, error log, metrik performa | Raw data report |
| **EVALUATE** | Membandingkan dengan baseline, mendeteksi pola error dan anomali | Gap analysis + prioritas |
| **IMPROVE** | Menghasilkan patch/kode/perbaikan berdasarkan prioritas | Patch proposal |
| **VERIFY** | Menguji patch, membandingkan metrik sebelum-sesudah | Decision (PASS/FAIL/SKIP) |

Setiap output **VERIFY** menjadi input **COLLECT** berikutnya. Inilah yang membuat sistem ini *recursive* — improvement berlapis yang terus-menerus.

---

## Prinsip 2: Multi-Layer Recursion

RSI bekerja di tiga lapisan (layer) yang berjalan secara simultan:

### L1: Micro Loop (Per-Task / Realtime)
- **Trigger:** Error saat task berjalan
- **Aksi:** Retry dengan parameter berbeda, fix argumen, fallback strategy
- **Waktu:** Milidetik hingga detik
- **Contoh:** Agent gagal parsing JSON → retry dengan parser berbeda → sukses

### L2: Meso Loop (Per-Sesi / Harian)
- **Trigger:** Akumulasi data dari micro loop selama sesi/hari
- **Aksi:** Analisis pola error, update prompt, update knowledge base, koreksi kode
- **Waktu:** Menit (cron harian)
- **Contoh:** Pola error "TypeError: X is not a function" muncul 20x hari ini → prompt diperbaiki dengan instruksi type checking

### L3: Macro Loop (Per-Minggu / Bulan)
- **Trigger:** Evaluasi strategis dari data meso loop
- **Aksi:** Pivot fitur, perubahan arsitektur, update SELF/MEMORY file
- **Waktu:** Jam (cron mingguan/bulanan)
- **Contoh:** Akurasi turun 5% dalam seminggu → evaluasi strategi → ganti approach

### Visualisasi Multi-Layer

```
L3 Macro ──────────────────────────────────────────────
         │         │         │         │         │
         ▼         ▼         ▼         ▼         ▼
L2 Meso  ├─────┬──────┼──┬──────┼──┬──────┼──┬──────┤
         │  │  │  │   │  │  │   │  │  │   │  │  │   │
         ▼  ▼  ▼  ▼   ▼  ▼  ▼   ▼  ▼  ▼   ▼  ▼  ▼   ▼
L1 Micro ├┬─┬┬─┬┬─┬┬─┬┬─┬┬─┬┬─┬┬─┬┬─┬┬─┬┬─┬┬─┬┬─┬┬─┬┐
         └┴─┴┴─┴┴─┴┴─┴┴─┴┴─┴┴─┴┴─┴┴─┴┴─┴┴─┴┴─┴┴─┴┴─┴┘
```

---

## Prinsip 3: The Gate (Decision Gate)

Setiap improvement harus melewati gerbang keputusan:

```
                    ┌─────────────┐
                    │ Patch       │
                    │ Proposal    │
                    └──────┬──────┘
                           │
                           ▼
                    ┌─────────────┐
                    │ Run Tests   │
                    └──────┬──────┘
                           │
              ┌────────────┼────────────┐
              ▼            ▼            ▼
        ┌──────────┐ ┌──────────┐ ┌──────────┐
        │  PASS    │ │  FAIL    │ │  SAME    │
        │ (better) │ │ (worse)  │ │ (no Δ)   │
        └────┬─────┘ └────┬─────┘ └────┬─────┘
             │            │            │
             ▼            ▼            ▼
        ┌──────────┐ ┌──────────┐ ┌──────────┐
        │ Merge &  │ │ Rollback │ │ Skip     │
        │ New Base │ │ & Re-Eval │ │ (no-op)  │
        └──────────┘ └──────────┘ └──────────┘
```

### Aturan Gate

| Keputusan | Arti | Aksi |
|-----------|------|------|
| **PASS** | Metrik membaik ≥ threshold | Merge ke baseline baru, catat improvement |
| **FAIL** | Metrik memburuk | Rollback otomatis, catat sebagai failed experiment |
| **SAME** | Tidak ada perubahan signifikan | Skip, tidak mengubah baseline |

### Konfigurasi Gate
- **Auto-approve:** Melewati human review untuk perubahan minor
- **Require human:** Perubahan kritis butuh persetujuan manusia (misal: edit SELF/MEMORY)
- **Test command:** Perintah untuk menjalankan test suite sebelum gate
- **Auto-rollback:** Kembali ke baseline jika FAIL
