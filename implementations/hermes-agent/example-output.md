# Example Output: RSI Cycle pada Hermes Agent

Berikut adalah contoh output nyata dari siklus RSI yang dijalankan oleh Hermes Agent.

---

## Contoh 1: Micro Loop — Real-time Error Recovery

### Input (dari user)
> "Tolong baca file /home/user/report.pdf dan ringkas isinya"

### Error Terdeteksi (Realtime)
```
ERROR: PyPDF2.errors.PdfReadError: File has not been decrypted
File: /home/user/report.pdf (password protected)
```

### COLLECT Output
```json
{
  "error_type": "PdfReadError",
  "error_message": "File has not been decrypted",
  "task": "read_pdf",
  "context": {
    "file_path": "/home/user/report.pdf",
    "user_intent": "ringkas isi PDF",
    "tools_used": ["read_file", "PyPDF2"]
  },
  "timestamp": "2025-06-05T14:30:22Z"
}
```

### EVALUATE Output
```json
{
  "pattern_match": "known",
  "pattern_name": "password_protected_pdf",
  "frequency_24h": 2,
  "suggested_fix": "ask_user_for_password",
  "priority": "medium"
}
```

### IMPROVE Output
Hermes merespon user:
> "File PDF ini dilindungi password. Bisakah Anda memberikan password untuk membukanya?"

### VERIFY Output
- User memberikan password
- PDF berhasil dibaca
- **PASS** — task selesai dengan sukses

---

## Contoh 2: Meso Loop — Daily Improvement

### Scheduled: SIA Light Check (23:00 WIB)

### COLLECT — Data Harian
```json
{
  "date": "2025-06-05",
  "total_tasks": 87,
  "success": 78,
  "failed": 9,
  "error_rate": 0.103,
  "error_patterns": [
    {
      "pattern": "ModuleNotFoundError: No module named 'pandas'",
      "count": 4,
      "severity": "high",
      "first_seen": "2025-05-30",
      "trend": "increasing"
    },
    {
      "pattern": "KeyError: 'email' in user data",
      "count": 3,
      "severity": "medium",
      "first_seen": "2025-06-03",
      "trend": "stable"
    },
    {
      "pattern": "TimeoutError: API request timed out",
      "count": 2,
      "severity": "low",
      "first_seen": "2025-06-05",
      "trend": "new"
    }
  ]
}
```

### EVALUATE — Gap Analysis
```json
{
  "baseline_error_rate": 0.07,
  "current_error_rate": 0.103,
  "delta": "+0.033",
  "status": "alert",
  "top_priority": {
    "pattern": "ModuleNotFoundError: No module named 'pandas'",
    "severity": "high",
    "why": "Trend meningkat, 4 kejadian hari ini, blokir data analysis tasks"
  },
  "recommendation": "Tambah instruksi check library availability di prompt"
}
```

### IMPROVE — Patch Proposal
```diff
--- a/memory/lessons.md
+++ b/memory/lessons.md
@@ -10,3 +10,11 @@
 ## Lesson: File Not Found
 When user asks to read a file, always verify the path exists first.
 
+## Lesson: Python Library Check
+Before running Python code that requires external libraries:
+1. Check if the library is installed: `python3 -c "import <library>"`
+2. If not installed, inform user and suggest installation command
+3. Do NOT assume libraries are available — always verify
+
+Common libraries to check: pandas, numpy, matplotlib, requests, beautifulsoup4
```

### VERIFY — Gate Decision
```json
{
  "patch_id": "meso-2025-06-05-001",
  "decision": "PASS",
  "confidence": 0.92,
  "before_expected_error_rate": 0.103,
  "after_expected_error_rate": 0.06,
  "test_results": {
    "tests_passed": 12,
    "tests_failed": 0,
    "regression": false
  }
}
```

### Final Session Log (segmen)
```markdown
# RSI Session Log — 2025-06-05
## Ringkasan
- Tasks: 87, Success: 78 (89.7%), Failed: 9 (10.3%)
- Improvements applied: 1 (meso-2025-06-05-001)
- Gate result: PASS ✅
```

---

## Contoh 3: Macro Loop — Weekly Strategic Review

### Scheduled: SIA Deep Review (Minggu, 20:00 WIB)

### Weekly Report
```markdown
# Weekly RSI Report — W23 (2025-06-02 to 2025-06-08)

## Metrik Mingguan
| Metrik | W22 | W23 | Delta | Status |
|--------|-----|-----|-------|--------|
| Tasks | 420 | 487 | +16% | 📈 |
| Success Rate | 91.2% | 89.7% | -1.5% | ⚠️ |
| Error Rate | 8.8% | 10.3% | +1.5% | ⚠️ |
| Avg Response | 1.2s | 1.4s | +0.2s | ⚠️ |
| Improvements | 5 | 7 | +40% | ✅ |
| Gate PASS Rate | 83% | 88% | +5% | ✅ |

## Analisis
Success rate turun 1.5% minggu ini. Penyebab utama:
1. **Web Search Tasks:** 40% dari total error — API rate limiting
2. **Data Analysis Tasks:** 30% dari total error — library issues
3. **File Operations:** 20% dari total error — path/permission issues

## Rekomendasi Strategis
1. **Prioritas Tinggi:** Implementasi caching untuk web search
2. **Prioritas Sedang:** Auto-detect dan install library Python
3. **Prioritas Rendah:** Refactor file operation error messages

## Human Review Required
Rekomendasi #1 (caching) butuh persetujuan Bang Dadan:
- Mengubah arsitektur web search tool
- Menambah dependency (redis atau file cache)
- Estimated impact: -50% TimeoutError pada web search
```

### Human Review (Bang Dadan)
> **APPROVED** — Setujui implementasi caching untuk web search. Mulai dengan simple file cache dulu.

### Implementation
Setelah approval, Hermes mengimplementasikan caching layer di tool web search.

---

## Format Output File

Setiap siklus RSI menghasilkan file di direktori berikut:

```
logs/
├── collect/
│   └── 2025-06-05.json          # Raw data collected
├── evaluate/
│   └── 2025-06-05.json          # Gap analysis
├── improve/
│   ├── patch-2025-06-05-001.diff # Patch file
│   └── patch-2025-06-05-001.json # Patch metadata
├── gate/
│   └── 2025-06-05.json          # Gate decision
└── sessions/
    └── 2025-06-05.md            # Session log lengkap
```
