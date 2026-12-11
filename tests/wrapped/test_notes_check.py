#!/usr/bin/env python3
"""Exercise the checker shipped with the standalone skill through its CLI."""
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import importlib.util

CHECKER = Path(__file__).resolve().parents[2] / 'skills/whatsapp-wrapped/scripts/check.py'
STATS = {
    'people': [{'name': 'Inès'}, {'name': 'Gaspard'}, {'name': 'Dana'}],
    'awards': {'loudest': 'Inès', 'speed_demon': 'Inès'},
    'award_samples': {
        'loudest': ['Inès (26 Mar 10:34): The cake has arrived'],
        'speed_demon': ['Gaspard (26 Mar 10:33): Is the cake here?  →  Inès (26 Mar 10:34): The cake has arrived',
                        'Dana (26 Mar 10:35): Is it good?  →  Inès (26 Mar 10:36): Very good'],
    },
    'digest': {'months': {'03': ['26 Mar 10:34 Inès: The cake has arrived']}, 'busy_days': {}, 'laugh_moments': []},
}
NOTES = {
    'award_lines': {'loudest': 'Inès said “cake has arrived”'},
    'moments': [{'date': '26 Mar', 'who': 'Inès', 'quote': 'cake has arrived', 'line': 'Inès brought the cake'}],
    'speed_exchange': {'who': 'Gaspard', 'ask': 'Is the cake here?', 'ask_time': '10:33',
                       'reply': 'cake has arrived', 'reply_time': '10:34'},
}


class NotesCheckerTest(unittest.TestCase):
    def run_checker(self, notes):
        with tempfile.TemporaryDirectory() as directory:
            stats_path, notes_path = Path(directory) / 'stats.json', Path(directory) / 'notes.json'
            stats_path.write_text(json.dumps(STATS), encoding='utf-8')
            notes_path.write_text(json.dumps(notes), encoding='utf-8')
            return subprocess.run([sys.executable, str(CHECKER), str(stats_path), str(notes_path)],
                                  capture_output=True, text=True)

    def test_valid_notes_and_planted_attribution_errors(self):
        self.assertEqual(self.run_checker(NOTES).returncode, 0)
        variants = []
        bad = copy.deepcopy(NOTES); bad['moments'][0]['line'] = 'Le calcul parfait de Gaspard'; variants.append(bad)
        bad = copy.deepcopy(NOTES); bad['moments'][0]['who'] = 'Gaspard'; variants.append(bad)
        bad = copy.deepcopy(NOTES); bad['award_lines']['loudest'] = 'Gaspard said “cake has arrived”'; variants.append(bad)
        bad = copy.deepcopy(NOTES); bad['award_lines']['loudest'] = 'Inès said «Is the cake here?»'; variants.append(bad)
        bad = copy.deepcopy(NOTES); bad['speed_exchange']['reply'] = 'Very good'; variants.append(bad)
        bad = copy.deepcopy(NOTES); bad['speed_exchange']['ask_time'] = '10:35'; variants.append(bad)
        bad = copy.deepcopy(NOTES); bad['speed_exchange']['who'] = 'Inès'; variants.append(bad)
        for variant in variants:
            with self.subTest(variant=variant):
                result = self.run_checker(variant)
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertIn('FAIL', result.stdout)

    def test_apostrophes_are_not_quotes(self):
        notes = copy.deepcopy(NOTES)
        notes['award_lines']['loudest'] = "Inès's cake arrived"
        self.assertEqual(self.run_checker(notes).returncode, 0)

    def test_missing_input_is_error(self):
        result = subprocess.run([sys.executable, str(CHECKER), '/missing/stats.json', '/missing/notes.json'],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)

    def test_quote_marks_names_and_awards(self):
        cases = [
            ('Inès said „cake has arrived“', True),
            ('Inès said ״cake has arrived״', True),
            ('Inès said „an invented cake“', False),
            ('Inès said „cake has arrived', False),
            ('Inès said אב״ג', True),
        ]
        for line, valid in cases:
            notes = copy.deepcopy(NOTES)
            notes['award_lines']['loudest'] = line
            with self.subTest(line=line):
                self.assertEqual(self.run_checker(notes).returncode, 0 if valid else 1)
        for line, valid in [('The “cake has arrived” day', True), ('The “invented cake” day', False)]:
            notes = copy.deepcopy(NOTES)
            notes['moments'][0]['line'] = line
            self.assertEqual(self.run_checker(notes).returncode, 0 if valid else 1)
        notes = copy.deepcopy(NOTES)
        notes['award_lines']['invented'] = 'A winner'
        self.assertEqual(self.run_checker(notes).returncode, 1)
        notes = copy.deepcopy(NOTES)
        notes['award_lines']['ghost'] = 'A winner'
        self.assertEqual(self.run_checker(notes).returncode, 1)

    def test_overlapping_names_and_quote_referring_to_someone_else(self):
        spec = importlib.util.spec_from_file_location('notes_checker', CHECKER)
        checker = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(checker)
        people = {'Ann', 'Ann Smith', 'Dana'}
        self.assertTrue(checker.valid_line('Ann Smith said “Dana brought cake”', 'Ann Smith', people, ['Dana brought cake']))
        self.assertFalse(checker.valid_line('Ann said “Dana brought cake”', 'Ann Smith', people, ['Dana brought cake']))
        self.assertFalse(checker.valid_line('Ann Smith said “Dana brought pie”', 'Ann Smith', people, ['Dana brought cake']))
        self.assertFalse(checker.valid_line('Annie said cake', 'Ann Smith', people, ['cake'], {'Ann': 'Annie'}))
        self.assertTrue(checker.valid_line('Smithy said cake', 'Ann Smith', people, ['cake'], {'Ann Smith': 'Smithy'}))
        self.assertFalse(checker.valid_line('Dana said cake', 'Ann Smith', people, ['cake'], {'Ann Smith': 'Dana'}))
        self.assertFalse(checker.valid_line('Ann said cake', 'Dana', people, ['cake']))
        self.assertTrue(checker.valid_line('Ann Smith said cake', 'Ann Smith', people, ['cake']))
        self.assertFalse(checker.valid_line('Ann said cake', 'Ann Smith', {'Ann Smith', 'Ann Jones'}, ['cake']))
        self.assertFalse(checker.valid_line('לדנה עוגה', 'יוסי', {'דנה', 'יוסי'}, ['עוגה']))
        self.assertTrue(checker.valid_line('לדנה עוגה', 'דנה', {'דנה', 'יוסי'}, ['עוגה']))
        self.assertTrue(checker.valid_line('צה"ל ובשנות ה־\'90s', 'דנה', {'דנה'}, []))
        self.assertTrue(checker.valid_line("rock 'n' roll", 'Dana', {'Dana'}, []))
        self.assertFalse(checker.valid_line("Dana said '90'", 'Dana', {'Dana'}, ['91']))

    def test_arabic_attribution_prefixes_and_quotes(self):
        spec = importlib.util.spec_from_file_location('notes_checker', CHECKER)
        checker = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(checker)
        people = {'سارة', 'علي'}
        for line in ('وعلي رد', 'بعلي رد', 'لعلي رد'):
            with self.subTest(line=line):
                self.assertFalse(checker.valid_line(line, 'سارة', people, []))
        self.assertTrue(checker.valid_line('بسارة رد', 'سارة', people, []))
        self.assertTrue(checker.valid_line('سارة قالت «وصلت الكعكة»', 'سارة', people, ['وصلت الكعكة']))

    def test_generated_export_through_writer_and_checker(self):
        root = CHECKER.parents[3]
        with tempfile.TemporaryDirectory() as directory:
            directory = Path(directory)
            subprocess.run([sys.executable, str(root / 'tests/wrapped/gen_exports.py'), str(directory)],
                           check=True, capture_output=True, text=True)
            export = next((directory / 'ios_eu').glob('*.zip'))
            result = subprocess.run([sys.executable, str(CHECKER.parent / 'wrapped.py'), 'analyze', str(export), '--year', '2026'],
                                    check=True, capture_output=True, text=True)
            stats = json.loads(result.stdout)
            spec = importlib.util.spec_from_file_location('notes_checker', CHECKER)
            checker = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(checker)
            people = {p['name'] for p in stats['people']}
            messages = [(checker.sample(raw, people), raw[:6]) for month in stats['digest']['months'].values() for raw in month]
            messages = [(m, date) for m, date in messages if m]
            candidates = [(m, date, other) for m, date in messages for other in people if other != m[0]
                          and checker.check(stats, {'moments': [{'date': date, 'who': other,
                                                                'quote': m[2], 'line': 'A shared memory'}]})]
            self.assertTrue(candidates, 'generated samples must contain a quote missing from another person')
            message, date, other = candidates[0]
            notes = {'moments': [{'date': date, 'who': message[0], 'quote': message[2], 'line': 'A shared memory'}]}
            stats_path, notes_path = directory / 'stats.json', directory / 'notes.json'
            stats_path.write_text(json.dumps(stats), encoding='utf-8')
            def run():
                notes_path.write_text(json.dumps(notes), encoding='utf-8')
                return subprocess.run([sys.executable, str(CHECKER), str(stats_path), str(notes_path)], capture_output=True, text=True)
            fixture_check = [sys.executable, str(root / 'tests/wrapped/check.py'),
                             str(export.parent / 'truth.json'), str(stats_path), str(notes_path)]
            self.assertEqual(run().returncode, 0)
            subprocess.run(fixture_check, check=True, capture_output=True)
            notes['moments'][0]['who'] = other
            swapped = run()
            self.assertEqual(swapped.returncode, 1, swapped.stdout + swapped.stderr)
            combined = subprocess.run(fixture_check, capture_output=True, text=True)
            self.assertEqual(combined.returncode, 1, combined.stdout + combined.stderr)
            self.assertIn('quote does not match the named sender', combined.stdout)


if __name__ == '__main__':
    unittest.main()
