import importlib.util
import os
import unittest
from pathlib import Path

import psycopg2

path = Path(__file__).parents[1] / 'task2-docker' / 'app' / 'app.py'
spec = importlib.util.spec_from_file_location('notes', path)
notes = importlib.util.module_from_spec(spec)
spec.loader.exec_module(notes)


class NotesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        notes.init_db()
        cls.client = notes.app.test_client()

    def test_round_trip(self):
        response = self.client.post('/notes', json={'text': 'integration-test'})
        self.assertEqual(response.status_code, 201)
        note_id = response.json['id']
        rows = self.client.get('/notes').json
        self.assertTrue(any(r['id'] == note_id and r['text'] == 'integration-test' for r in rows))

    def test_reject_empty(self):
        self.assertEqual(self.client.post('/notes', json={'text': '  '}).status_code, 400)

    def test_health(self):
        self.assertEqual(self.client.get('/health').json, {'status': 'ok'})

    def test_database_unavailable(self):
        original = notes.DB_CONFIG.copy()
        try:
            notes.DB_CONFIG['port'] = 1
            with self.assertRaises(psycopg2.OperationalError):
                notes.get_conn(retries=1, delay=0)
        finally:
            notes.DB_CONFIG.update(original)


if __name__ == '__main__':
    unittest.main()
