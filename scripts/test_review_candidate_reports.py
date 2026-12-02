"""Exercise report aggregation with complete and adversarial offline fixtures."""
import json
import tempfile
import unittest
from pathlib import Path

import review_candidate_reports as review

COURSE = 'a' * 40
COMMIT = 'b' * 40
VERSION = '0.0.8-alpha.1'
ATTEMPT = '2'


class ReportReviewTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / 'reports'
        self.root.mkdir()
        for runner, platform in review.PLATFORMS.items():
            self.write(runner, self.good(platform))

    def good(self, platform):
        return dict(schema_version=1, course_commit=COURSE, candidate_commit=COMMIT,
                    candidate_version=VERSION, platform=platform, publication_verified=True,
                    suites=[dict(suite=name, status='pass', returncode=0)
                            for name, _, _ in review.SUITES], passed=True)

    def path(self, runner):
        return self.root / f'candidate-{ATTEMPT}-{runner}' / 'candidate-report.json'

    def write(self, runner, report):
        path = self.path(runner)
        path.parent.mkdir(exist_ok=True)
        path.write_text(json.dumps(report), encoding='utf-8')

    def summarize(self, matrix='success'):
        return review.summarize(self.root, course=COURSE, version=VERSION,
                                commit=COMMIT, matrix_result=matrix, attempt=ATTEMPT)

    def test_complete_three_platforms_pass(self):
        report = self.summarize()
        self.assertTrue(report['passed'])
        self.assertEqual([row['status'] for row in report['platforms']], ['pass'] * 3)

    def test_missing_platform_blocks(self):
        self.path('windows-latest').unlink()
        report = self.summarize()
        self.assertFalse(report['passed'])
        self.assertEqual(report['platforms'][1]['status'], 'invalid')

    def test_failed_matrix_blocks_even_with_three_valid_reports(self):
        for matrix in ('failure', 'cancelled', 'skipped'):
            with self.subTest(matrix=matrix):
                self.assertFalse(self.summarize(matrix)['passed'])

    def test_wrong_identity_or_unpublished_blocks(self):
        for field, value in [('course_commit', COMMIT), ('candidate_commit', COURSE),
                             ('candidate_version', '0.0.7-alpha.5'), ('platform', 'linux'),
                             ('publication_verified', False), ('publication_verified', 1),
                             ('schema_version', True), ('schema_version', 2)]:
            with self.subTest(field=field, value=value):
                report = self.good('darwin')
                report[field] = value
                self.write('macos-15', report)
                self.assertFalse(self.summarize()['passed'])

    def test_partial_duplicate_or_reordered_inventory_blocks(self):
        report = self.good('linux')
        suites = report['suites']
        for rows in ([], suites[:-1], [suites[0]] * len(suites), list(reversed(suites))):
            with self.subTest(rows=rows):
                self.write('ubuntu-latest', dict(report, suites=rows))
                self.assertFalse(self.summarize()['passed'])

    def test_legitimate_failures_are_preserved(self):
        report = self.good('linux')
        report['passed'] = False
        report['suites'][0].update(status='fail', returncode=1)
        report['suites'][1].update(status='timeout', returncode=None)
        self.write('ubuntu-latest', report)
        summary = self.summarize()
        self.assertFalse(summary['passed'])
        self.assertEqual(summary['platforms'][0]['status'], 'fail')
        self.assertEqual(summary['platforms'][0]['failures'],
                         ['numbered-lessons: fail', 'guided-labs: timeout'])

    def test_inconsistent_statuses_cannot_pass(self):
        for status, code in [('pass', 1), ('pass', False), ('fail', 0),
                             ('timeout', 0), ('error', 2), ('unknown', 0), ([], 0)]:
            with self.subTest(status=status, code=code):
                report = self.good('linux')
                report['suites'][0].update(status=status, returncode=code)
                self.write('ubuntu-latest', report)
                self.assertFalse(self.summarize()['passed'])

    def test_forged_overall_pass_blocks(self):
        report = self.good('linux')
        report['suites'][0].update(status='fail', returncode=1)
        self.write('ubuntu-latest', report)
        self.assertEqual(self.summarize()['platforms'][0]['status'], 'invalid')

    def test_malformed_duplicate_or_oversize_json_blocks(self):
        path = self.path('ubuntu-latest')
        for data in (b'{', b'[]', b'\xff', b'{"a":1,"a":2}', b' ' * (review.MAX_REPORT_BYTES+1)):
            with self.subTest(size=len(data)):
                path.write_bytes(data)
                self.assertFalse(self.summarize()['passed'])

    def test_unexpected_artifact_and_extra_file_block(self):
        extra = self.root / 'candidate-other'
        extra.mkdir()
        self.assertFalse(self.summarize()['passed'])
        extra.rmdir()
        (self.path('ubuntu-latest').parent / 'extra.json').touch()
        self.assertFalse(self.summarize()['passed'])

    def test_symlink_report_blocks(self):
        path = self.path('ubuntu-latest')
        path.unlink()
        try:
            path.symlink_to(self.path('windows-latest'))
        except (OSError, NotImplementedError):
            self.skipTest('symlinks not supported')
        self.assertFalse(self.summarize()['passed'])

    def test_missing_root_produces_blocked_summary(self):
        summary = review.summarize(self.root / 'absent', course=COURSE, version=VERSION,
                                   commit=COMMIT, matrix_result='failure', attempt=ATTEMPT)
        self.assertFalse(summary['passed'])
        self.assertEqual(len(summary['platforms']), 3)

    def test_cli_emits_failure_and_refuses_to_overwrite(self):
        output = self.root.parent / 'summary.json'
        args = ['--reports', str(self.root), '--attempt', ATTEMPT, '--course-commit', COURSE, '--version', VERSION,
                '--commit', COMMIT, '--matrix-result', 'failure', '--output', str(output)]
        self.assertEqual(review.main(args), 1)
        original = output.read_bytes()
        self.assertFalse(json.loads(original)['passed'])
        self.assertEqual(review.main(args), 2)
        self.assertEqual(output.read_bytes(), original)

    def test_previous_attempt_cannot_satisfy_current_attempt(self):
        for runner in review.PLATFORMS:
            self.path(runner).parent.rename(self.root / f'candidate-1-{runner}')
        report = self.summarize()
        self.assertFalse(report['passed'])
        self.assertEqual(report['run_attempt'], ATTEMPT)
        self.assertTrue(all(row['status'] == 'invalid' for row in report['platforms']))

    def test_mixed_attempts_are_rejected(self):
        self.path('windows-latest').parent.rename(self.root / 'candidate-1-windows-latest')
        self.assertFalse(self.summarize()['passed'])

    def test_invalid_attempt_is_rejected(self):
        for attempt in ('0', '01', '-1', '../2', '2/3', '', '1234567890'):
            with self.subTest(attempt=attempt), self.assertRaises(review.QualificationError):
                review.summarize(self.root, course=COURSE, version=VERSION,
                                 commit=COMMIT, matrix_result='success', attempt=attempt)

    def test_workflow_binds_review_to_same_run_and_matrix(self):
        path = Path(review.__file__).resolve().parents[1] / '.github/workflows/compiler-candidate.yml'
        text = path.read_text(encoding='utf-8').split('\n  review:\n', 1)[1]
        for fragment in ('needs: qualify', 'if: always()', 'pattern: candidate-${{ github.run_attempt }}-*',
                         'merge-multiple: false', 'needs.qualify.result', 'steps.download.outcome',
                         '--course-commit "$GITHUB_SHA"', 'name: qualification-summary-${{ github.run_attempt }}', '--attempt "$GITHUB_RUN_ATTEMPT"'):
            self.assertIn(fragment, text)
        self.assertIn('name: candidate-${{ github.run_attempt }}-${{ matrix.os }}', path.read_text(encoding='utf-8'))
        self.assertNotIn('run-id:', text)
        self.assertNotIn('deploy-pages', text)


if __name__ == '__main__':
    unittest.main()
