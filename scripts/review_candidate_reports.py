#!/usr/bin/env python3
"""Require complete, consistent three-platform evidence for a compiler candidate."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from qualify_compiler_candidate import SHA, SUITES, validate_identity, QualificationError

PLATFORMS = {
    'ubuntu-latest': 'linux',
    'windows-latest': 'win32',
    'macos-15': 'darwin',
}
MAX_REPORT_BYTES = 512 * 1024
STATUSES = {'pass', 'fail', 'timeout', 'error'}


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f'duplicate JSON key: {key}')
        result[key] = value
    return result


def read_report(path: Path) -> dict:
    if path.is_symlink() or path.parent.is_symlink() or not path.is_file():
        raise ValueError('missing or non-regular report')
    with path.open('rb') as handle:
        data = handle.read(MAX_REPORT_BYTES + 1)
    if len(data) > MAX_REPORT_BYTES:
        raise ValueError('report exceeds size limit')
    report = json.loads(data.decode('utf-8'), object_pairs_hook=unique_object)
    if not isinstance(report, dict):
        raise ValueError('report must be a JSON object')
    return report


def inspect_report(report: dict, *, course: str, version: str, commit: str,
                   platform: str) -> list[str]:
    expected = {
        'course_commit': course, 'candidate_version': version,
        'candidate_commit': commit, 'platform': platform,
    }
    for name, value in expected.items():
        if report.get(name) != value:
            raise ValueError(f'{name} differs from requested identity')
    if type(report.get('schema_version')) is not int or report['schema_version'] != 1:
        raise ValueError('unsupported schema version')
    if report.get('publication_verified') is not True:
        raise ValueError('published release identity was not verified')
    rows = report.get('suites')
    if not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows):
        raise ValueError('invalid suite inventory')
    if [row.get('suite') for row in rows] != [name for name, _, _ in SUITES]:
        raise ValueError('suite inventory differs from qualification contract')
    failures = []
    for row in rows:
        status = row.get('status')
        code = row.get('returncode')
        if not isinstance(status, str) or status not in STATUSES:
            raise ValueError('unknown suite status')
        if status in {'pass', 'fail'}:
            if type(code) is not int or (code == 0) != (status == 'pass'):
                raise ValueError('suite status contradicts exit code')
        elif code is not None:
            raise ValueError('timeout/error must not have an exit code')
        if status != 'pass':
            failures.append(f"{row['suite']}: {status}")
    if report.get('passed') is not (not failures):
        raise ValueError('overall verdict contradicts suite outcomes')
    return failures


def summarize(root: Path, *, course: str, version: str, commit: str,
              matrix_result: str, attempt: str) -> dict:
    validate_identity(version, commit)
    if not SHA.fullmatch(course):
        raise QualificationError('course commit must be a full lowercase SHA')
    if matrix_result not in {'success', 'failure', 'cancelled', 'skipped'}:
        raise QualificationError('unknown qualification job result')
    if not re.fullmatch(r'[1-9][0-9]{0,8}', attempt):
        raise QualificationError('attempt must be a positive canonical run attempt')
    expected_dirs = {f'candidate-{attempt}-{runner}' for runner in PLATFORMS}
    errors = []
    if root.is_symlink():
        raise QualificationError('report root must not be a symlink')
    if root.exists():
        if not root.is_dir():
            raise QualificationError('report root is not a regular directory')
        unexpected = sorted(p.name for p in root.iterdir() if p.name not in expected_dirs)
        if unexpected:
            errors.append('unexpected artifacts: ' + ', '.join(unexpected))
    records = []
    for runner, platform in PLATFORMS.items():
        folder = root / f'candidate-{attempt}-{runner}'
        record = {'runner': runner, 'platform': platform, 'status': 'invalid', 'failures': []}
        try:
            path = folder / 'candidate-report.json'
            if folder.is_dir() and not folder.is_symlink():
                if {p.name for p in folder.iterdir()} != {path.name}:
                    raise ValueError('artifact must contain exactly one candidate report')
            report = read_report(path)
            failures = inspect_report(report, course=course, version=version,
                                      commit=commit, platform=platform)
            record.update(status='fail' if failures else 'pass', failures=failures)
        except (OSError, ValueError, RecursionError) as error:
            record['failures'] = [str(error)]
        records.append(record)
    if matrix_result != 'success':
        errors.append(f'qualification matrix result: {matrix_result}')
    return {
        'schema_version': 1, 'course_commit': course, 'candidate_version': version,
        'candidate_commit': commit, 'matrix_result': matrix_result, 'run_attempt': attempt,
        'platforms': records, 'errors': errors,
        'passed': not errors and all(row['status'] == 'pass' for row in records),
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reports', required=True, type=Path)
    parser.add_argument('--attempt', required=True)
    parser.add_argument('--course-commit', required=True)
    parser.add_argument('--version', required=True)
    parser.add_argument('--commit', required=True)
    parser.add_argument('--matrix-result', required=True)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args(argv)
    try:
        summary = summarize(args.reports, course=args.course_commit,
                            version=args.version, commit=args.commit,
                            matrix_result=args.matrix_result, attempt=args.attempt)
        with args.output.open('x', encoding='utf-8', newline='\n') as handle:
            json.dump(summary, handle, ensure_ascii=False, indent=2)
            handle.write('\n')
        for row in summary['platforms']:
            print(f"{row['runner']}: {row['status']}")
        print('Candidate qualification: ' + ('PASS' if summary['passed'] else 'BLOCKED'))
        return 0 if summary['passed'] else 1
    except (QualificationError, OSError, ValueError) as error:
        print(f'cannot summarize qualification: {error}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
