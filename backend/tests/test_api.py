"""Integration coverage for Atlas account, persistence, ownership and progress flows."""
import os
import tempfile
import unittest

DB_FILE = tempfile.NamedTemporaryFile(suffix='.db', delete=False)
DB_FILE.close()
os.environ['DATABASE_URL'] = f"sqlite:///{DB_FILE.name.replace(os.sep, '/')}"
os.environ['SECRET_KEY'] = 'test-only-atlas-secret'

from app import create_app, db  # noqa: E402
from app.models.daily_progress import DailyProgress  # noqa: E402


class AtlasApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = create_app()
        cls.app.config.update(TESTING=True)

    @classmethod
    def tearDownClass(cls):
        with cls.app.app_context():
            db.drop_all()
            db.engine.dispose()
        if hasattr(cls, 'restarted_app'):
            with cls.restarted_app.app_context():
                db.engine.dispose()
        try:
            os.unlink(DB_FILE.name)
        except FileNotFoundError:
            pass

    def setUp(self):
        self.client = self.app.test_client()

    def test_end_to_end_persistence_and_ownership(self):
        allowed_origin = self.client.get('/api/auth/me', headers={'Origin': 'http://127.0.0.1:3000'})
        self.assertEqual(allowed_origin.headers.get('Access-Control-Allow-Origin'), 'http://127.0.0.1:3000')
        preflight = self.client.options('/api/auth/register', headers={
            'Origin': 'http://localhost:3001',
            'Access-Control-Request-Method': 'POST',
            'Access-Control-Request-Headers': 'content-type',
        })
        self.assertEqual(preflight.headers.get('Access-Control-Allow-Origin'), 'http://localhost:3001')
        allowed_write = self.client.post('/api/auth/logout', headers={'Origin': 'http://192.168.1.4:3001'}, json={})
        self.assertEqual(allowed_write.status_code, 200)
        self.assertEqual(allowed_write.headers.get('Access-Control-Allow-Origin'), 'http://192.168.1.4:3001')
        rejected = self.client.post('/api/auth/logout', headers={'Origin': 'https://untrusted.example'}, json={})
        self.assertEqual(rejected.status_code, 403)
        self.assertEqual(self.client.get('/api/dashboard/summary').status_code, 401)
        registration = self.client.post('/api/auth/register', json={
            'full_name': 'Atlas Tester', 'email': 'tester@example.com',
            'password': 'correct-horse-42', 'confirm_password': 'correct-horse-42',
        })
        self.assertEqual(registration.status_code, 201)
        self.assertNotIn('password_hash', registration.get_json()['data']['user'])
        project_response = self.client.post('/api/projects', json={
            'category': 'academic', 'title': 'Study mathematics',
            'description': 'Build problem-solving fluency', 'current_level': 'beginner',
            'desired_outcome': 'Solve intermediate problems independently',
            'daily_available_minutes': 45, 'difficulty': 'gradual',
        })
        self.assertEqual(project_response.status_code, 201)
        project_id = project_response.get_json()['data']['project']['id']
        generated = self.client.post(f'/api/projects/{project_id}/generate-roadmap')
        self.assertEqual(generated.status_code, 200)
        self.assertEqual(generated.get_json()['data']['total_days'], 30)
        day_one = generated.get_json()['data']['roadmap'][0]
        self.assertGreaterEqual(len(day_one['tasks']), 2)
        task_id = day_one['tasks'][0]['id']
        self.assertEqual(self.client.patch(f'/api/tasks/{task_id}/completion', json={'is_completed': True}).status_code, 200)
        analytics = self.client.get(f'/api/projects/{project_id}/analytics').get_json()['data']['analytics']
        self.assertEqual(analytics['completed_tasks'], 1)

        # A second Flask app instance uses the same SQLite file, simulating restart.
        restarted = create_app()
        type(self).restarted_app = restarted
        restarted.config.update(TESTING=True)
        with restarted.test_client() as client:
            self.assertEqual(client.post('/api/auth/login', json={'email': 'tester@example.com', 'password': 'correct-horse-42'}).status_code, 200)
            persisted = client.get(f'/api/projects/{project_id}/roadmap').get_json()['data']['roadmap']
            self.assertEqual(len(persisted), 30)
            self.assertTrue(persisted[0]['tasks'][0]['is_completed'])
            self.assertEqual(client.patch(f'/api/tasks/{task_id}/completion', json={'is_completed': False}).status_code, 200)
            self.assertFalse(client.get(f'/api/projects/{project_id}/roadmap').get_json()['data']['roadmap'][0]['tasks'][0]['is_completed'])
            self.assertEqual(client.get(f'/api/projects/{project_id}/analytics').get_json()['data']['analytics']['completed_tasks'], 0)

        # A different account cannot read, mutate, or delete the first account's project.
        self.client.post('/api/auth/register', json={
            'full_name': 'Second User', 'email': 'second@example.com',
            'password': 'another-secure-pass', 'confirm_password': 'another-secure-pass',
        })
        self.assertEqual(self.client.get(f'/api/projects/{project_id}').status_code, 404)
        self.assertEqual(self.client.get(f'/api/projects/{project_id}/roadmap').status_code, 404)
        self.assertEqual(self.client.delete(f'/api/projects/{project_id}').status_code, 404)

        with self.app.test_client() as owner:
            owner.post('/api/auth/login', json={'email': 'tester@example.com', 'password': 'correct-horse-42'})
            self.assertEqual(owner.patch(f'/api/projects/{project_id}', json={'status': 'paused'}).status_code, 200)
            self.assertEqual(owner.patch(f'/api/projects/{project_id}', json={'status': 'active'}).status_code, 200)
            self.assertEqual(owner.delete(f'/api/projects/{project_id}').status_code, 200)
        with self.app.app_context():
            self.assertEqual(DailyProgress.query.filter_by(project_id=project_id).count(), 0)


if __name__ == '__main__':
    unittest.main()
