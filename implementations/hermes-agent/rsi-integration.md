# RSI Integration: Hermes Agent

## Latar Belakang

Hermes Agent adalah AI agent yang dikembangkan oleh Nous Research untuk membantu berbagai tugas sehari-hari. Hermes beroperasi dengan:
- **SOUL.md:** File identitas dan kepribadian agent
- **MEMORY.md:** File memori dan knowledge base
- **Skills:** Kemampuan spesifik yang bisa dipanggil

RSI diintegrasikan ke Hermes Agent melalui SIA (Self-Improving AI) skill — kemampuan khusus yang memungkinkan agent menganalisis error dan memperbaiki dirinya sendiri.

---

## Arsitektur RSI di Hermes Agent

```
┌─────────────────────────────────────────────────────────────┐
│                    HERMES AGENT                              │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐   │
│  │                    SOUL.md                            │   │
│  │  "Aku adalah Hermes, asisten AI yang terus belajar   │   │
│  │   dan memperbaiki diri setiap hari."                  │   │
│  └──────────────────────────────────────────────────────┘   │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐   │
│  │                    MEMORY.md                          │   │
│  │  Knowledge base: lessons learned, patterns, fixes    │   │
│  └──────────────────────────────────────────────────────┘   │
│                                                              │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐      │
│  │ Skill:   │ │ Skill:   │ │ Skill:   │ │ SIA Skill│      │
│  │ Research │ │ Code Gen │ │ ...      │ │ (RSI)    │      │
│  └──────────┘ └──────────┘ └──────────┘ └────┬─────┘      │
│                                                │            │
│  ┌─────────────────────────────────────────────┴─────────┐  │
│  │              RSI ENGINE (via SIA Skill)                │  │
│  │  ┌──────┐  ┌──────┐  ┌──────┐  ┌──────┐              │  │
│  │  │COLLECT│→│EVALUATE│→│IMPROVE│→│VERIFY│              │  │
│  │  │(L1/L2)│  │(L2)   │  │(L2/L3)│  │(Gate)│              │  │
│  │  └──────┘  └──────┘  └──────┘  └──────┘              │  │
│  └────────────────────────────────────────────────────────┘  │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐   │
│  │              STORAGE                                   │   │
│  │  ~/.hermes/state.db   ~/.hermes/memory/              │   │
│  │  session_logs/        error_patterns/               │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

---

## SIA (Self-Improving AI) Skill

SIA adalah skill khusus yang memungkinkan Hermes melakukan RSI. Skill ini memiliki akses untuk:

### 1. Membaca Session DB
```python
# collect.py akan membaca state.db untuk mendapatkan
# data task terakhir: apa yang dikerjakan, error apa yang terjadi
```

### 2. Menganalisis Error Patterns
```python
# evaluate.py akan mengelompokkan error berdasarkan pola
# dan membandingkannya dengan knowledge base yang sudah ada
```

### 3. Memperbaiki Source of Error
- **Update SOUL.md** — jika identitas/peran perlu disesuaikan
- **Update MEMORY.md** — tambahkan lessons learned baru
- **Update prompt** — perbaiki instruksi untuk task tertentu
- **Update kode skill** — fix bug di skill Python

### 4. Decision Gate — Human Review
Perubahan kritis (edit SOUL.md, hapus MEMORY) harus melewati **Bang Dadan** (human supervisor).

---

## Contoh Siklus RSI Hermes

### Micro Loop (Realtime)

**Skenario:** User minta Hermes analisis file CSV

1. **Task:** "Tolong analisis file data.csv"
2. **Error:** `FileNotFoundError: data.csv tidak ditemukan di path /home/user/`
3. **COLLECT:** Error detail + context task
4. **EVALUATE:** Ini error umum — user sering lupa kasih path lengkap
5. **IMPROVE:** Tanyakan path lengkap ke user
6. **VERIFY:** User kasih path → file ditemukan → **PASS**

### Meso Loop (Harian)

**Skenario:** Cron midnight menjalankan SIA Light Check

1. **COLLECT:** Agregasi semua error session hari ini
```
Total: 45 tasks, 5 errors (11.1%)
Pattern: 3x "Command 'python' not found" - user minta run Python
        2x "ModuleNotFoundError" - library belum diinstall
```
2. **EVALUATE:** Pola error #1 dominan — user sering minta jalanin Python, tapi Hermes tidak punya akses shell Python
3. **IMPROVE:** Tambah catatan di MEMORY.md:
```markdown
## Lesson: Python Execution
Ketika user minta menjalankan script Python:
1. Check dulu apakah environment Python tersedia
2. Jika tidak, beri instruksi untuk install Python
3. Jangan langsung asumsikan shell bisa jalan
```
4. **VERIFY:** Test dengan sample case → **PASS**
5. **MERGE:** MEMORY.md diupdate

### Macro Loop (Mingguan)

**Skenario:** SIA Deep Review mingguan

1. **COLLECT:** Data 7 hari: 350 tasks, 89% success rate
2. **EVALUATE:** 
   - Success rate turun dari 93% ke 89%
   - Pola: error meningkat pada task research/web search
   - Akar masalah: API rate limiting dari sumber web
3. **RECOMMEND:** Tambah caching layer untuk web search, ubah retry strategy
4. **GATE:** Kirim rekomendasi ke Bang Dadan
5. **APPROVED:** Bang Dadan setujui
6. **IMPLEMENT:** Update SIA skill dengan caching logic

---

## Isolasi Konteks (RBAC)

Hermes Agent melayani multiple user. RSI harus memastikan bahwa:

```
┌─────────────────────────────────────────────┐
│             HERMES AGENT                     │
├────────────┬────────────┬────────────────────┤
│  User A    │  User B    │  System Level      │
│  (context) │  (context) │  (global)          │
├────────────┼────────────┼────────────────────┤
│  Task      │  Task      │  SOUL.md           │
│  History   │  History   │  MEMORY.md         │
│  Errors    │  Errors    │  Skills            │
│  Lessons   │  Lessons   │  Config            │
└────────────┴────────────┴────────────────────┘
```

**Aturan:**
- Error User A → improvement untuk User A (tidak mempengaruhi User B)
- Error sistem → improvement untuk semua user
- SOUL.md/MEMORY.md update → butuh human review (Bang Dadan)

---

## Background Work Mode

Hermes Agent dirancang untuk selalu online:
- **Siang hari:** Melayani chat user
- **Malam hari (23:00):** SIA Light Check (L2 Meso) — berjalan di background
- **Minggu (20:00):** SIA Deep Review (L3 Macro) — berjalan di background

SIA berjalan di background tanpa mengganggu layanan chat. Jika ada improvement kritis yang perlu approval, SIA akan:
1. Menyelesaikan improvement yang bisa auto-approve
2. Menyimpan rekomendasi yang butuh human review
3. Melanjutkan layanan chat seperti biasa

---

## Cron Setup

Lihat [cron-setup.yaml](cron-setup.yaml) untuk konfigurasi jadwal lengkap.
Lihat [example-output.md](example-output.md) untuk contoh output nyata dari siklus RSI Hermes.
