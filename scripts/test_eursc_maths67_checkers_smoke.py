"""European School maths S6-S7: the answer checkers of Phase 1 (docs/EURSC_MATHS_S6_S7_GENERATORS_PLAN.md).

`generators/shared/answer_checkers_s67.py` registers the checkers the S7 map needs (exact_value, rounded, limit,
expression, complex, point, vector3, direction, exact_list, plane, interval). Checks:
1. each one marks right answers right in the forms pupils write (unicode signs, implicit multiplication, the lessons'
   interval notation, any multiple for a direction or a plane) and wrong answers wrong (TABLE);
2. a right value in the wrong form is refused with a note, and marked ``wrong_form`` (FORMS);
3. hostile or broken text never raises, never takes long, and gets a line of feedback (HOSTILE);
4. the GCSE and S4/S5 checkers are untouched: every one is still the function `answer_checkers` defines, and the new
   names are all SymPy types (session-bound keys only).
"""
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from generators.shared import answer_checkers as AC  # noqa: E402
from generators.shared import answer_checkers_s67 as S67  # noqa: E402

ISSUES = []
NEW = ('exact_value', 'rounded', 'limit', 'expression', 'complex', 'point', 'vector3', 'direction', 'exact_list',
       'plane', 'interval')

# (answer type, key, pupil answer, marked right?)
TABLE = [
('complex','3-4*i|alg','3 − 4i',True),('complex','3-4*i|alg','-4i+3',True),('complex','3-4*i|alg','5e^(-i0.927)',False),
('complex','2*e^(i*pi/3)|exp','2e^(iπ/3)',True),('complex','2*e^(i*pi/3)|exp','1+√3 i',False),('complex','2*e^(i*pi/3)|exp','2e^(i7π/3)',False),
('complex','-2*i|exp','2e^(-iπ/2)',True),('complex','-2*i|exp','2e^(i3π/2)',False),('complex','1+i','1 + j',False),('complex','1+i','1+i',True),
('exact_value','ln(3)/2','ln3/2',True),('exact_value','ln(3)/2','½ln 3',True),('exact_value','ln(3)/2','0.549',False),('exact_value','ln(3)/2','ln(√3)',True),
('exact_value','2*sqrt(5)','√20',True),('exact_value','1/2','0.5',True),('exact_value','1/2','0,5',True),('exact_value','e^2','e²',True),('exact_value','ln(2)','log2',False),
('rounded','4.62|0.01','4.62',True),('rounded','4.62|0.01','4.63',True),('rounded','4.62|0.01','4.6',False),('rounded','4.62|0.01','4.6213',True),('rounded','4.62|0.01','4,62',True),('rounded','4.62|0.01','4.65',False),
('limit','oo','+∞',True),('limit','oo','∞',True),('limit','oo','-∞',False),('limit','-oo','−∞',True),('limit','3/2','1.5',True),('limit','3/2','∞',False),('limit','0','0',True),
('expression','6*x-2','6x − 2',True),('expression','6*x-2',"f'(x) = 2(3x−1)",True),('expression','6*x-2','6x+2',False),
('expression','(x+1)*e^x','xe^x + e^x',True),('expression','(x+1)*e^x','e^x(x+1)',True),('expression','2*e^(2*x)','2e^2x',False),
('expression','ln(2*x+5)*3/2','1.5ln(2x+5)',True),('expression','3/(2*x+5)','3/(2x+5)',True),('expression','-cos(2*x)/2+1/2','(1-cos 2x)/2',True),
('expression','-cos(2*x)/2+1/2','sin²x',True),('expression','-cos(2*x)/2+1/2','sin^2(x)',True),('expression','x^3+1','x³ + 1 + C',False),('expression','ln(x)','lnx',True),('expression','sin(2*x)','sin2x',True),
('expression','ln(2*x)','ln2x',True),('expression','x*ln(x)','xlnx',True),('expression','2^x*ln(2)','2^x ln2',True),('expression','6*t-2|t','6t-2',True),
('point','(1, -2, 3)','(1, −2, 3)',True),('point','(1, -2, 3)','1;-2;3',True),('point','(1, -2, 3)','(1, -2)',False),('point','(1/2, 3)','(0.5, 3)',True),('point','(1, -2, 3)','P(1,-2,3)',True),
('vector3','(2, -1, 3)','(2,-1,3)',True),('vector3','(2, -1, 3)','(-2,1,-3)',False),
('direction','(1, 2, -2)','(-2, -4, 4)',True),('direction','(1, 2, -2)','(0,0,0)',False),('direction','(1, 2, -2)','(1, 2, 2)',False),
('plane','2*x-y+3*z=7','2x − y + 3z = 7',True),('plane','2*x-y+3*z=7','-4x+2y-6z+14=0',True),('plane','2*x-y+3*z=7','2x-y+3z=8',False),('plane','2*x-y+3*z=7','2x-y+3z',False),
('exact_list','pi/6, 5*pi/6','5π/6, π/6',True),('exact_list','pi/6, 5*pi/6','x = π/6 or x = 5π/6',True),('exact_list','pi/6, 5*pi/6','π/6',False),('exact_list','0, ln(3)','ln 3; 0',True),('exact_list','2+3i, 2-3i|cplx','z = 2 − 3i or z = 2 + 3i',True),('exact_list','2+3i, 2-3i|cplx','2+3i',False),('exact_list','2+3i, 2-3i|cplx','2+3i, -2-3i',False),
('interval',']-2, 3]',']−2, 3]',True),('interval',']-2, 3]','(-2,3]',True),('interval',']-2, 3]','[-2,3]',False),('interval',']-2, 3]','-2 < x ≤ 3',True),
('interval',']-oo, 1[ U ]2, +oo[',']-∞,1[∪]2,+∞[',True),('interval',']-oo, 1[ U ]2, +oo[','(-oo,1)U(2,oo)',True),('interval',']-oo, 1[ U ]2, +oo[',']-∞,1[',False),
('interval','[ln(2), +oo[','[ln 2, +∞[',True),('interval','[ln(2), +oo[','x ≥ ln2',True),('interval','R','ℝ',True),('interval','R\\{1}','ℝ∖{1}',True),('interval','R\\{1}',']-∞,1[∪]1,+∞[',True),
('interval',']-oo, 4]','[-∞, 4]',False),('interval',']-oo, 4]','x<=4',True),
]

# (answer type, key, pupil answer, words the feedback must contain): right value, wrong form
FORMS = [
    ('exact_value', 'ln(3)/2', '0.549', 'exact'),
    ('exact_value', '2*sqrt(5)', '4.472', 'exact'),
    ('complex', '1-i|alg', '√2e^(-iπ/4)', 'a + bi'),
    ('complex', '1+i|alg', '√2e^(iπ/4)', 'a + bi'),
    ('complex', '-2*i|exp', '2e^(i3π/2)', ']−π, π]'),
    ('complex', '-2*i|exp', '-2i', 'r·e^(iθ)'),
    ('rounded', '4.62|0.01', '4.6', 'accuracy'),
]

HOSTILE = ['', '   ', 'import os', '__import__("os")', '()' * 60, '(' * 150, 'x' * 300, '9^9^9^9', '(x+1)^99999',
           'e^(e^(e^(e^(e^(x)))))', ']]]', '[1,', '1/0', 'ln(-1)', 'sqrt(-4)', 'oo-oo', '{1,2}', "'x'", 'x;y', '∞∞']


def issue(where, detail):
    ISSUES.append((where, detail))


def check_table():
    for answer_type, key, user, expected in TABLE:
        try:
            r = AC.check_answer(answer_type, key, user)
        except Exception as exc:  # noqa: BLE001
            issue(f'{answer_type} {key!r} {user!r}', f'raised {exc!r}')
            continue
        if bool(r['correct']) != expected:
            issue(f'{answer_type} {key!r} {user!r}', f'marked {r["correct"]}, expected {expected} ({r["feedback"]})')


def check_forms():
    for answer_type, key, user, words in FORMS:
        r = AC.check_answer(answer_type, key, user)
        if r['correct'] or not r.get('wrong_form') or words not in r['feedback']:
            issue(f'{answer_type} {key!r} {user!r}', f'expected a wrong-form note with {words!r}, got {r}')


def check_hostile():
    keys = {'exact_value': '2', 'rounded': '4.62|0.01', 'limit': 'oo', 'expression': '6*x-2', 'complex': '1+i',
            'point': '(1, 2, 3)', 'vector3': '(1, 2, 3)', 'direction': '(1, 2, 3)', 'exact_list': '1, 2',
            'plane': 'x+y+z=1', 'interval': ']-2, 3]'}
    for answer_type, key in keys.items():
        for text in HOSTILE:
            start = time.perf_counter()
            try:
                r = AC.check_answer(answer_type, key, text)
            except Exception as exc:  # noqa: BLE001
                issue(f'{answer_type} {text[:30]!r}', f'raised {exc!r}')
                continue
            took = time.perf_counter() - start
            if took > 2.0:
                issue(f'{answer_type} {text[:30]!r}', f'took {took:.1f} s')
            if r['correct'] or not r['feedback']:
                issue(f'{answer_type} {text[:30]!r}', f'hostile text marked {r["correct"]} with feedback {r["feedback"]!r}')


def check_registry():
    for name in NEW:
        fn = AC.CHECKERS.get(name)
        if fn is None or fn.__module__ != S67.__name__:
            issue(name, 'not registered by answer_checkers_s67')
        if name not in AC.SYMPY_ANSWER_TYPES:
            issue(name, 'not in SYMPY_ANSWER_TYPES (a client could choose the type)')
    for name, fn in AC.CHECKERS.items():
        if name not in NEW and fn.__module__ != AC.__name__:
            issue(name, f'a GCSE or S4/S5 checker now comes from {fn.__module__}')


def main():
    check_table()
    check_forms()
    check_hostile()
    check_registry()
    for where, detail in ISSUES:
        print(f'FAIL {where}: {detail}')
    print(f'{len(TABLE)} answers, {len(FORMS)} wrong forms, {len(HOSTILE) * len(NEW)} hostile texts checked')
    if ISSUES:
        sys.exit(1)
    print('eursc maths S6-S7 checkers smoke: OK')


if __name__ == '__main__':
    main()
