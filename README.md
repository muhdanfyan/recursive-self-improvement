# Recursive Self-Improvement (RSI) Framework

> *"AI yang memperbaiki dirinya sendiri, setiap hari."*

Framework untuk membangun AI agent yang secara kontinu belajar dari kesalahan, memperbaiki performa, dan meningkatkan kemampuannya — tanpa intervensi manual setiap saat.

---

## Filosofi

Seperti seorang manusia yang semakin mahir dengan pengalaman, AI agent seharusnya juga semakin baik seiring waktu. RSI adalah sistem yang memungkinkan hal itu terjadi secara otomatis, terstruktur, dan aman.

**Dari error ke improvement. Dari improvement ke mastery. Setiap hari.**

---

## 3 Prinsip Utama

### 1. The Loop (Closed-Loop Continuum)
Setiap agent menjalankan siklus **COLLECT → EVALUATE → IMPROVE → VERIFY** secara terus-menerus. Output dari VERIFY menjadi input untuk COLLECT berikutnya. Inilah yang membuat sistem ini *recursive*.

### 2. Multi-Layer Recursion
Improvement terjadi di tiga lapisan sekaligus:
- **L1 Micro Loop** — realtime, per-task (error → retry → fix)
- **L2 Meso Loop** — harian, pola error (analisis → update knowledge)
- **L3 Macro Loop** — mingguan/bulanan, strategi (evaluasi → pivot arsitektur)

### 3. The Gate (Decision Gate)
Setiap perubahan harus melewati gerbang keputusan:
- **PASS** → perubahan disetujui, jadi baseline baru
- **FAIL** → rollback, evaluasi ulang
- **SAME** → skip, tidak ada regresi

---

## Mulai Cepat

```bash
# Clone repository
git clone https://github.com/muhdanfyan/recursive-self-improvement.git
cd recursive-self-improvement

# Setup menggunakan template konfigurasi
cp templates/rsi-config.yaml ./my-rsi-config.yaml
# Edit sesuai kebutuhan

# Jalankan skrip collection
python3 scripts/collect.py --config my-rsi-config.yaml
```

Lihat [implementasi Hermes Agent](implementations/hermes-agent/rsi-integration.md) untuk contoh konkret.

---

## Siapa yang Butuh Framework Ini?

| Peran | Manfaat |
|-------|---------|
| **AI Engineer** | Framework untuk系统的 self-improvement agent |
| **Peneliti AI** | Struktur eksperimen recursive learning |
| **Developer** | Panduan integrasi RSI ke agent yang sudah ada |
| **CTO/Technical Lead** | Visi arsitektur untuk AI production yang sustain |

---

## Struktur Repository

```
recursive-self-improvement/
├── README.md                  ← Kamu di sini
├── docs/                      ← Dokumentasi lengkap
│   ├── 01-principles.md       ← 3 Prinsip RSI
│   ├── 02-architecture.md     ← Arsitektur sistem
│   ├── 03-workflow.md         ← Alur kerja detail
│   ├── 04-metrics.md          ← Cara mengukur improvement
│   └── 05-case-studies.md     ← Studi kasus dunia nyata
├── schema/                    ← Diagram PlantUML
│   ├── rsi-loop.puml
│   ├── rsi-architecture.puml
│   └── decision-gate.puml
├── templates/                 ← Template konfigurasi
│   ├── rsi-config.yaml
│   ├── metrics-template.json
│   └── session-log-template.md
├── implementations/           ← Implementasi konkret
│   ├── hermes-agent/
│   │   ├── rsi-integration.md
│   │   ├── cron-setup.yaml
│   │   └── example-output.md
│   └── generic-agent/
│       ├── minimal-setup.md
│       └── custom-integration.md
├── scripts/                   ← Skrip Python untuk setiap layer
│   ├── collect.py
│   ├── evaluate.py
│   ├── improve.py
│   └── gate.py
└── examples/                  ← Data contoh
    ├── hermes-rsi-daily.json
    ├── error-pattern-analysis.json
    └── improvement-history.md
```

---

## Lisensi

MIT License — bebas digunakan, dimodifikasi, dan didistribusikan.

---

## Kontak & Kontribusi

Dibuat oleh [Muhdan Fyan](https://github.com/muhdanfyan) untuk ekosistem Sarjana Komputer Indonesia.

Kontribusi sangat diterima! Silakan buka issue atau pull request.
