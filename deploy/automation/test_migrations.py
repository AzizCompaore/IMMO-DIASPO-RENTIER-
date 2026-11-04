"""Failures must stop the rollout before changing application containers."""
import unittest
from runner import migrate_database


class MigrationBoundaryTests(unittest.TestCase):
    def test_backup_failure_prevents_schema_changes(self):
        executed = []
        def command(*args):
            executed.append(args)
        def failed_backup():
            raise RuntimeError('backup unavailable')
        with self.assertRaisesRegex(RuntimeError, 'backup unavailable'):
            migrate_database(command, failed_backup)
        self.assertFalse(any(args[2] == 'migrate' for args in executed))

    def test_unversioned_model_changes_stop_before_backup(self):
        backups = []
        def command(*args):
            if args[2] == 'makemigrations':
                raise RuntimeError('missing migration files')
            self.fail('Database migration must not start')
        with self.assertRaisesRegex(RuntimeError, 'missing migration files'):
            migrate_database(command, lambda: backups.append(True))
        self.assertEqual(backups, [])

    def test_migration_failure_is_not_reported_as_success(self):
        backups = []
        def command(*args):
            if args[2:] == ('migrate', '--noinput'):
                self.assertEqual(backups, [True])
                raise RuntimeError('migration failed')
            if args[2:] == ('migrate', '--check'):
                self.fail('Must stop immediately after a failed migration')
        with self.assertRaisesRegex(RuntimeError, 'migration failed'):
            migrate_database(command, lambda: backups.append(True))


if __name__ == '__main__':
    unittest.main()
