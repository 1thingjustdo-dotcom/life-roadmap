CREATE TABLE IF NOT EXISTS state (id INTEGER PRIMARY KEY CHECK(id=1), revision INTEGER NOT NULL, body TEXT NOT NULL, updated_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS daily_backup(day TEXT PRIMARY KEY, revision INTEGER NOT NULL, body TEXT NOT NULL, updated_at TEXT NOT NULL);
CREATE TRIGGER IF NOT EXISTS state_insert_backup AFTER INSERT ON state BEGIN
 INSERT INTO daily_backup(day,revision,body,updated_at) VALUES(date(NEW.updated_at,'+9 hours'),NEW.revision,NEW.body,NEW.updated_at) ON CONFLICT(day) DO UPDATE SET revision=excluded.revision,body=excluded.body,updated_at=excluded.updated_at;
 DELETE FROM daily_backup WHERE day NOT IN (SELECT day FROM daily_backup ORDER BY day DESC LIMIT 30);
END;
CREATE TRIGGER IF NOT EXISTS state_update_backup AFTER UPDATE ON state BEGIN
 INSERT INTO daily_backup(day,revision,body,updated_at) VALUES(date(NEW.updated_at,'+9 hours'),NEW.revision,NEW.body,NEW.updated_at) ON CONFLICT(day) DO UPDATE SET revision=excluded.revision,body=excluded.body,updated_at=excluded.updated_at;
 DELETE FROM daily_backup WHERE day NOT IN (SELECT day FROM daily_backup ORDER BY day DESC LIMIT 30);
END;
