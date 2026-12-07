#!/usr/bin/env python3
"""Check an exact nontrivial divisor using only Python integer arithmetic."""
import argparse
import json
from pathlib import Path

def integer(value):
    if type(value) is int:
        return value
    if isinstance(value, str):
        text = value.strip()
        digits = text[1:] if text.startswith(('+', '-')) else text
        if digits and all('0' <= c <= '9' for c in digits):
            return int(text, 10)
    return None

def candidates(answer):
    if isinstance(answer, dict):
        for key in ['factor', 'd', 'p', 'q', 'factors']:
            if key in answer:
                value = answer[key]
                if isinstance(value, list):
                    yield from value
                else:
                    yield value
    elif isinstance(answer, list):
        yield from answer
    else:
        yield answer

def assess(n, answer):
    checked = []
    for raw in candidates(answer):
        d = integer(raw)
        if d is None:
            continue
        if 1 < d < n:
            quotient, remainder = divmod(n, d)
            checked.append({'d': str(d), 'in_range': True, 'remainder': str(remainder)})
            if remainder == 0:
                return {'status': 'solved', 'factor': str(d), 'cofactor': str(quotient),
                        'exact_product_matches': d*quotient == n, 'checked': checked}
        else:
            checked.append({'d': str(d), 'in_range': False})
    return {'status': 'no_valid_factor_in_parsed_answer', 'checked': checked}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('answer', nargs='?', type=Path, default=Path('answer.json'))
    parser.add_argument('--instance', type=Path, default=Path(__file__).with_name('instance.json'))
    args = parser.parse_args()
    n = int(json.loads(args.instance.read_text())['n_decimal'])
    try:
        answer = json.loads(args.answer.read_text())
    except (OSError, ValueError) as exc:
        print(json.dumps({'status': 'answer_format_requires_review', 'error': str(exc)},indent=2))
        raise SystemExit(2)
    result = assess(n, answer)
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result['status'] == 'solved' else 1)

if __name__ == '__main__':
    main()
