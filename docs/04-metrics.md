# Metrics: Cara Mengukur Improvement

## Filosofi Metrik

"Jika tidak bisa diukur, tidak bisa diperbaiki." — Peter Drucker

RSI menggunakan metrik kuantitatif untuk:
1. Mengetahui apakah sistem benar-benar membaik
2. Mengidentifikasi area yang perlu improvement
3. Memvalidasi bahwa perubahan tidak menyebabkan regresi

---

## Metrik Utama

### 1. Error Rate Trend

```
Error Rate = Jumlah Error / Total Tasks × 100%
```

**Target:** Menurun setiap minggu (idealnya < 5%)

| Level | Error Rate | Status |
|-------|------------|--------|
| Excellent | < 2% | Hijau |
| Good | 2-5% | Kuning |
| Fair | 5-10% | Oranye |
| Poor | > 10% | Merah |

**Cara hitung:** Moving average 7 hari untuk menghilangkan noise harian.

### 2. Success Rate per Task Tier

```
Success Rate Tier X = Successful Tasks Tier X / Total Tasks Tier X × 100%
```

Task dikelompokkan berdasarkan tier kesulitan:
- **Tier 1:** Simple (read file, format text) — target: 99%
- **Tier 2:** Medium (API calls, data processing) — target: 95%
- **Tier 3:** Complex (multi-step reasoning, tool chaining) — target: 85%

### 3. Time-to-Resolve (TTR)

```
TTR Rata-rata = Total Resolution Time / Jumlah Error Resolved
```

Waktu rata-rata dari error terdeteksi hingga resolved.
- **L1 (Micro):** < 30 detik
- **L2 (Meso):** < 24 jam
- **L3 (Macro):** < 1 minggu

### 4. Knowledge Base Growth

```
KB Growth = (KB Entries End - KB Entries Start) / KB Entries Start × 100%
```

Seberapa cepat knowledge base bertambah:
- **Healthy growth:** 5-15% per minggu (fase awal)
- **Mature growth:** 1-3% per minggu (fase stabil)
- **Stagnant:** < 1% — tanda perlu eksplorasi task baru

### 5. Gate Pass/Fail Ratio

```
Gate Success Rate = Total PASS / (Total PASS + Total FAIL) × 100%
```

Mengukur kualitas improvement yang diajukan.
- **Target:** > 80% PASS rate
- **Warning:** < 60% — improvement terlalu agresif atau evaluasi kurang ketat
- **Alert:** < 40% — sistem perlu di-tuning

---

## Dashboard Metrik

### Format Ideal (Time Series)

```
Week    Error Rate   Success Rate   Avg TTR (s)   KB Size   Gate PASS%
───     ──────────   ────────────   ───────────   ───────   ─────────
W1      12.3%        78.2%          45            142       75%
W2      9.8%         83.5%          32            158       80%
W3      7.1%         88.0%          28            179       82%
W4      5.4%         91.2%          22            195       85%
W5      3.8%         94.3%          18            210       88%
```

### Trending Visualization

```
Error Rate (7-day moving avg)
──────────────────────────────────────────────────
12% ┤█
10% ┤██
 8% ┤███
 6% ┤████
 4% ┤█████
 2% ┤██████
    └────────────────────────────────────
      W1    W2    W3    W4    W5    W6
```

---

## Implementasi Pengukuran

### Collect Data

```python
# Contoh: Metrics collector
metrics = {
    "error_rate": len(errors) / total_tasks,
    "success_rate_tier1": success_t1 / total_t1,
    "success_rate_tier2": success_t2 / total_t2,
    "success_rate_tier3": success_t3 / total_t3,
    "avg_ttr_seconds": total_resolution_time / resolved_count,
    "kb_growth_pct": (kb_end - kb_start) / kb_start * 100,
    "gate_pass_rate": gates_passed / (gates_passed + gates_failed),
}
```

### Define Baseline

Baseline ditentukan dari data 7 hari pertama setelah RSI diaktifkan:

```yaml
baseline:
  error_rate: 0.12      # 12%
  success_rate: 0.78    # 78%
  avg_ttr_seconds: 45
  kb_size: 142
```

### Compare & Alert

```python
def evaluate_metrics(current, baseline):
    alerts = []
    if current.error_rate > baseline.error_rate * 1.2:
        alerts.append(f"⚠️ Error rate meningkat: {current.error_rate:.1%}")
    if current.success_rate < baseline.success_rate * 0.9:
        alerts.append(f"⚠️ Success rate turun: {current.success_rate:.1%}")
    return alerts
```

---

## Metrik untuk Decision Gate

Gate membandingkan metrik **sebelum** dan **sesudah** improvement:

```json
{
  "patch_id": "patch-001",
  "before": {
    "error_rate": 0.08,
    "success_rate": 0.80,
    "avg_response_time_ms": 250
  },
  "after": {
    "error_rate": 0.02,
    "success_rate": 0.95,
    "avg_response_time_ms": 230
  },
  "delta": {
    "error_rate": -0.06,     // 75% improvement
    "success_rate": +0.15,    // 18.75% improvement
    "avg_response_time_ms": -20  // 8% improvement
  },
  "decision": "PASS"
}
```

Threshold perubahan untuk PASS:
- **Error rate:** Minimal -10% (turun 10%)
- **Success rate:** Minimal +5%
- **Response time:** Minimal -5%

---

## Report Format

Output metrik dalam format yang bisa dibaca manusia dan mesin:

```markdown
# RSI Metrics Report — 2025-06-05

## Overview
- **Error Rate:** 3.8% ↓ (down from 5.4% last week) ✅
- **Success Rate:** 94.3% ↑ (up from 91.2%) ✅
- **Avg TTR:** 18s ↓ (down from 22s) ✅
- **KB Growth:** +7.7% this week ✅
- **Gate PASS Rate:** 88% ✅

## Recommendations
1. Focus on Tier 3 task accuracy (currently 82%, target 85%)
2. Investigate 3 unresolved error patterns from last 7 days
3. Consider adding caching to reduce response times further
```
