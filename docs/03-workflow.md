# Workflow RSI: Alur Kerja Detail

## Ringkasan

RSI memiliki tiga lapisan workflow yang berjalan secara simultan dengan interval berbeda. Setiap lapisan memiliki trigger, proses, dan output yang spesifik.

---

## L1: Micro Loop (Realtime)

### Trigger
Error terjadi saat agent menjalankan task.

### Alur

```
Task Error Terdeteksi
       │
       ▼
┌──────────────┐
│ COLLECT      │ ← Error details: type, message, stack trace, context
│ (Realtime)   │
└──────┬───────┘
       │
       ▼
┌──────────────┐
│ EVALUATE     │ ← Classify error: known pattern vs new pattern
│ (Realtime)   │
└──────┬───────┘
       │
       ▼
┌──────────────┐
│ IMPROVE      │ ← Generate fix: retry params, fallback, alternative tool
│ (Realtime)   │
└──────┬───────┘
       │
       ▼
┌──────────────┐
│ VERIFY       │ ← Apply fix, re-run task
│ (Realtime)   │
└──────┬───────┘
       │
    ┌──┴──┐
    │     │
  PASS  FAIL
    │     │
    │     └──→ Log error pattern untuk L2
    │
    └──→ Task sukses
```

### Contoh Real: Micro Loop Debug Error

**Skenario:** Agent gagal parsing JSON response dari API

1. **COLLECT:** `TypeError: Cannot read properties of undefined (reading 'data')` — response API kosong
2. **EVALUATE:** Pola ini sudah dikenal — API kadang return 200 dengan body kosong
3. **IMPROVE:** Retry dengan header `Accept: application/json` eksplisit + validasi response sebelum parse
4. **VERIFY:** Retry berhasil → data terisi → **PASS**

**Waktu:** 2-5 detik

---

## L2: Meso Loop (Harian)

### Trigger
Cron harian (misal: setiap jam 23:00)

### Alur

```
Cron Trigger (23:00 WIB)
       │
       ▼
┌──────────────┐
│ COLLECT      │ ← Aggregate semua data dari micro loop hari ini
│ (Daily)      │    Error logs, success/fail counts, response times
└──────┬───────┘
       │
       ▼
┌──────────────┐
│ EVALUATE     │ ← Bandingkan dengan baseline harian
│ (Daily)      │    Identifikasi pola error dominan
│              │    Hitung error rate trend (7-day moving avg)
└──────┬───────┘
       │
       ▼
┌──────────────┐
│ PRIORITIZE   │ ← Urutkan gap berdasarkan severity + frequency
│ (Daily)      │    High: >10% error rate, critical path
│              │    Medium: 5-10%, non-critical
│              │    Low: <5%, minor improvements
└──────┬───────┘
       │
       ▼
┌──────────────┐
│ IMPROVE      │ ← Generate patch untuk top priority
│ (Daily)      │    Update prompt, kode, atau knowledge base
└──────┬───────┘
       │
       ▼
┌──────────────┐
│ VERIFY       │ ← Jalankan test suite
│ (Gate)       │    Bandingkan metrik before/after
└──────┬───────┘
       │
    ┌──┴──┬──────┐
    │     │      │
  PASS  FAIL  SAME
    │     │      │
    │     │      └── Skip
    │     │
    │     └──→ Rollback
    │           Catat failed experiment
    │
    └──→ Merge improvement
         Update baseline
         Update session log
```

### Contoh Real: Daily Improvement

**Skenario:** Analisis error harian menemukan pola

1. **COLLECT:** 150 task hari ini, 12 error (8%), 3 pola error dominan
2. **EVALUATE:** Pola #1 "KeyError: 'user_email'" muncul 5 kali — data user tidak konsisten
3. **PRIORITIZE:** High — mempengaruhi 40% failed tasks
4. **IMPROVE:** Update prompt: "Always verify user_email exists before accessing it. If missing, request user to provide it."
5. **VERIFY:** Test dengan 10 sample cases → 9/10 sukses → **PASS**
6. **MERGE:** Prompt baru jadi baseline, error rate turun dari 8% ke 3%

---

## L3: Macro Loop (Mingguan)

### Trigger
Cron mingguan (misal: setiap Minggu jam 20:00)

### Alur

```
Cron Trigger (Minggu 20:00)
       │
       ▼
┌──────────────┐
│ COLLECT      │ ← Aggregate data 7 hari terakhir
│ (Weekly)     │    Semua metrik, improvement history, gate stats
└──────┬───────┘
       │
       ▼
┌──────────────┐
│ EVALUATE     │ ← Strategis evaluation
│ (Weekly)     │    Apakah improvement rate membaik/memburuk?
│              │    Apakah ada pattern yang tidak tertangani?
│              │    Apakah arsitektur perlu diubah?
└──────┬───────┘
       │
       ▼
┌──────────────┐
│ RECOMMEND    │ ← Generate strategic recommendations
│ (Weekly)     │    - Pivot feature
│              │    - Update SELF/MEMORY files
│              │    - Change approach/strategy
│              │    - Add new tool/skill
└──────┬───────┘
       │
       ▼
┌──────────────┐
│ HUMAN REVIEW │ ← Butuh persetujuan manusia untuk perubahan strategis
│ (Gate+)      │
└──────┬───────┘
       │
    ┌──┴──┐
    │     │
  APPROVED  REJECTED
    │        │
    │        └──→ Skip, reevaluate next week
    │
    └──→ Implement strategic changes
         Update baseline
         Generate weekly report
```

### Contoh Real: Weekly Strategic Review

**Skenario:** Review mingguan Hermes Agent

1. **COLLECT:** 7 hari data: 1050 tasks, 89% success rate, 42 improvements applied
2. **EVALUATE:** Success rate turun dari 92% ke 89% minggu ini. Pola: error meningkat pada tasks yang butuh web search.
3. **RECOMMEND:** Tools web search perlu diupdate — API rate limiting menyebabkan timeout
4. **HUMAN REVIEW:** Bang Dadan setujui rekomendasi
5. **IMPLEMENT:** Tambah caching layer untuk web search, update retry strategy
6. **RESULT:** Minggu berikutnya success rate kembali ke 93%

---

## Trigger & Jadwal Default

| Layer | Interval | Trigger | Jadwal Default |
|-------|----------|---------|----------------|
| L1 Micro | Realtime | Error/exception | Setiap ada error |
| L2 Meso | Harian | Cron | 23:00 WIB setiap hari |
| L3 Macro | Mingguan | Cron | Minggu 20:00 WIB |

### Penjadwalan yang Tepat

- **High traffic agent:** L2 setiap 6 jam, L3 setiap 3 hari
- **Low traffic agent:** L2 setiap hari, L3 setiap minggu (default)
- **Critical system:** L2 setiap 1 jam, L3 setiap hari

---

## Format Session Log

Setiap siklus RSI dicatat dalam session log:

```markdown
# RSI Session Log — 2025-06-05

## Ringkasan
- Tasks processed: 150
- Success: 138 (92%)
- Failed: 12 (8%)
- Improvements applied: 3

## Error Patterns
| Pattern | Count | Severity | Resolved |
|---------|-------|----------|----------|
| KeyError: user_email | 5 | High | YES |
| Timeout: API rate limit | 4 | Medium | YES |
| ValueError: invalid date | 3 | Low | NO |

## Improvements Applied
1. **Patch-001:** Updated prompt for user_email validation → PASS
2. **Patch-002:** Added retry with exponential backoff for API calls → PASS
3. **Patch-003:** Added date format validation → SAME (skipped)

## Gate Stats
- PASS: 2
- FAIL: 0
- SAME: 1
- Total improvements: 3

## Notes
- Error rate turun dari 8% ke 3% setelah patch 1 & 2
- Pattern ValueError masih belum selesai → pindah ke next cycle
```
