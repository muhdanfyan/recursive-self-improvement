# Minimal Setup: Integrasi RSI untuk Agent Lain

Panduan ini untuk mengintegrasikan RSI ke agent AI yang sudah ada (selain Hermes). Cocok untuk developer yang ingin menambahkan self-improvement capability ke agent mereka.

---

## Prasyarat

- Python 3.8+
- Akses ke file system agent (session logs, error logs)
- 10 MB free disk space untuk database
- Cron atau scheduler untuk menjadwalkan loop

---

## Langkah 1: Copy Template

```bash
# Clone repository RSI
git clone https://github.com/muhdanfyan/recursive-self-improvement.git
cd recursive-self-improvement

# Copy template konfigurasi
cp templates/rsi-config.yaml ./my-agent-rsi.yaml

# Copy direktori scripts
cp -r scripts/ /path/to/agent/scripts/rsi/
```

---

## Langkah 2: Konfigurasi

Edit `my-agent-rsi.yaml`:

```yaml
rsi:
  name: "my-agent-rsi"
  
  loop:
    collect:
      sources:
        - type: session_db
          path: "/path/to/agent/sessions.db"    # Path ke DB agent Anda
        - type: error_log
          path: "/path/to/agent/error.log"       # Path ke error log
        - type: metrics
          endpoint: "http://localhost:9090/metrics"  # optional
    
    evaluate:
      baseline:
        error_rate: 0.10          # Sesuaikan dengan agent Anda
        success_rate: 0.75        # Sesuaikan dengan agent Anda
    
    gate:
      require_human: true
      auto_rollback: true
      test_command: "pytest tests/"  # Test suite agent Anda
  
  layers:
    micro:
      enabled: true
      interval: "realtime"
    meso:
      enabled: true
      interval: "0 0 * * *"     # Daily
    macro:
      enabled: true
      interval: "0 20 * * 0"    # Weekly
```

---

## Langkah 3: Implementasi Collector

Buat adapter untuk membaca data agent Anda:

```python
# collector_adapter.py
import json
import sqlite3

class AgentCollector:
    """Adapter untuk mengumpulkan data dari agent spesifik Anda."""
    
    def __init__(self, config):
        self.config = config
        self.db_path = config['loop']['collect']['sources'][0]['path']
    
    def collect_session_data(self):
        """Kumpulkan data session dari database agent."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Sesuaikan query dengan schema database agent Anda
        cursor.execute("""
            SELECT COUNT(*), 
                   SUM(CASE WHEN status = 'success' THEN 1 ELSE 0 END),
                   SUM(CASE WHEN status = 'error' THEN 1 ELSE 0 END)
            FROM sessions
            WHERE created_at > datetime('now', '-24 hours')
        """)
        
        total, success, failed = cursor.fetchone()
        conn.close()
        
        return {
            "total_tasks": total or 0,
            "success": success or 0,
            "failed": failed or 0,
            "error_rate": (failed or 0) / max(total or 1, 1)
        }
    
    def collect_error_patterns(self):
        """Kumpulkan pola error dari log."""
        # Implementasi sesuai format log agent Anda
        pass
```

---

## Langkah 4: Setup Cron

```bash
# Tambahkan ke crontab
crontab -e
```

```cron
# Collect every 30 minutes
*/30 * * * * cd /path/to/agent && python3 scripts/rsi/collect.py --config my-agent-rsi.yaml

# Daily evaluation at 23:00
0 23 * * * cd /path/to/agent && python3 scripts/rsi/evaluate.py --config my-agent-rsi.yaml --layer meso

# Weekly review on Sunday 20:00
0 20 * * 0 cd /path/to/agent && python3 scripts/rsi/gate.py --config my-agent-rsi.yaml --layer macro
```

---

## Langkah 5: Test

```bash
# Test collect
python3 scripts/rsi/collect.py --config my-agent-rsi.yaml --dry-run

# Test evaluate
python3 scripts/rsi/evaluate.py --config my-agent-rsi.yaml --dry-run

# Test gate
python3 scripts/rsi/gate.py --config my-agent-rsi.yaml --dry-run
```

---

## Langkah 6: Monitor

```bash
# Cek log RSI
tail -f /path/to/agent/logs/rsi/*.log

# Cek metrics
python3 scripts/rsi/evaluate.py --config my-agent-rsi.yaml --report
```

---

## Yang Perlu Disesuaikan

| Komponen | Yang Perlu Diubah | Contoh |
|----------|-------------------|--------|
| **Collector** | Baca format data agent | SQLite, JSON logs, API |
| **Evaluator** | Threshold baseline agent | Error rate, success rate |
| **Improve** | Target file yang bisa diubah | Prompt, kode, config |
| **Gate** | Test suite agent | pytest, unittest, manual |
| **Storage** | Database yang digunakan | SQLite, PostgreSQL, file |

---

## Checklist Setup

- [ ] Copy template konfigurasi
- [ ] Sesuaikan source data (session DB, error log)
- [ ] Buat adapter collector untuk format data agent
- [ ] Setup baseline metrics
- [ ] Tentukan target improvement files
- [ ] Setup cron/scheduler
- [ ] Test dry-run semua layer
- [ ] Aktifkan micro loop (realtime)
- [ ] Aktifkan meso loop (harian)
- [ ] Aktifkan macro loop (mingguan) — dengan human review
- [ ] Monitor selama 1 minggu

---

## Troubleshooting

### Data Tidak Terkumpul
- Periksa path file database/log
- Periksa permission baca
- Jalankan dengan `--debug` flag

### Gate Selalu FAIL
- Threshold terlalu ketat
- Test suite tidak sesuai
- Patch terlalu besar (max_patch_size)

### Improvement Tidak Efektif
- Evaluasi tidak mendeteksi pola yang benar
- Improve tidak mengubah source of error yang tepat
- Perlu tuning baseline metrics
