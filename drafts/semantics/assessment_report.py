#!/usr/bin/env python3
"""Validate the optional ODPS semantic assessment report development profile."""
import argparse
import json
import math
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

from jsonschema import Draft202012Validator, FormatChecker

HERE = Path(__file__).resolve().parent
SCHEMA = json.loads((HERE / 'schema/assessment-report.json').read_text(encoding='utf-8'))
FORMAT_CHECKER = FormatChecker()


@FORMAT_CHECKER.checks('uri-reference')
def valid_uri_reference(value):
    """Check URI-reference syntax without resolving the reference."""
    if not isinstance(value, str) or re.search(r'[\s\x00-\x1f\x7f]|%(?![0-9A-Fa-f]{2})', value):
        return False
    try:
        parsed = urlsplit(value)
        _ = parsed.hostname
        return True
    except ValueError:
        return False


def _metric(numerator, denominator):
    return {
        'method': 'odps-field-coverage-v1-draft',
        'numerator': numerator,
        'denominator': denominator,
        'value': (200 * numerator + denominator) // (2 * denominator),
    }


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('duplicate JSON object key')
        result[key] = value
    return result


def _invalid_constant(value):
    raise ValueError('non-finite JSON number')


def coverage_metrics(fields):
    """Calculate draft coverage over completed and evaluated fields only."""
    complete = [f for f in fields if f['search']['status'] == 'complete']
    evaluated = [f for f in complete if f['mapping']['status'] != 'notEvaluated']
    result = {}
    if complete:
        result['candidateCoverage'] = _metric(
            sum(f['search']['candidateCount'] > 0 for f in complete), len(complete)
        )
    if evaluated:
        result['mappingCoverage'] = _metric(
            sum(f['mapping']['status'] in ('proposed', 'accepted') for f in evaluated),
            len(evaluated),
        )
        result['acceptedCoverage'] = _metric(
            sum(f['mapping']['status'] == 'accepted' for f in evaluated), len(evaluated)
        )
    return result


def check(report):
    """Return structural and cross-field problems; do not fetch references."""
    if 'date-time' not in FORMAT_CHECKER.checkers:
        return ['date-time format checker unavailable; install requirements-dev.txt']
    errors = [
        '/{}: {}'.format('/'.join(map(str, e.absolute_path)), e.message)
        for e in Draft202012Validator(SCHEMA, format_checker=FORMAT_CHECKER).iter_errors(report)
    ]
    if errors:
        return errors
    paths = set()
    for field in report['fields']:
        path = field['path']
        if path in paths:
            errors.append('duplicate field path: ' + path)
        paths.add(path)
        candidates = field.get('candidates', [])
        uris = [item['conceptUri'] for item in candidates]
        if len(uris) != len(set(uris)):
            errors.append(path + ': duplicate concept URI')
        count = field['search'].get('candidateCount')
        if count is not None and len(candidates) > count:
            errors.append(path + ': listed candidates exceed candidateCount')
        selected = field['mapping'].get('conceptUri')
        if selected is not None and selected not in uris:
            errors.append(path + ': mapping concept is not listed as a candidate')
        for candidate in candidates:
            for score in candidate.get('scores', []):
                lower, upper = score['scale']['minimum'], score['scale']['maximum']
                numbers = (lower, upper, score['value'])
                if (any(isinstance(number, float) and not math.isfinite(number) for number in numbers)
                        or lower >= upper or not lower <= score['value'] <= upper):
                    errors.append(path + ': score is outside its declared scale')
    phase_ids = set()
    attempted = set()
    phase_candidates = {}
    for phase in report['process']['phases']:
        phase_id = phase['id']
        if phase['status'] == 'complete' and 'error' in phase:
            errors.append(phase_id + ': complete phase cannot contain an error')
        if phase_id in phase_ids:
            errors.append('duplicate process phase id: ' + phase_id)
        for dependency in phase.get('dependsOn', []):
            if dependency not in phase_ids:
                errors.append(phase_id + ': dependency must identify an earlier phase: ' + dependency)
        phase_ids.add(phase_id)
        phase_paths = set()
        for field_result in phase.get('fieldResults', []):
            path = field_result['path']
            if path not in paths:
                errors.append(phase_id + ': process field is outside the declared report scope: ' + path)
            if path in phase_paths:
                errors.append(phase_id + ': duplicate process field: ' + path)
            phase_paths.add(path)
            if field_result['status'] == 'complete' and 'error' in field_result:
                errors.append(phase_id + ': complete field result cannot contain an error')
            if phase['status'] == 'complete' and field_result['status'] in ('partial', 'failed'):
                errors.append(phase_id + ': complete phase contains an incomplete field result')
            outcome = field_result.get('outcome', {})
            related = field_result.get('relatedCandidateUri')
            if related is not None and related not in field_result.get('candidateUris', []):
                errors.append(phase_id + ': related candidate is not listed in the phase candidates: ' + path)
            if ('conceptUri' in outcome and 'candidateUris' in field_result
                    and outcome['conceptUri'] not in field_result['candidateUris']):
                errors.append(phase_id + ': outcome concept is not among the recorded phase candidates')
            for search in field_result.get('searches', []):
                if search['status'] != 'notRun':
                    attempted.add(path)
                phase_candidates.setdefault(path, set()).update(search.get('candidateUris', []))
                if search['status'] == 'complete' and 'error' in search:
                    errors.append(phase_id + ': complete search cannot contain an error')
                if len(search.get('candidateUris', [])) > search.get('candidateCount', 0):
                    errors.append(phase_id + ': listed search candidates exceed candidateCount')
                if field_result['status'] == 'complete' and search['status'] in ('partial', 'failed'):
                    errors.append(phase_id + ': complete field result contains an incomplete search')
    for field in report['fields']:
        path = field['path']
        if field['search']['status'] == 'notSearched' and path in attempted:
            errors.append(path + ': search is marked notSearched but a phase records an attempted search')
        count = field['search'].get('candidateCount')
        if count is not None and len(phase_candidates.get(path, set())) > count:
            errors.append(path + ': phase candidate URIs exceed the field candidateCount')
    expected = coverage_metrics(report['fields'])
    if report['metrics'] != expected:
        errors.append('metrics do not match the defined coverage method and field data')
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('report', type=Path)
    args = parser.parse_args()
    try:
        report = json.loads(args.report.read_text(encoding='utf-8'), object_pairs_hook=_unique_object,
                            parse_constant=_invalid_constant)
        errors = check(report)
    except (OSError, UnicodeError, ValueError) as exc:
        print('ERROR: cannot read report: ' + str(exc), file=sys.stderr)
        return 1
    for error in errors:
        print('ERROR: ' + error, file=sys.stderr)
    if errors:
        return 1
    print('REPORT STRUCTURE AND PROFILE COUNTS VALID; EVIDENCE AND CORRECTNESS NOT VERIFIED')
    return 0


if __name__ == '__main__':
    sys.exit(main())
