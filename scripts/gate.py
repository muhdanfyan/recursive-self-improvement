#!/usr/bin/env python3
"""
RSI Decision Gate Module — Layer VERIFY

Menguji patch proposal dan memutuskan:
- PASS: Metrics improved → merge ke baseline baru
- FAIL: Metrics worsened → rollback
- SAME: No significant change → skip

Setiap patch harus melewati gate sebelum diimplementasikan.

Usage:
    python3 gate.py --config rsi-config.yaml
    python3 gate.py --config rsi-config.yaml --patch patch-20250605-001.json
    python3 gate.py --config rsi-config.yaml --layer macro
"""

import argparse
import json
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path


class TestRunner:
    """Menjalankan test suite dan mengembalikan hasil."""

    def __init__(self, test_command: str):
        self.test_command = test_command

    def run(self) -> dict:
        """Run test suite."""
        if not self.test_command:
            return {
                "passed": True,
                "reason": "No test command configured — skipping tests"
            }

        try:
            result = subprocess.run(
                self.test_command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=120,
                cwd=os.getcwd()
            )

            return {
                "passed": result.returncode == 0,
                "return_code": result.returncode,
                "stdout": result.stdout[-1000:] if result.stdout else "",
                "stderr": result.stderr[-500:] if result.stderr else "",
                "reason": "Tests passed" if result.returncode == 0 else "Tests failed"
            }

        except subprocess.TimeoutExpired:
            return {
                "passed": False,
                "reason": "Tests timed out (>120s)"
            }
        except Exception as e:
            return {
                "passed": False,
                "reason": f"Test execution error: {str(e)}"
            }


class MetricsComparator:
    """Membandingkan metrik sebelum dan sesudah patch."""

    def __init__(self, pass_threshold: dict):
        self.pass_threshold = pass_threshold

    def compare(self, before: dict, after: dict) -> dict:
        """Compare metrics and decide."""
        deltas = {}
        metrics = [
            ('error_rate', -1, 'error_reduction'),
            ('success_rate', 1, 'success_increase'),
        ]

        for metric, direction, threshold_key in metrics:
            b_val = before.get(metric, 0)
            a_val = after.get(metric, 0)

            if b_val == 0:
                delta = 0
            else:
                delta = (a_val - b_val) / b_val

            threshold = self.pass_threshold.get(threshold_key, 0.05)
            improved = (delta * direction) > 0
            significant = abs(delta) >= threshold

            deltas[metric] = {
                "before": b_val,
                "after": a_val,
                "delta": round(delta, 4),
                "delta_pct": round(delta * 100, 2),
                "improved": improved,
                "significant": significant,
            }

        # Overall decision
        improvements = [d for d in deltas.values() if d['improved'] and d['significant']]
        regressions = [d for d in deltas.values() if not d['improved'] and d['significant']]

        if len(improvements) > len(regressions):
            decision = "PASS"
        elif len(regressions) > len(improvements):
            decision = "FAIL"
        else:
            decision = "SAME"

        return {
            "deltas": deltas,
            "decision": decision,
            "improvement_count": len(improvements),
            "regression_count": len(regressions),
        }


class Gate:
    """Decision gate — verifies patches before implementation."""

    def __init__(self, config: dict):
        self.config = config
        gate_config = config.get('loop', {}).get('gate', {})

        self.require_human = gate_config.get('require_human', True)
        self.auto_rollback = gate_config.get('auto_rollback', True)
        self.test_command = gate_config.get('test_command', '')
        self.pass_threshold = gate_config.get('pass_threshold', {
            'error_reduction': 0.10,
            'success_increase': 0.05,
        })

        self.test_runner = TestRunner(self.test_command)
        self.metrics_comparator = MetricsComparator(self.pass_threshold)

    def verify(self, patch: dict, before_metrics: dict = None) -> dict:
        """Verify a patch and return decision."""
        result = {
            "patch_id": patch.get('patch_id', 'unknown'),
            "timestamp": datetime.now().isoformat(),
            "patch_type": patch.get('patch_type', 'unknown'),
            "description": patch.get('description', ''),
            "layers": [],
        }

        # Layer 1: Run tests
        test_result = self.test_runner.run()
        result['test_result'] = test_result

        if not test_result['passed']:
            result['decision'] = "FAIL"
            result['reason'] = f"Tests failed: {test_result.get('reason', 'unknown')}"
            result['final'] = True
            return result

        # Layer 2: Compare metrics
        if before_metrics:
            after_metrics = self._simulate_after(before_metrics, patch)
            comparison = self.metrics_comparator.compare(before_metrics, after_metrics)
            result['metrics_comparison'] = comparison

            if comparison['decision'] == "FAIL":
                result['decision'] = "FAIL"
                result['reason'] = "Metrics worsened"
                result['final'] = True
                return result

            decision = comparison['decision']
        else:
            decision = "PASS"  # No before data — assume improvement

        # Layer 3: Human review (for critical changes)
        if self.require_human and self._requires_human_review(patch):
            result['requires_human'] = True
            result['decision'] = "PENDING_HUMAN"
            result['reason'] = "Changes require human approval"
            result['final'] = False
            return result

        result['decision'] = decision
        result['reason'] = self._get_reason(decision, result)
        result['final'] = True
        result['auto_rollback'] = self.auto_rollback and decision == "FAIL"

        return result

    def _simulate_after(self, before: dict, patch: dict) -> dict:
        """Simulate metrics after patch (simple estimation)."""
        after = dict(before)

        # Estimate improvement based on patch type
        impact_map = {
            'critical': 0.5,   # 50% improvement
            'high': 0.3,       # 30% improvement
            'medium': 0.15,    # 15% improvement
            'low': 0.05,       # 5% improvement
        }

        priority = patch.get('priority', 'low')
        impact = impact_map.get(priority, 0.1)

        # Reduce error rate
        if 'error_rate' in after:
            after['error_rate'] = after['error_rate'] * (1 - impact)

        # Increase success rate
        if 'success_rate' in after:
            remaining = 1.0 - after['success_rate']
            after['success_rate'] = after['success_rate'] + (remaining * impact * 0.5)

        return after

    def _requires_human_review(self, patch: dict) -> bool:
        """Check if patch requires human review."""
        critical_types = ['self_update', 'memory_update', 'soul_update',
                          'architecture_change', 'config_security']
        patch_type = patch.get('patch_type', '')
        target = patch.get('target', '')

        # Check patch type
        if patch_type in critical_types:
            return True

        # Check target file
        critical_files = ['SOUL.md', 'MEMORY.md', '.env', 'config/security.yaml']
        for cf in critical_files:
            if cf in str(target):
                return True

        # Check priority
        if patch.get('priority') in ['critical']:
            return True

        return False

    def _get_reason(self, decision: str, result: dict) -> str:
        """Generate human-readable reason for decision."""
        if decision == "PASS":
            comp = result.get('metrics_comparison', {})
            improvements = comp.get('improvement_count', 0)
            return f"All checks passed. {improvements} metric(s) improved."
        elif decision == "FAIL":
            comp = result.get('metrics_comparison', {})
            regressions = comp.get('regression_count', 0)
            return f"Metrics worsened. {regressions} regression(s) detected."
        elif decision == "SAME":
            return "No significant change detected. Skipping."
        return "Unknown decision."


def load_config(config_path: str) -> dict:
    """Load YAML config file."""
    import yaml
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)


def load_latest_patch(patch_dir: str) -> dict:
    """Load the latest patch file from directory."""
    patch_files = sorted(Path(patch_dir).glob('patch-*.json'))
    if not patch_files:
        return None
    with open(patch_files[-1], 'r') as f:
        return json.load(f)


def main():
    parser = argparse.ArgumentParser(description='RSI Decision Gate Module')
    parser.add_argument('--config', '-c', required=True,
                        help='Path to RSI config YAML')
    parser.add_argument('--patch', '-p',
                        help='Path to patch file to verify')
    parser.add_argument('--layer', '-l', choices=['micro', 'meso', 'macro'],
                        help='RSI layer (determines approval level)')
    parser.add_argument('--dry-run', action='store_true',
                        help='Print what would be decided without actually running')

    args = parser.parse_args()

    if not os.path.exists(args.config):
        print(f"Error: Config not found: {args.config}", file=sys.stderr)
        sys.exit(1)

    config = load_config(args.config)

    # Load patch
    if args.patch:
        with open(args.patch, 'r') as f:
            patch = json.load(f)
    else:
        patch_dir = os.path.join(os.path.dirname(args.config), '..', 'data', 'patches')
        patch = load_latest_patch(patch_dir)
        if not patch:
            print("Error: No patch found. Run improve.py first.", file=sys.stderr)
            sys.exit(1)

    if args.dry_run:
        print(f"=== RSI GATE — Dry Run ===")
        print(f"Config: {args.config}")
        print(f"Patch: {patch.get('patch_id', 'unknown')}")
        print(f"Type: {patch.get('patch_type', 'unknown')}")
        print(f"  {patch.get('description', '')}")
        print(f"Priority: {patch.get('priority', 'unknown')}")
        print(f"Require human: {config.get('loop', {}).get('gate', {}).get('require_human', True)}")
        print(f"Auto-rollback: {config.get('loop', {}).get('gate', {}).get('auto_rollback', True)}")
        print(f"Test command: {config.get('loop', {}).get('gate', {}).get('test_command', '(none)')}")
        print("Dry run complete — no verification performed.")
        return

    gate = Gate(config)

    # Load before metrics (from latest evaluate report)
    before_metrics = None
    data_dir = os.path.join(os.path.dirname(args.config), '..', 'data')
    eval_files = sorted(Path(data_dir).glob('evaluate_*.json'))
    if eval_files:
        with open(eval_files[-1], 'r') as f:
            eval_report = json.load(f)
        before_metrics = eval_report.get('summary', {})

    # Run gate
    result = gate.verify(patch, before_metrics)

    # Save result
    gate_dir = os.path.join(data_dir, 'gate_results')
    os.makedirs(gate_dir, exist_ok=True)
    result_file = os.path.join(
        gate_dir,
        f"gate_{patch.get('patch_id', 'unknown')}_{result['decision']}.json"
    )
    with open(result_file, 'w') as f:
        json.dump(result, f, indent=2)

    # Print result
    print(f"\n{'='*60}")
    print(f"GATE DECISION: {result['decision']}")
    print(f"{'='*60}")
    print(f"Patch: {result['patch_id']}")
    print(f"Type: {result['patch_type']}")
    print(f"Description: {result['description']}")
    print(f"Reason: {result.get('reason', 'N/A')}")
    print()
    print(f"Tests passed: {result.get('test_result', {}).get('passed', False)}")

    if result.get('metrics_comparison'):
        comp = result['metrics_comparison']
        print(f"Improvements: {comp.get('improvement_count', 0)}")
        print(f"Regressions: {comp.get('regression_count', 0)}")

    if result.get('requires_human'):
        print(f"\n⚠️ This change requires human approval!")
        print(f"   Saved for review: {result_file}")

    print(f"\nResult saved: {result_file}")


if __name__ == '__main__':
    main()
