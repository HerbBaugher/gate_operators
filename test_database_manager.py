import os
import sys
import tempfile


PROJECT_DIR = os.path.abspath(os.path.dirname(__file__))


def _reset_db_singleton():
    import database_manager

    database_manager.DatabaseManager._instance = None


def test_database_path_is_absolute():
    with tempfile.TemporaryDirectory() as tmpdir:
        old_cwd = os.getcwd()
        try:
            os.chdir(tmpdir)
            sys.path.insert(0, PROJECT_DIR)
            import database_manager

            db = database_manager.DatabaseManager()
            try:
                assert os.path.isabs(db.db_path), db.db_path
                assert os.path.samefile(db.db_path, os.path.join(PROJECT_DIR, 'gate_quotes.db'))
            finally:
                db.conn.close()
        finally:
            os.chdir(old_cwd)


def test_get_item_options_returns_db_entries():
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = os.path.join(tmpdir, 'proposal_test.db')
        sys.path.insert(0, PROJECT_DIR)
        import database_manager

        _reset_db_singleton()
        db = database_manager.DatabaseManager(db_path=db_path)
        try:
            db.add_gate('Auto Gate', 'Swing gate', 450.0, 'AC Motor', '12V', '300kg', '4m', '18', 'Test')
            db.add_accessory('Safety Sensor', 'Photo eye', 60.0, 'Safety', 'All gates', 'Plastic', 'Test')

            options = db.get_item_options()

            assert any('Auto Gate' in label for label in options['gates'])
            assert any('Safety Sensor' in label for label in options['accessories'])
        finally:
            db.conn.close()
            _reset_db_singleton()


if __name__ == '__main__':
    test_database_path_is_absolute()
    test_get_item_options_returns_db_entries()
    print('tests: OK')
