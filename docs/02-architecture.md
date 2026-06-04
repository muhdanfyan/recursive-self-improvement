# Arsitektur Recursive Self-Improvement (RSI)

## Gambaran Umum

Sistem RSI terdiri dari komponen-komponen yang saling terhubung untuk memungkinkan agent memperbaiki dirinya sendiri secara kontinu.

```
┌────────────────────────────────────────────────────────────────────────┐
│                        RSI SYSTEM ARCHITECTURE                         │
│                                                                        │
│  ┌──────────────────────────────────────────────────────────────────┐  │
│  │                    USER INTERFACE LAYER                          │  │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐           │  │
│  │  │ Chat/CLI     │  │ Web UI       │  │ API          │           │  │
│  │  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘           │  │
│  └─────────┼─────────────────┼─────────────────┼────────────────────┘  │
│            │                 │                 │                        │
│  ┌─────────┴─────────────────┴─────────────────┴────────────────────┐  │
│  │                    AGENT CORE LAYER                              │  │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐           │  │
│  │  │ Reason Engine│  │ Tool Executor│  │ Context Mgr  │           │  │
│  │  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘           │  │
│  └─────────┼─────────────────┼─────────────────┼────────────────────┘  │
│            │                 │                 │                        │
│  ┌─────────┴─────────────────┴─────────────────┴────────────────────┐  │
│  │                        RSI ENGINE                                │  │
│  │                                                                  │  │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐        │  │
│  │  │ COLLECT  │→│ EVALUATE │→│ IMPROVE  │→│ VERIFY   │        │  │
│  │  │ Module   │  │ Module   │  │ Module   │  │ (Gate)   │        │  │
│  │  └────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘        │  │
│  │       │             │             │             │               │  │
│  │       └─────────────┴─────────────┴─────────────┘               │  │
│  │                                                                  │  │
│  │  ┌──────────────────────────────────────────────────────────┐    │  │
│  │  │              MULTI-LAYER SCHEDULER                        │    │  │
│  │  │  ┌──────────┐  ┌──────────┐  ┌──────────┐               │    │  │
│  │  │  │ L1 Micro │  │ L2 Meso  │  │ L3 Macro│               │    │  │
│  │  │  │ (Realtime)│  │ (Daily)  │  │ (Weekly)│               │    │  │
│  │  │  └──────────┘  └──────────┘  └──────────┘               │    │  │
│  │  └──────────────────────────────────────────────────────────┘    │  │
│  └──────────────────────────────────────────────────────────────────┘  │
│                                                                        │
│  ┌──────────────────────────────────────────────────────────────────┐  │
│  │                    DATA & STORAGE LAYER                          │  │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐           │  │
│  │  │ Session DB   │  │ Knowledge    │  │ Metrics      │           │  │
│  │  │ (SQLite/Post)│  │ Base         │  │ Store        │           │  │
│  │  └──────────────┘  └──────────────┘  └──────────────┘           │  │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐           │  │
│  │  │ Error Logs   │  │ Config Store │  │ Patch History│           │  │
│  │  └──────────────┘  └──────────────┘  └──────────────┘           │  │
│  └──────────────────────────────────────────────────────────────────┘  │
└────────────────────────────────────────────────────────────────────────┘
```

---

## Komponen Sistem

### 1. Agent Core Layer
- **Reason Engine:** LLM/logika reasoning untuk mengambil keputusan
- **Tool Executor:** Menjalankan tools/fungsi yang dimiliki agent
- **Context Manager:** Mengelola konteks percakapan dan RBAC per user

### 2. RSI Engine
- **COLLECT Module:** Mengumpulkan data dari session DB, error log, dan metrics
- **EVALUATE Module:** Membandingkan performa dengan baseline, mendeteksi anomali
- **IMPROVE Module:** Menghasilkan patch/kode/perbaikan berdasarkan prioritas
- **VERIFY Module (Gate):** Menguji perubahan, memutuskan PASS/FAIL/SKIP
- **Multi-Layer Scheduler:** Menjadwalkan eksekusi micro/meso/macro loop

### 3. Data & Storage Layer
- **Session DB:** Database session logs (SQLite untuk agents kecil, PostgreSQL untuk skala besar)
- **Knowledge Base:** Penyimpanan pengetahuan yang terkumpul (lessons learned, patterns)
- **Metrics Store:** Time-series metrics untuk tracking improvement
- **Error Logs:** Log error terstruktur untuk analisis pola
- **Config Store:** Konfigurasi RSI per agent
- **Patch History:** Riwayat semua patch yang pernah diajukan

---

## Data Flow

```
┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│  Agent       │────▶│  COLLECT     │────▶│  EVALUATE    │
│  Berinteraksi│     │  (Raw Data)  │     │  (Gap/Anomali)│
└──────────────┘     └──────────────┘     └──────┬───────┘
                                                  │
                                                  ▼
┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│  VERIFY      │◀────│  IMPROVE     │◀────│  Priority    │
│  (Gate)      │     │  (Patch Gen) │     │  List        │
└──────┬───────┘     └──────────────┘     └──────────────┘
       │
       ├── PASS ───▶ Merge ke baseline baru
       ├── FAIL ───▶ Rollback + log experiment
       └── SAME ───▶ Skip (no regression)
```

---

## Interface Antar Komponen

### COLLECT → EVALUATE
**Input:** Raw data report (JSON)
```json
{
  "session_id": "2025-06-05-001",
  "errors": [...],
  "success_count": 42,
  "fail_count": 3,
  "avg_response_time_ms": 234,
  "knowledge_used": ["pattern_x", "pattern_y"]
}
```

### EVALUATE → IMPROVE
**Input:** Gap analysis report (JSON)
```json
{
  "priority": "high",
  "pattern": "TypeError on JSON.parse with nested objects",
  "frequency": 12,
  "baseline_error_rate": 0.03,
  "current_error_rate": 0.08,
  "recommended_action": "update_prompt"
}
```

### IMPROVE → VERIFY
**Input:** Patch proposal (JSON + diff)
```json
{
  "patch_id": "patch-2025-06-05-001",
  "target": "prompt/system.md",
  "change": "Add instruction: validate JSON with try-catch before parse",
  "diff": "+ Always wrap JSON.parse in try-catch block",
  "expected_impact": "Reduce TypeError by 80%"
}
```

### VERIFY → System
**Output:** Decision with metrics comparison
```json
{
  "patch_id": "patch-2025-06-05-001",
  "decision": "PASS",
  "before": {"error_rate": 0.08, "success_rate": 0.80},
  "after": {"error_rate": 0.02, "success_rate": 0.95},
  "improvement": "75% error reduction"
}
```

---

## Dependency & Persyaratan

### Minimal
- Python 3.8+
- SQLite3
- akses filesystem untuk session DB dan error log

### Recommended
- PostgreSQL atau MySQL untuk multi-agent
- Redis untuk metrics caching
- Docker untuk deployment terisolasi
- PlantUML (opsional, untuk generate diagram)

### Keamanan
- RBAC: setiap user punya konteks terisolasi
- Setiap perubahan melewati Gate sebelum diimplementasikan
- Auto-rollback jika terjadi regresi
- Human approval required untuk perubahan kritis
