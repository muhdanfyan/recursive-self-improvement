#!/usr/bin/env python3
"""
RSI Collect Module — Layer COLLECT

Mengumpulkan data dari berbagai sumber:
- Session DB (SQLite)
- Error logs
- Metrics endpoint
- Feedback data

Output: JSON report untuk diproses oleh evaluate.py

Usage:
    python3 collect.py --config rsi-config.yaml
    python3 collect.py --config rsi-config.yaml --output report.json
    python3 collect.py --config rsi-config.yaml --dry-run
"""

import argparse
import json
import os
import sqlite3
import sys
from datetime import datetime, timedelta
from pathlib import Path


class SessionDBCollector:
    """Membaca data dari SQLite session database."""

    def __init__(self, db_path: str):
        self.db_path = os.path.expanduser(db_path)

    def collect(self, hours: int = 24) -> dict:
        """Kumpulkan data session dari N jam terakhir."""
        if not os.path.exists(self.db_path):
            return {"error": f"Database not found: {self.db_path}"}

        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()

            since = (datetime.now() - timedelta(hours=hours)).isoformat()

            # Total task stats
            cursor.execute("""
                SELECT 
                    COUNT(*) as total,
                    SUM(CASE WHEN status = 'success' THEN 1 ELSE 0 END) as success,
                    SUM(CASE WHEN status = 'error' THEN 1 ELSE 0 END) as failed,
                    AVG(response_time_ms) as avg_response_time
                FROM sessions
                WHERE created_at > ?
            """, (since,))

            row = cursor.fetchone()
            total = row['total'] or 0
            success = row['success'] or 0
            failed = row['failed'] or 0

            # Error details
            cursor.execute("""
                SELECT error_type, error_message, COUNT(*) as count
                FROM session_errors
                WHERE created_at > ?
                GROUP BY error_type, error_message
                ORDER BY count DESC
                LIMIT 20
            """, (since,))

            errors = [dict(e) for e in cursor.fetchall()]

            # Task types distribution
            cursor.execute("""
                SELECT task_type, COUNT(*) as count
                FROM sessions
                WHERE created_at > ?
                GROUP BY task_type
                ORDER BY count DESC
            """, (since,))

            task_types = [dict(t) for t in cursor.fetchall()]

            conn.close()

            return {
                "total_tasks": total,
                "success_count": success,
                "fail_count": failed,
                "error_rate": failed / max(total, 1),
                "success_rate": success / max(total, 1),
                "avg_response_time_ms": row['avg_response_time'] or 0,
                "errors": errors,
                "task_types": task_types,
                "period_hours": hours,
            }

        except Exception as e:
            return {"error": f"DB read failed: {str(e)}"}


class ErrorLogCollector:
    """Membaca error logs dari file."""

    def __init__(self, log_path: str):
        self.log_path = os.path.expanduser(log_path)

    def collect(self, hours: int = 24) -> dict:
        """Kumpulkan error entries dari log file."""
        if not os.path.exists(self.log_path):
            return {"error": f"Log file not found: {self.log_path}"}

        try:
            since = datetime.now() - timedelta(hours=hours)
            errors = []
            pattern_counts = {}

            with open(self.log_path, 'r') as f:
                for line in f:
                    try:
                        entry = json.loads(line.strip())
                        timestamp = datetime.fromisoformat(entry.get('timestamp', ''))
                        if timestamp > since:
                            errors.append(entry)
                            pattern = entry.get('error_type', 'Unknown')
                            pattern_counts[pattern] = pattern_counts.get(pattern, 0) + 1
                    except (json.JSONDecodeError, ValueError):
                        # Line-based log format
                        if 'ERROR' in line or 'Traceback' in line:
                            errors.append({"raw": line.strip()})

            return {
                "total_errors": len(errors),
                "unique_patterns": len(pattern_counts),
                "patterns": [{"type": k, "count": v}
                             for k, v in sorted(pattern_counts.items(),
                                                key=lambda x: -x[1])],
                "recent_errors": errors[-50:],  # Last 50 errors
            }

        except Exception as e:
            return {"error": f"Log read failed: {str(e)}"}


class MetricsCollector:
    """Membaca metrics dari endpoint HTTP atau file."""

    def __init__(self, endpoint: str):
        self.endpoint = endpoint

    def collect(self) -> dict:
        """Kumpulkan metrics dari endpoint."""
        # Default implementation — override untuk endpoint spesifik
        return {
            "endpoint": self.endpoint,
            "status": "not_implemented",
            "note": "Implement metric collection for your specific endpoint"
        }


class FeedbackCollector:
    """Mengumpulkan feedback dari direktori."""

    def __init__(self, path: str):
        self.path = os.path.expanduser(path)

    def collect(self) -> dict:
        """Baca file feedback dari direktori."""
        if not os.path.isdir(self.path):
            return {"error": f"Feedback dir not found: {self.path}"}

        feedbacks = []
        for f in Path(self.path).glob("*.json"):
            try:
                with open(f, 'r') as fh:
                    feedbacks.append(json.load(fh))
            except Exception:
                pass

        return {
            "total_feedback": len(feedbacks),
            "feedbacks": feedbacks[-20:],  # Last 20
        }


class Collector:
    """Main collector — mengumpulkan data dari semua sumber."""

    def __init__(self, config: dict):
        self.config = config
        self.sources = []

        for src in config.get('loop', {}).get('collect', {}).get('sources', []):
            stype = src.get('type')
            if stype == 'session_db':
                self.sources.append(SessionDBCollector(src['path']))
            elif stype == 'error_log':
                self.sources.append(ErrorLogCollector(src['path']))
            elif stype == 'metrics':
                self.sources.append(MetricsCollector(src.get('endpoint', '')))
            elif stype == 'feedback':
                self.sources.append(FeedbackCollector(src.get('path', '')))

    def collect_all(self, hours: int = 24) -> dict:
        """Kumpulkan data dari semua sumber."""
        report = {
            "timestamp": datetime.now().isoformat(),
            "sources": {},
        }

        for i, src in enumerate(self.sources):
            source_name = self.config['loop']['collect']['sources'][i]['type']
            try:
                data = src.collect(hours=hours)
                report['sources'][source_name] = data
            except Exception as e:
                report['sources'][source_name] = {"error": str(e)}

        # Aggregate summary
        report['summary'] = self._aggregate(report['sources'])

        return report

    def _aggregate(self, sources: dict) -> dict:
        """Aggregate data dari semua sumber jadi summary."""
        summary = {
            "total_errors": 0,
            "total_tasks": 0,
            "total_success": 0,
            "total_failed": 0,
            "error_rate": 0,
        }

        if 'session_db' in sources:
            db = sources['session_db']
            if 'error' not in db:
                summary['total_tasks'] = db.get('total_tasks', 0)
                summary['total_success'] = db.get('success_count', 0)
                summary['total_failed'] = db.get('fail_count', 0)
                summary['error_rate'] = db.get('error_rate', 0)

        if 'error_log' in sources:
            el = sources['error_log']
            if 'error' not in el:
                summary['total_errors'] += el.get('total_errors', 0)

        return summary


def load_config(config_path: str) -> dict:
    """Load YAML config file."""
    import yaml
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)


def main():
    parser = argparse.ArgumentParser(description='RSI Collect Module')
    parser.add_argument('--config', '-c', required=True,
                        help='Path to RSI config YAML')
    parser.add_argument('--output', '-o',
                        help='Output file path (default: stdout)')
    parser.add_argument('--hours', type=int, default=24,
                        help='Hours of data to collect (default: 24)')
    parser.add_argument('--dry-run', action='store_true',
                        help='Print config and exit without collecting')

    args = parser.parse_args()

    if not os.path.exists(args.config):
        print(f"Error: Config not found: {args.config}", file=sys.stderr)
        sys.exit(1)

    config = load_config(args.config)

    if args.dry_run:
        print("=== RSI COLLECT — Dry Run ===")
        print(f"Config: {args.config}")
        print(f"Sources: {[s['type'] for s in config.get('loop', {}).get('collect', {}).get('sources', [])]}")
        print(f"Hours: {args.hours}")
        print("Dry run complete — no data collected.")
        return

    collector = Collector(config)
    report = collector.collect_all(hours=args.hours)

    if args.output:
        with open(args.output, 'w') as f:
            json.dump(report, f, indent=2, default=str)
        print(f"Report saved: {args.output}")
    else:
        print(json.dumps(report, indent=2, default=str))


if __name__ == '__main__':
    main()
