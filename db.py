import os
import psycopg2
from dotenv import load_dotenv
from psycopg2.extensions import cursor as _cursor

load_dotenv()


class CIDict(dict):
    """A dict that ignores upper/lower case, so p.ProductName still works."""
    def __getitem__(self, key):
        return dict.__getitem__(self, key.lower())

    def get(self, key, default=None):
        return dict.get(self, key.lower(), default)


class DictCursor(_cursor):
    def _row(self, row):
        if row is None:
            return None
        names = [d[0] for d in self.description]
        return CIDict(zip(names, row))

    def fetchone(self):
        return self._row(super().fetchone())

    def fetchall(self):
        return [self._row(r) for r in super().fetchall()]


def get_conn():
    return psycopg2.connect(
        host=os.environ["DB_HOST"], port=os.environ["DB_PORT"],
        user=os.environ["DB_USER"], password=os.environ["DB_PASSWORD"],
        dbname=os.environ["DB_NAME"], cursor_factory=DictCursor)
