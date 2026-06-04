# Custom Integration: RSI untuk Agent Kustom

Panduan untuk integrasi RSI yang lebih mendalam, termasuk custom collector, evaluator, improver, dan gate logic.

---

## Arsitektur Custom Integration

```
┌─────────────────────────────┐
│   YOUR CUSTOM AGENT         │
│                              │
│  ┌──────────────────────┐   │
│  │ Custom Collector     │   │
│  │ (extends BaseCollect)│   │
│  └──────────┬───────────┘   │
│             │               │
│  ┌──────────▼───────────┐   │
│  │ Custom Evaluator     │   │
│  │ (extends BaseEvaluate)│   │
│  └──────────┬───────────┘   │
│             │               │
│  ┌──────────▼───────────┐   │
│  │ Custom Improver      │   │
│  │ (extends BaseImprove) │   │
│  └──────────┬───────────┘   │
│             │               │
│  ┌──────────▼───────────┐   │
│  │ Custom Gate          │   │
│  │ (extends BaseGate)   │   │
│  └──────────────────────┘   │
└─────────────────────────────┘
```

---

## Custom Collector

Buat class yang meng-extend BaseCollector untuk menangani format data spesifik agent Anda.

```python
# custom_collector.py
from collect import BaseCollector
import json
import os

class MyAgentCollector(BaseCollector):
    """Custom collector untuk agent dengan format data spesifik."""
    
    def __init__(self, config):
        super().__init__(config)
        self.log_dir = config.get('log_directory', '/var/log/my-agent/')
    
    def collect(self):
        """Override method collect untuk format data sendiri."""
        data = {
            "sessions": self._parse_session_logs(),
            "errors": self._parse_error_logs(),
            "performance": self._get_performance_metrics(),
            "custom_metrics": self._get_custom_metrics()
        }
        return data
    
    def _parse_session_logs(self):
        """Parse session logs dalam format JSON."""
        sessions = []
        log_file = os.path.join(self.log_dir, 'sessions.json')
        
        if os.path.exists(log_file):
            with open(log_file, 'r') as f:
                for line in f:
                    sessions.append(json.loads(line))
        
        return sessions
    
    def _parse_error_logs(self):
        """Parse error logs dengan format khusus."""
        # Implementasi sesuai format error log agent Anda
        pass
    
    def _get_performance_metrics(self):
        """Dapatkan metrik performa dari monitoring system."""
        # Bisa dari API, file, atau database
        pass
    
    def _get_custom_metrics(self):
        """Metrik khusus yang relevan untuk agent Anda."""
        return {
            "user_satisfaction_score": 0.85,
            "avg_task_complexity": 2.3,
            "tool_usage_frequency": {...}
        }
```

---

## Custom Evaluator

Evaluator kustom untuk logika evaluasi yang spesifik.

```python
# custom_evaluator.py
from evaluate import BaseEvaluator
import numpy as np

class MyAgentEvaluator(BaseEvaluator):
    """Evaluator dengan logika spesifik domain."""
    
    def evaluate(self, collected_data):
        """Override dengan logika evaluasi sendiri."""
        gaps = []
        
        # 1. Evaluasi error patterns spesifik domain
        domain_errors = self._evaluate_domain_errors(collected_data)
        gaps.extend(domain_errors)
        
        # 2. Evaluasi performa berdasarkan task type
        task_performance = self._evaluate_task_performance(collected_data)
        gaps.extend(task_performance)
        
        # 3. Evaluasi user feedback (jika ada)
        if 'feedback' in collected_data:
            feedback_gaps = self._evaluate_user_feedback(collected_data['feedback'])
            gaps.extend(feedback_gaps)
        
        # 4. Prioritize gaps
        prioritized = self._prioritize(gaps)
        
        return prioritized
    
    def _evaluate_domain_errors(self, data):
        """Evaluasi error dalam konteks domain spesifik."""
        errors = []
        
        for error in data.get('errors', []):
            # Logika evaluasi spesifik domain
            if error['type'] == 'APIError' and error['count'] > 5:
                errors.append({
                    'pattern': error['type'],
                    'severity': 'high',
                    'frequency': error['count'],
                    'domain_impact': self._calculate_domain_impact(error)
                })
        
        return errors
    
    def _evaluate_task_performance(self, data):
        """Evaluasi performa per jenis task."""
        # Implementasi spesifik
        pass
    
    def _evaluate_user_feedback(self, feedback_data):
        """Evaluasi feedback user."""
        # Implementasi spesifik
        pass
    
    def _prioritize(self, gaps):
        """Prioritize gaps berdasarkan severity dan business impact."""
        return sorted(gaps, key=lambda x: (
            {'high': 0, 'medium': 1, 'low': 2}[x['severity']],
            -x.get('business_impact', 0)
        ))
```

---

## Custom Improver

Improver yang bisa mengubah berbagai jenis file/knowledge.

```python
# custom_improver.py
from improve import BaseImprover
import difflib

class MyAgentImprover(BaseImprover):
    """Improver yang bisa mengubah berbagai komponen agent."""
    
    def improve(self, prioritized_gaps):
        """Generate patches untuk setiap gap."""
        patches = []
        
        for gap in prioritized_gaps[:3]:  # Top 3 priorities
            patch = self._generate_patch(gap)
            if patch:
                patches.append(patch)
        
        return patches
    
    def _generate_patch(self, gap):
        """Generate patch berdasarkan jenis gap."""
        
        if gap['pattern'].startswith('APIError'):
            return self._fix_api_errors(gap)
        elif gap['pattern'] in self.config.get('known_patterns', []):
            return self._apply_known_fix(gap)
        else:
            return self._generate_generic_fix(gap)
    
    def _fix_api_errors(self, gap):
        """Buat patch untuk API error handling."""
        
        # Contoh: update retry logic di kode
        new_code = """
def call_api_with_retry(url, max_retries=3):
    for attempt in range(max_retries):
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.Timeout:
            if attempt == max_retries - 1:
                raise
            time.sleep(2 ** attempt)  # Exponential backoff
        except requests.exceptions.RequestException as e:
            log_error(f"API call failed: {e}")
            raise
"""
        return {
            'patch_id': f"api-fix-{gap['pattern']}-{self.timestamp}",
            'target': 'tools/api_handler.py',
            'change': 'Add retry with exponential backoff',
            'code': new_code,
            'expected_impact': 'Reduce API timeout errors by 80%'
        }
    
    def _apply_known_fix(self, gap):
        """Apply fix yang sudah dikenal dari knowledge base."""
        # Implementasi
        pass
    
    def _generate_generic_fix(self, gap):
        """Generate fix untuk pola baru."""
        # Implementasi dengan LLM
        pass
```

---

## Custom Gate

Gate dengan aturan tambahan yang spesifik.

```python
# custom_gate.py
from gate import BaseGate
import subprocess
import json

class MyAgentGate(BaseGate):
    """Decision gate dengan aturan spesifik agent."""
    
    def verify(self, patch, collected_data):
        """Override method gate dengan logika sendiri."""
        
        # 1. Jalankan test suite
        test_result = self._run_tests(patch)
        
        if not test_result['passed']:
            return self._fail(patch, test_result['errors'])
        
        # 2. Bandingkan metrik
        metrics_comparison = self._compare_metrics(
            collected_data['before'],
            self._simulate_after(collected_data['before'], patch)
        )
        
        # 3. Business rule validation
        business_check = self._validate_business_rules(patch)
        
        if not business_check['passed']:
            return self._fail(patch, business_check['reason'])
        
        # 4. Final decision
        if metrics_comparison['improvement'] > self.config['pass_threshold']:
            return self._pass(patch, metrics_comparison)
        elif metrics_comparison['improvement'] < -self.config['fail_threshold']:
            return self._fail(patch, 'Metrics worsened')
        else:
            return self._skip(patch)
    
    def _run_tests(self, patch):
        """Run custom test suite."""
        result = subprocess.run(
            ['pytest', 'tests/'],
            capture_output=True,
            text=True,
            timeout=120
        )
        
        return {
            'passed': result.returncode == 0,
            'errors': result.stderr[-500:] if result.returncode != 0 else [],
            'output': result.stdout[-500:]
        }
    
    def _validate_business_rules(self, patch):
        """Validasi aturan bisnis spesifik."""
        rules = {
            'no_api_key_in_code': 'API_KEY' not in patch.get('code', ''),
            'max_file_size': len(patch.get('code', '')) < 50000,
            'no_breaking_changes': self._check_breaking_changes(patch)
        }
        
        failed_rules = [k for k, v in rules.items() if not v]
        
        return {
            'passed': len(failed_rules) == 0,
            'reason': f"Failed rules: {failed_rules}" if failed_rules else None
        }
    
    def _check_breaking_changes(self, patch):
        """Cek apakah perubahan akan memecah fungsionalitas existing."""
        # Implementasi
        return True
```

---

## Registrasi Custom Components

```python
# main.py — Entry point untuk RSI custom

from custom_collector import MyAgentCollector
from custom_evaluator import MyAgentEvaluator
from custom_improver import MyAgentImprover
from custom_gate import MyAgentGate

def main():
    config = load_config('my-rsi-config.yaml')
    
    # Registrasi custom components
    collector = MyAgentCollector(config)
    evaluator = MyAgentEvaluator(config)
    improver = MyAgentImprover(config)
    gate = MyAgentGate(config)
    
    # Jalankan siklus
    data = collector.collect()
    gaps = evaluator.evaluate(data)
    patches = improver.improve(gaps)
    
    for patch in patches:
        decision = gate.verify(patch, {'before': data})
        if decision == 'PASS':
            apply_patch(patch)
            log_improvement(patch)
        elif decision == 'FAIL':
            rollback(patch)
    
    generate_report()

if __name__ == '__main__':
    main()
```

---

## Yang Bisa Di-Customize

| Komponen | Customization | Contoh |
|----------|---------------|--------|
| **Collector** | Sumber data, format, frekuensi | REST API, database, file watcher |
| **Evaluator** | Logika evaluasi, threshold, weighting | ML-based anomaly detection |
| **Improver** | Target, jenis perubahan, approach | Prompt engineering, code gen, config tuning |
| **Gate** | Test suite, business rules, approval flow | Multi-stage approval, A/B testing |

---

## Best Practices

1. **Start Simple:** Mulai dengan Base classes, customisasi bertahap
2. **Test di Isolasi:** Gunakan dry-run mode untuk test tanpa perubahan nyata
3. **Log Everything:** Setiap decision harus bisa di-audit
4. **Human in the Loop:** Untuk perubahan kritis, selalu ada human review
5. **Monitor Regresi:** Pantau metrik setelah setiap improvement
6. **Iterate:** Tuning threshold dan logika berdasarkan data historis
