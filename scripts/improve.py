#!/usr/bin/env python3
"""
RSI Improve Module — Layer IMPROVE

Menghasilkan patch proposal berdasarkan prioritas dari evaluasi.
Patch bisa berupa:
- Update prompt
- Fix kode
- Update knowledge base
- Adjust konfigurasi

Output: Patch file + deskripsi untuk diverifikasi oleh gate.

Usage:
    python3 improve.py --config rsi-config.yaml
    python3 improve.py --config rsi-config.yaml --evaluate-report evaluate_20250605.json
"""

import argparse
import json
import os
import sys
import hashlib
from datetime import datetime
from pathlib import Path


class PromptImprover:
    """Generate patch untuk update prompt."""

    @staticmethod
    def generate_patch(gap: dict) -> dict:
        """Generate prompt improvement patch."""
        pattern = gap.get('pattern', '')
        severity = gap.get('severity', 'low')

        fix_templates = {
            'TypeError': {
                'instruction': "Always validate types before operations.",
                'example': "if isinstance(data, dict): ..."
            },
            'KeyError': {
                'instruction': "Always check key existence with .get() or 'in' operator.",
                'example': "value = data.get('key', default_value)"
            },
            'ValueError': {
                'instruction': "Validate input values before processing.",
                'example': "try: int(value) except ValueError: ..."
            },
            'Timeout': {
                'instruction': "Implement timeout handling and retry logic.",
                'example': "with timeout(10): result = api_call()"
            },
            'FileNotFoundError': {
                'instruction': "Always verify file existence before access.",
                'example': "if os.path.exists(path): ..."
            },
        }

        # Find matching template
        fix = None
        for key, template in fix_templates.items():
            if key.lower() in pattern.lower():
                fix = template
                break

        if not fix:
            fix = {
                'instruction': f"Handle {pattern} gracefully.",
                'example': "Implement proper error handling."
            }

        return {
            'patch_type': 'prompt',
            'description': f"Add instruction for handling {pattern}",
            'change': f"Add: {fix['instruction']}\nExample: {fix['example']}",
            'priority': severity,
        }


class KnowledgeBaseImprover:
    """Generate patch untuk update knowledge base."""

    @staticmethod
    def generate_patch(gap: dict) -> dict:
        """Generate knowledge base entry patch."""
        pattern = gap.get('pattern', '')
        count = gap.get('count', 0)

        entry = f"""## Lesson: Handling {pattern}

### Problem
Error pattern "{pattern}" appeared {count} times.

### Root Cause
[Analysis needed — identify why this error occurs]

### Solution
[Steps to resolve or prevent this error]

### Prevention
[How to avoid this error in the future]

### Tags
`{pattern.lower().replace(' ', '-')}` `error-pattern` `lesson`

### First Seen
{datetime.now().strftime('%Y-%m-%d')}
"""

        return {
            'patch_type': 'knowledge_base',
            'description': f"Add KB entry for {pattern}",
            'change': entry,
            'priority': gap.get('severity', 'low'),
        }


class ConfigImprover:
    """Generate patch untuk update konfigurasi."""

    @staticmethod
    def generate_patch(gap: dict) -> dict:
        """Generate config improvement patch."""
        # Misal: adjust retry count, timeout, dll
        return {
            'patch_type': 'config',
            'description': f"Config adjustment for {gap.get('pattern', 'unknown')}",
            'change': json.dumps({
                "adjusted_setting": f"retry_{gap.get('pattern', 'unknown').lower()[:20]}",
                "reason": f"Error pattern appeared {gap.get('count', 0)} times"
            }, indent=2),
            'priority': gap.get('severity', 'low'),
        }


class CodeImprover:
    """Generate patch untuk fix kode."""

    @staticmethod
    def generate_patch(gap: dict) -> dict:
        """Generate code fix patch."""
        pattern = gap.get('pattern', '')

        if 'timeout' in pattern.lower():
            code_fix = """
def call_with_retry(func, max_retries=3, timeout=30):
    \"\"\"Call function with retry and timeout.\"\"\"
    for attempt in range(max_retries):
        try:
            return func(timeout=timeout)
        except TimeoutError:
            if attempt == max_retries - 1:
                raise
            wait = 2 ** attempt  # Exponential backoff
            time.sleep(wait)
"""
        elif 'keyerror' in pattern.lower() or 'keyerror' in pattern.lower():
            code_fix = """
def safe_get(data, key, default=None):
    \"\"\"Safely get value from dict.\"\"\"
    if isinstance(data, dict):
        return data.get(key, default)
    return default
"""
        elif 'filenotfound' in pattern.lower():
            code_fix = """
def safe_read_file(path):
    \"\"\"Read file with existence check.\"\"\"
    if not os.path.exists(path):
        raise FileNotFoundError(f"File not found: {path}")
    with open(path, 'r') as f:
        return f.read()
"""
        else:
            code_fix = f"# TODO: Implement fix for {pattern}"

        return {
            'patch_type': 'code',
            'description': f"Code fix for {pattern}",
            'change': code_fix,
            'target_file': f"tools/fix_{pattern.lower().replace(' ', '_')[:30]}.py",
            'priority': gap.get('severity', 'low'),
        }


class Improver:
    """Main improver — generate patches berdasarkan gap report."""

    def __init__(self, config: dict):
        self.config = config
        self.max_patch_size = config.get('loop', {}).get('improve', {}).get('max_patch_size', 50)

    def improve(self, gap_report: dict) -> list:
        """Generate patches from gap report."""
        patches = []
        gaps = gap_report.get('gaps', [])
        priorities = gap_report.get('priorities', gaps)

        # Generate patches for top priorities
        for gap in priorities[:5]:  # Max 5 patches per cycle
            patch = self._generate_patch(gap)
            if patch:
                patches.append(patch)

        return patches

    def _generate_patch(self, gap: dict) -> dict:
        """Generate appropriate patch based on gap type."""
        # Choose improver based on pattern
        pattern = gap.get('pattern', '').lower()

        # Priority-based selection
        severity = gap.get('severity', 'low')

        patch = {
            'patch_id': self._generate_patch_id(),
            'timestamp': datetime.now().isoformat(),
            'target': None,
            'change': None,
        }

        # Try each improver
        improvers = [
            ('prompt', PromptImprover),
            ('knowledge_base', KnowledgeBaseImprover),
            ('code', CodeImprover),
            ('config', ConfigImprover),
        ]

        for improver_name, ImproverClass in improvers:
            improver = ImproverClass()
            try:
                result = improver.generate_patch(gap)
                patch['patch_type'] = result['patch_type']
                patch['description'] = result['description']
                patch['change'] = result['change']
                patch['target'] = result.get('target_file', f"{improver_name}/{pattern[:30]}")
                patch['priority'] = severity
                patch['estimated_lines'] = len(result['change'].split('\n'))
                break
            except Exception:
                continue

        return patch

    def _generate_patch_id(self) -> str:
        """Generate unique patch ID."""
        return f"patch-{datetime.now().strftime('%Y%m%d-%H%M%S')}-{hashlib.md5(str(datetime.now().timestamp()).encode()).hexdigest()[:8]}"


def load_config(config_path: str) -> dict:
    """Load YAML config file."""
    import yaml
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)


def load_latest_evaluate_report(config_dir: str) -> dict:
    """Load the latest evaluate report."""
    data_dir = os.path.join(config_dir, '..', 'data')
    eval_files = sorted(Path(data_dir).glob('evaluate_*.json'))
    if not eval_files:
        return None
    with open(eval_files[-1], 'r') as f:
        return json.load(f)


def main():
    parser = argparse.ArgumentParser(description='RSI Improve Module')
    parser.add_argument('--config', '-c', required=True,
                        help='Path to RSI config YAML')
    parser.add_argument('--evaluate-report', '-e',
                        help='Path to evaluate report JSON')
    parser.add_argument('--dry-run', action='store_true',
                        help='Print what patches would be generated')

    args = parser.parse_args()

    if not os.path.exists(args.config):
        print(f"Error: Config not found: {args.config}", file=sys.stderr)
        sys.exit(1)

    config = load_config(args.config)

    # Load evaluate report
    if args.evaluate_report:
        with open(args.evaluate_report, 'r') as f:
            gap_report = json.load(f)
    else:
        gap_report = load_latest_evaluate_report(os.path.dirname(args.config))
        if not gap_report:
            print("Error: No evaluate report found. Run evaluate.py first.", file=sys.stderr)
            sys.exit(1)

    if args.dry_run:
        print(f"=== RSI IMPROVE — Dry Run ===")
        print(f"Config: {args.config}")
        print(f"Evaluate report: {args.evaluate_report or 'latest'}")
        print(f"Gaps to process: {len(gap_report.get('gaps', []))}")
        print()
        improver = Improver(config)
        patches = improver.improve(gap_report)
        for p in patches:
            print(f"  [{p['priority'].upper()}] {p['patch_id']}")
            print(f"    Type: {p['patch_type']}")
            print(f"    Desc: {p['description']}")
            print(f"    Lines: {p.get('estimated_lines', '?')}")
            print()
        print(f"Total patches: {len(patches)} (would be generated)")
        return

    improver = Improver(config)
    patches = improver.improve(gap_report)

    # Save patches
    patch_dir = os.path.join(os.path.dirname(args.config), '..', 'data', 'patches')
    os.makedirs(patch_dir, exist_ok=True)

    for patch in patches:
        patch_file = os.path.join(patch_dir, f"{patch['patch_id']}.json")
        with open(patch_file, 'w') as f:
            json.dump(patch, f, indent=2)

        # Also save diff file for code patches
        if patch['patch_type'] == 'code' and patch.get('change'):
            diff_file = os.path.join(patch_dir, f"{patch['patch_id']}.diff")
            with open(diff_file, 'w') as f:
                f.write(patch['change'])

        print(f"  [{'!' if patch['priority'] in ['critical', 'high'] else ' '}] "
              f"{patch['patch_id']} — {patch['description']}")

    print(f"\nGenerated {len(patches)} patches in {patch_dir}")


if __name__ == '__main__':
    main()
