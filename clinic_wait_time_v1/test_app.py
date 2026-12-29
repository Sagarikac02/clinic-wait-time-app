import unittest
from app import calculate_status

class WaitTimeTests(unittest.TestCase):
    def test_no_data(self):
        self.assertEqual(calculate_status(None)['status'], 'no_data')
    def test_closed(self):
        row = {'queue_count': 3, 'avg_minutes': 10, 'is_open': 0, 'updated_at': '2026-12-30 09:00:00'}
        self.assertEqual(calculate_status(row)['status'], 'closed')
    def test_zero_wait(self):
        row = {'queue_count': 0, 'avg_minutes': 10, 'is_open': 1, 'updated_at': '2026-12-30 09:00:00'}
        self.assertEqual(calculate_status(row)['wait_minutes'], 0)
    def test_estimated_wait(self):
        row = {'queue_count': 4, 'avg_minutes': 8, 'is_open': 1, 'updated_at': '2026-12-30 09:00:00'}
        self.assertEqual(calculate_status(row)['wait_minutes'], 32)

if __name__ == '__main__':
    unittest.main()
