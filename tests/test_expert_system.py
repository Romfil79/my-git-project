import sys
import os

sys.path.append(
    os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src'))
)

from expert_system import run_expert_system  # noqa: E402


def test_small_square_solve():
    facts = {
        'rows': 5,
        'cols': 5,
        'element_type': 'float',
        'density': 0.9,
        'purpose': 'solve',
        'is_symmetric': False,
    }
    rec, rules = run_expert_system(facts)
    assert any('Гаусс' in r for r in rec)
    assert any('Правило 4' in r for r in rules)
