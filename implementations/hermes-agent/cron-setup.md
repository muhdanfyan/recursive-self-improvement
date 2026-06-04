# Cron Setup untuk Hermes Agent RSI

Konfigurasi cron untuk menjalankan siklus RSI pada Hermes Agent.

---

## File Crontab

Tambahkan ke crontab user (crontab -e):

```cron
# ┌────────────────── Menit (0-59)
# │ ┌───────────────── Jam (0-23)
# │ │ ┌──────────────── Hari dalam bulan (1-31)
# │ │ │ ┌─────────────── Bulan (1-12)
# │ │ │ │ ┌────────────── Hari dalam minggu (0-7, 0=Sunday)
# │ │ │ │ │
# * * * * * command_to_execute

# ── RSI COLLECT: Kumpulkan metrics setiap 30 menit ──
*/30 * * * * cd /home/hermes && python3 scripts/collect.py --config config/rsi.yaml >> logs/collect.log 2>&1

# ── SIA Light Check (L2 Meso): Setiap hari jam 23:00 ──
0 23 * * * cd /home/hermes && python3 scripts/evaluate.py --config config/rsi.yaml --layer meso >> logs/evaluate.log 2>&1

# ── SIA Deep Review (L3 Macro): Setiap Minggu jam 20:00 ──
0 20 * * 0 cd /home/hermes && python3 scripts/gate.py --config config/rsi.yaml --layer macro >> logs/gate.log 2>&1

# ── Knowledge Base Update: Setiap ada lesson learned baru ──
# (Dipanggil oleh script improve.py, bukan cron langsung)
# Cron ini untuk backup knowledge base harian
0 3 * * * cd /home/hermes && tar -czf backups/kb-$(date +\%Y\%m\%d).tar.gz memory/ state.db

# ── Metrics Report: Kirim ringkasan mingguan ──
0 21 * * 0 cd /home/hermes && python3 scripts/evaluate.py --config config/rsi.yaml --report weekly >> logs/weekly.log 2>&1
```

---

## Penjelasan Setiap Cron

### 1. Collect Metrics (Setiap 30 Menit)
```
*/30 * * * * scripts/collect.py --config config/rsi.yaml
```
- Mengumpulkan data dari session DB, error logs, dan metrics
- Output: JSON report ke direktori data/
- Penting untuk real-time monitoring

### 2. SIA Light Check (Harian, 23:00)
```
0 23 * * * scripts/evaluate.py --layer meso
```
- Mengagregasi data 24 jam terakhir
- Menganalisis pola error
- Menghasilkan rekomendasi improvement
- Menjalankan gate untuk auto-approve changes
- Output: session log + patch proposal

### 3. SIA Deep Review (Mingguan, Minggu 20:00)
```
0 20 * * 0 scripts/gate.py --layer macro
```
- Review data 7 hari terakhir
- Analisis strategis
- Rekomendasi perubahan arsitektur
- **Membutuhkan human review** (Bang Dadan)
- Output: weekly report + rekomendasi strategis

### 4. Knowledge Base Backup (Harian, 03:00)
```
0 3 * * * tar -czf backups/kb-$(date +\%Y\%m\%d).tar.gz memory/ state.db
```
- Backup semua data penting
- Retention: 90 hari (dikelola oleh script terpisah)

---

## Systemd Alternative

Jika lebih suka systemd timer daripada cron:

```ini
# /etc/systemd/system/rsi-collect.service
[Unit]
Description=RSI Collect Service

[Service]
Type=oneshot
ExecStart=/usr/bin/python3 /home/hermes/scripts/collect.py --config /home/hermes/config/rsi.yaml
WorkingDirectory=/home/hermes
User=hermes

[Install]
WantedBy=multi-user.target
```

```ini
# /etc/systemd/system/rsi-collect.timer
[Unit]
Description=RSI Collect Timer (every 30 min)

[Timer]
OnCalendar=*:0/30
Persistent=true

[Install]
WantedBy=timers.target
```

```ini
# /etc/systemd/system/rsi-meso.service
[Unit]
Description=RSI Meso Loop (Daily)
After=rsi-collect.service

[Service]
Type=oneshot
ExecStart=/usr/bin/python3 /home/hermes/scripts/evaluate.py --config /home/hermes/config/rsi.yaml --layer meso
WorkingDirectory=/home/hermes
User=hermes

[Install]
WantedBy=multi-user.target
```

```ini
# /etc/systemd/system/rsi-meso.timer
[Unit]
Description=RSI Meso Timer (daily at 23:00)

[Timer]
OnCalendar=*-*-* 23:00:00
Persistent=true

[Install]
WantedBy=timers.target
```

---

## Monitoring Cron

Pastikan cron berjalan dengan baik:

```bash
# Cek log cron
grep -i "rsi\|collect\|evaluate" /var/log/syslog

# Cek status systemd timer
systemctl list-timers --all | grep rsi

# Cek output log RSI
tail -f /home/hermes/logs/collect.log
tail -f /home/hermes/logs/evaluate.log
tail -f /home/hermes/logs/gate.log
```

---

## Troubleshooting

### Cron Tidak Jalan
```bash
# Cek status cron
systemctl status cron

# Cek crontab
crontab -l

# Pastikan path Python benar
which python3
```

### Permission Denied
```bash
# Beri execute permission
chmod +x /home/hermes/scripts/*.py

# Pastikan file log bisa ditulis
touch /home/hermes/logs/collect.log
```

### Python Module Not Found
```bash
# Install dependencies
pip install -r /home/hermes/requirements.txt
```
