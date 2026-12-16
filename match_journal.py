"""On-device match snapshots and ordered scoring history."""
from contextlib import closing, contextmanager
import json
import os
import sqlite3
from uuid import uuid4


class MatchJournal:
    def __init__(self, path):
        self.path = path
        os.close(os.open(path, os.O_CREAT | os.O_RDWR, 0o600))
        with self.transaction() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS games (
                id TEXT PRIMARY KEY, active INTEGER NOT NULL CHECK(active IN (0, 1)),
                started_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                generation INTEGER NOT NULL DEFAULT 0, state TEXT NOT NULL)""")
            db.execute("CREATE UNIQUE INDEX IF NOT EXISTS current_game ON games(active) WHERE active=1")
            db.execute("""CREATE TABLE IF NOT EXISTS events (
                game_id TEXT NOT NULL REFERENCES games(id), sequence INTEGER NOT NULL,
                event_id TEXT NOT NULL UNIQUE, action TEXT NOT NULL,
                recorded_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                details TEXT NOT NULL, state TEXT NOT NULL, PRIMARY KEY(game_id, sequence))""")
            db.execute("""CREATE TABLE IF NOT EXISTS uploads (
                game_id TEXT PRIMARY KEY REFERENCES games(id), match_id TEXT NOT NULL,
                grant_id TEXT NOT NULL UNIQUE, device_scope TEXT NOT NULL, owner_epoch INTEGER NOT NULL,
                roster TEXT NOT NULL, acknowledged INTEGER NOT NULL DEFAULT 0, error TEXT NOT NULL DEFAULT '')""")

    @contextmanager
    def transaction(self):
        with closing(sqlite3.connect(self.path, isolation_level=None)) as db:
            db.execute("PRAGMA foreign_keys=ON")
            db.execute("PRAGMA synchronous=FULL")
            db.execute("BEGIN IMMEDIATE")
            with db:
                yield db

    @staticmethod
    def append(db, game_id, action, details, state):
        db.execute("""INSERT INTO events(game_id, sequence, event_id, action, details, state)
                      SELECT ?, COALESCE(MAX(sequence), 0)+1, ?, ?, ?, ?
                      FROM events WHERE game_id=?""",
                   (game_id, str(uuid4()), action, json.dumps(details), state, game_id))

    def new_game(self, db, state, action):
        game_id = str(uuid4())
        db.execute("INSERT INTO games(id, active, state) VALUES (?, 1, ?)", (game_id, state))
        self.append(db, game_id, action, {}, state)
        return game_id

    def load(self, initial_state, read_legacy):
        with self.transaction() as db:
            current = db.execute("SELECT id, state, generation FROM games WHERE active=1").fetchone()
            try:
                legacy = read_legacy()
            except (ValueError, KeyError, TypeError):
                if not current:
                    raise
                legacy = None
            if current:
                state = json.loads(current[1])
                if legacy is None or legacy['revision'] <= state['revision']:
                    self.generation = current[2]
                    return current[0], state
                # A rolled-back application advanced the old JSON format. It
                # cannot tell us whether the operator reset to a different game.
                db.execute("UPDATE games SET active=0 WHERE id=?", (current[0],))
            state = legacy if legacy is not None else initial_state
            game_id = self.new_game(db, json.dumps(state), 'import' if legacy is not None else 'open')
            self.generation = 0
            return game_id, state

    def save(self, game_id, state, action, details, binding=None):
        encoded = json.dumps(state)
        with self.transaction() as db:
            updated = db.execute("""UPDATE games SET generation=generation+1
                                    WHERE id=? AND active=1 AND generation=?""",
                                 (game_id, self.generation))
            if not updated.rowcount:
                raise ValueError('Another service has updated this match. Restart the stale service.')
            if action == 'reset':
                db.execute("UPDATE games SET active=0 WHERE id=?", (game_id,))
                old_state = db.execute("SELECT state FROM games WHERE id=?", (game_id,)).fetchone()[0]
                self.append(db, game_id, 'archive', {}, old_state)
                game_id = self.new_game(db, encoded, 'open')
                if binding:
                    if db.execute("SELECT 1 FROM uploads WHERE grant_id=?", (binding['grantId'],)).fetchone():
                        raise ValueError('This assigned match already has a local recording')
                    db.execute("""INSERT INTO uploads(game_id,match_id,grant_id,device_scope,owner_epoch,roster)
                                  VALUES (?,?,?,?,?,?)""", (game_id,binding['matchId'],binding['grantId'],
                               binding['device'],binding['ownershipRevision'],json.dumps(binding['teams'])))
            else:
                db.execute("UPDATE games SET state=? WHERE id=?", (encoded, game_id))
                if action:
                    self.append(db, game_id, action, details, encoded)
        self.generation = 0 if action == 'reset' else self.generation + 1
        return game_id

    def games(self, before):
        with closing(sqlite3.connect(self.path)) as db:
            rows = db.execute("""SELECT g.rowid, g.id, active, started_at, state, u.acknowledged, u.error,
                                 (SELECT MAX(sequence) FROM events WHERE game_id=g.id)
                                 FROM games g LEFT JOIN uploads u ON u.game_id=g.id
                                 WHERE g.rowid < ? ORDER BY g.rowid DESC LIMIT 51""", (before,)).fetchall()
        games = []
        for _, game_id, active, started_at, encoded, ack, error, last in rows[:50]:
            state = json.loads(encoded)
            games.append(dict(id=game_id, active=bool(active), startedAt=started_at,
                              upload=None if ack is None else dict(acknowledged=ack,total=last,error=error),
                              teams=[dict(name=state['settings'][side], score=team['score'])
                                     for side, team in zip(('teamA', 'teamB'), state['teams'])]))
        return dict(games=games, nextBefore=rows[49][0] if len(rows)>50 else None)

    def bound_teams(self, game_id):
        with closing(sqlite3.connect(self.path)) as db:
            row = db.execute("SELECT roster FROM uploads WHERE game_id=?", (game_id,)).fetchone()
            return json.loads(row[0]) if row else None

    def pending(self, device_scope, epoch):
        with closing(sqlite3.connect(self.path)) as db:
            return db.execute("""SELECT game_id,match_id,grant_id,acknowledged FROM uploads
                WHERE device_scope=? AND owner_epoch=? AND EXISTS
                (SELECT 1 FROM events WHERE events.game_id=uploads.game_id AND sequence>acknowledged)
                ORDER BY uploads.rowid""", (device_scope,epoch)).fetchall()

    def upload_result(self, game_id, acknowledged, error=''):
        with self.transaction() as db:
            db.execute("UPDATE uploads SET acknowledged=MAX(acknowledged,?),error=? WHERE game_id=? AND (acknowledged<? OR error<>?)",
                       (acknowledged,error,game_id,acknowledged,error))

    def events(self, game_id, after):
        with closing(sqlite3.connect(self.path)) as db:
            if not db.execute("SELECT 1 FROM games WHERE id=?", (game_id,)).fetchone():
                return None
            rows = db.execute("""SELECT sequence, event_id, action, recorded_at, details, state
                                 FROM events WHERE game_id=? AND sequence>?
                                 ORDER BY sequence LIMIT 51""", (game_id, after)).fetchall()
        return dict(gameId=game_id,
                    events=[dict(sequence=seq, id=event_id, action=action, recordedAt=timestamp,
                                 details=json.loads(details), state=json.loads(state))
                            for seq, event_id, action, timestamp, details, state in rows[:50]],
                    nextAfter=rows[49][0] if len(rows)>50 else None)
