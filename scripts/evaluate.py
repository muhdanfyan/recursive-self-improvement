#!/usr/bin/env python3
"""
RSI Evaluate Module — Layer EVALUATE

Menganalisis data dari COLLECT, membandingkan dengan baseline,
mendeteksi pola error, tren, dan anomali.

Output: Gap analysis report dengan prioritas improvement.

Usage:
    python3 evaluate.py --config rsi-config.yaml
    python3 evaluate.py --config rsi-config.yaml --layer meso
    python3 evaluate.py --config rsi-config.yaml --report weekly
"""

import argparse
import json
import os
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path


class BaselineComparator:
    """Membandingkan metrics saat ini dengan baseline."""

    def __init__(self, baseline: dict):
        self.baseline = baseline

    def compare(self, current: dict) -> dict:
        """Compare current metrics vs baseline."""
        deltas = {}
        alerts = []

        metrics_to_compare = [
            ('error_rate', 'error_rate', -1),       # Negative: turun itu bagus
            ('success_rate', 'success_rate', 1),     # Positive: naik itu bagus
            ('avg_response_time_ms', 'avg_response_time_ms', -1),
        ]

        for key, baseline_key, direction in metrics_to_compare:
            current_val = current.get(key, 0)
            baseline_val = self.baseline.get(baseline_key, 0)

            if baseline_val == 0:
                delta = 0
            else:
                delta = (current_val - baseline_val) / baseline_val

            deltas[key] = {
                "current": current_val,
                "baseline": baseline_val,
                "delta": round(delta, 4),
                "delta_pct": round(delta * 100, 2),
                "improved": (delta * direction) < 0,
            }

            # Generate alerts
            if abs(delta) > 0.2:  # 20% change threshold
                if direction == -1 and delta > 0:
                    alerts.append({
                        "level": "warning",
                        "metric": key,
                        "message": f"{key} increased by {delta*100:.1f}%",
                        "current": current_val,
                        "baseline": baseline_val
                    })
                elif direction == 1 and delta < 0:
                    alerts.append({
                        "level": "warning",
                        "metric": key,
                        "message": f"{key} decreased by {abs(delta)*100:.1f}%",
                        "current": current_val,
                        "baseline": baseline_val
                    })

        return {
            "deltas": deltas,
            "alerts": alerts,
            "overall_status": "alert" if alerts else "normal"
        }


class ErrorPatternAnalyzer:
    """Menganalisis pola error dari data yang dikumpulkan."""

    def __init__(self):
        self.known_patterns = self._load_known_patterns()

    def _load_known_patterns(self) -> dict:
        """Load known error patterns dari knowledge base."""
        return {}  # TODO: load from KB file

    def analyze(self, data: dict) -> list:
        """Analyze error data and return prioritized gaps."""
        gaps = []

        # Collect all errors from sources
        all_errors = []
        for source_name, source_data in data.get('sources', {}).items():
            if 'errors' in source_data:
                all_errors.extend(source_data['errors'])
            if 'patterns' in source_data:
                all_errors.extend(source_data['patterns'])

        if not all_errors:
            return gaps

        # Count error patterns
        pattern_counts = Counter()
        for err in all_errors:
            pattern = err.get('error_type', err.get('type', str(err)))
            pattern_counts[pattern] += 1

        # Analyze each pattern
        total_errors = len(all_errors)
        for pattern, count in pattern_counts.most_common(10):
            frequency = count / max(total_errors, 1)
            severity = self._classify_severity(pattern, count, frequency)

            gaps.append({
                "pattern": pattern,
                "count": count,
                "frequency": round(frequency, 3),
                "severity": severity,
                "is_known": pattern in self.known_patterns,
                "recommendation": self._get_recommendation(pattern, severity),
            })

        return gaps

    def _classify_severity(self, pattern: str, count: int, frequency: float) -> str:
        """Classify severity based on pattern characteristics."""
        # Critical patterns
        critical_keywords = ['security', 'auth', 'data_loss', 'crash']
        if any(k in pattern.lower() for k in critical_keywords):
            return "critical"

        # High frequency
        if count >= 10 or frequency > 0.3:
            return "high"

        # Medium frequency
        if count >= 5 or frequency > 0.15:
            return "medium"

        return "low"

    def _get_recommendation(self, pattern: str, severity: str) -> str:
        """Generate recommendation based on pattern and severity."""
        recs = {
            "critical": f"Immediate action required: {pattern}",
            "high": f"Review and fix: {pattern} in next cycle",
            "medium": f"Monitor: {pattern}, address if frequency increases",
            "low": f"Log for reference: {pattern}",
        }
        return recs.get(severity, f"Investigate: {pattern}")


class TrendAnalyzer:
    """Menganalisis tren metrik dari waktu ke waktu."""

    def __init__(self, history_path: str):
        self.history_path = history_path

    def analyze_trend(self, days: int = 7) -> dict:
        """Analyze metric trends over N days."""
        trends = {
            "error_rate": {"values": [], "direction": "stable"},
            "success_rate": {"values": [], "direction": "stable"},
        }

        if not os.path.exists(self.history_path):
            return trends

        # Load historical metrics
        history = []
        with open(self.history_path, 'r') as f:
            for line in f:
                try:
                    history.append(json.loads(line))
                except json.JSONDecodeError:
                    continue

        # Filter last N days
        cutoff = datetime.now() - timedelta(days=days)
        recent = [h for h in history
                  if datetime.fromisoformat(h.get('timestamp', '')) > cutoff]

        if not recent:
            return trends

        # Extract trends
        for metric in ['error_rate', 'success_rate']:
            values = [h.get('summary', {}).get(metric, 0) for h in recent]
            trends[metric]['values'] = values

            if len(values) >= 3:
                # Simple trend: compare first 3 vs last 3
                first_avg = sum(values[:3]) / 3
                last_avg = sum(values[-3:]) / 3
                diff = last_avg - first_avg

                if diff > 0.02:  # More than 2% change
                    trends[metric]['direction'] = "increasing"
                elif diff < -0.02:
                    trends[metric]['direction'] = "decreasing"
                else:
                    trends[metric]['direction'] = "stable"

        return trends


class Evaluator:
    """Main evaluator — menganalisis data dan menghasilkan gap report."""

    def __init__(self, config: dict):
        self.config = config
        self.baseline = config.get('loop', {}).get('evaluate', {}).get('baseline', {})
        self.comparator = BaselineComparator(self.baseline)
        self.pattern_analyzer = ErrorPatternAnalyzer()
        self.trend_analyzer = TrendAnalyzer(
            config.get('storage', {}).get('path', './data/rsi.db')
        )

    def evaluate(self, collected_data: dict) -> dict:
        """Evaluate collected data and produce gap report."""
        report = {
            "timestamp": datetime.now().isoformat(),
            "layer": self.config.get('layer', 'meso'),
        }

        # 1. Compare with baseline
        comparison = self.comparator.compare(
            collected_data.get('summary', {})
        )
        report['baseline_comparison'] = comparison

        # 2. Analyze error patterns
        gaps = self.pattern_analyzer.analyze(collected_data)
        report['gaps'] = gaps

        # 3. Analyze trends (for meso/macro)
        if self.config.get('layer') in ['meso', 'macro']:
            trends = self.trend_analyzer.analyze_trend(
                days=7 if self.config.get('layer') == 'macro' else 1
            )
            report['trends'] = trends

        # 4. Generate priority list
        report['priorities'] = self._prioritize(gaps, comparison)

        # 5. Summary
        report['summary'] = {
            "total_gaps": len(gaps),
            "critical_gaps": len([g for g in gaps if g['severity'] == 'critical']),
            "high_gaps": len([g for g in gaps if g['severity'] == 'high']),
            "medium_gaps": len([g for g in gaps if g['severity'] == 'medium']),
            "alerts": comparison.get('alerts', []),
            "status": "improving" if not comparison.get('alerts') else "needs_attention"
        }

        return report

    def _prioritize(self, gaps: list, comparison: dict) -> list:
        """Prioritize gaps by severity and urgency."""
        priority_order = {'critical': 0, 'high': 1, 'medium': 2, 'low': 3}

        sorted_gaps = sorted(gaps, key=lambda g: (
            priority_order.get(g.get('severity', 'low'), 99),
            -g.get('count', 0)
        ))

        return sorted_gaps


def load_config(config_path: str) -> dict:
    """Load YAML config file."""
    import yaml
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)


def main():
    parser = argparse.ArgumentParser(description='RSI Evaluate Module')
    parser.add_argument('--config', '-c', required=True,
                        help='Path to RSI config YAML')
    parser.add_argument('--layer', '-l', choices=['micro', 'meso', 'macro'],
                        default='meso', help='RSI layer to evaluate')
    parser.add_argument('--report', choices=['daily', 'weekly'],
                        help='Generate report (daily/weekly)')
    parser.add_argument('--input', '-i',
                        help='Input collected data file (default: latest)')
    parser.add_argument('--dry-run', action='store_true',
                        help='Print what would be evaluated')

    args = parser.parse_args()

    if not os.path.exists(args.config):
        print(f"Error: Config not found: {args.config}", file=sys.stderr)
        sys.exit(1)

    config = load_config(args.config)
    config['layer'] = args.layer

    if args.dry_run:
        print(f"=== RSI EVALUATE — Dry Run ===")
        print(f"Config: {args.config}")
        print(f"Layer: {args.layer}")
        print(f"Baseline: {json.dumps(config.get('loop', {}).get('evaluate', {}).get('baseline', {}), indent=2)}")
        print("Dry run complete — no evaluation performed.")
        return

    # Load collected data
    if args.input:
        with open(args.input, 'r') as f:
            collected_data = json.load(f)
    else:
        # Try to find latest collect output
        collect_dir = os.path.join(os.path.dirname(args.config), '..', 'data')
        collect_files = sorted(Path(collect_dir).glob('collect_*.json'))
        if not collect_files:
            print("Error: No collected data found. Run collect.py first.", file=sys.stderr)
            sys.exit(1)
        with open(collect_files[-1], 'r') as f:
            collected_data = json.load(f)

    evaluator = Evaluator(config)
    report = evaluator.evaluate(collected_data)

    # Output
    output_path = os.path.join(
        os.path.dirname(args.config),
        '..', 'data',
        f"evaluate_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    )
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, 'w') as f:
        json.dump(report, f, indent=2, default=str)

    print(f"Evaluation report saved: {output_path}")
    print(f"Status: {report['summary']['status']}")
    print(f"Gaps found: {report['summary']['total_gaps']}")
    print(f"  Critical: {report['summary']['critical_gaps']}")
    print(f"  High: {report['summary']['high_gaps']}")
    print(f"  Medium: {report['summary']['medium_gaps']}")


if __name__ == '__main__':
    main()
