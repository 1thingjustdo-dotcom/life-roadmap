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
-- Idea vault (V3.78). The Worker also creates these on first use.
CREATE TABLE IF NOT EXISTS idea (id TEXT PRIMARY KEY, space TEXT NOT NULL, kind TEXT NOT NULL, title TEXT NOT NULL, doc TEXT NOT NULL, pick INTEGER NOT NULL DEFAULT 0, done_at TEXT, deleted_at TEXT, created_at TEXT NOT NULL, seen_at TEXT NOT NULL, updated_at TEXT NOT NULL, rev INTEGER NOT NULL DEFAULT 1);
CREATE TABLE IF NOT EXISTS idea_config (id INTEGER PRIMARY KEY CHECK(id=1), body TEXT NOT NULL, rev INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS idea_image (id TEXT PRIMARY KEY, mime TEXT NOT NULL, data BLOB NOT NULL, created_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS idea_book (id TEXT PRIMARY KEY, doc TEXT NOT NULL, deleted_at TEXT, created_at TEXT NOT NULL, updated_at TEXT NOT NULL, rev INTEGER NOT NULL DEFAULT 1);
CREATE TABLE IF NOT EXISTS idea_task (idea_id TEXT PRIMARY KEY, state TEXT NOT NULL);
-- Independence planner (V5.50). The Worker also creates these on first use.
CREATE TABLE IF NOT EXISTS independence (v INTEGER PRIMARY KEY, data TEXT NOT NULL, stamp INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS independence_key (id INTEGER PRIMARY KEY CHECK(id=1), k TEXT NOT NULL);
-- Videos and channels found through the official YouTube service (V5.55). The Worker also creates these on first use.
CREATE TABLE IF NOT EXISTS yt_video (id TEXT PRIMARY KEY, kind TEXT NOT NULL, lang TEXT NOT NULL, channel TEXT NOT NULL, title TEXT NOT NULL, posted TEXT NOT NULL, views INTEGER, likes INTEGER, comments INTEGER, found TEXT NOT NULL, at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS yt_channel (id TEXT PRIMARY KEY, name TEXT NOT NULL, url TEXT NOT NULL, lang TEXT NOT NULL, subs INTEGER, joined TEXT, why TEXT, hidden INTEGER NOT NULL DEFAULT 0, at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS yt_face (id TEXT PRIMARY KEY, pic TEXT NOT NULL, at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS yt_note (id TEXT PRIMARY KEY, body TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS yt_run (id INTEGER PRIMARY KEY CHECK(id=1), body TEXT NOT NULL);

CREATE TABLE IF NOT EXISTS push_key (id INTEGER PRIMARY KEY CHECK(id=1), pub TEXT NOT NULL, priv TEXT NOT NULL, origin TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS push_device (id TEXT PRIMARY KEY, endpoint TEXT NOT NULL, p256dh TEXT NOT NULL, auth TEXT NOT NULL, name TEXT NOT NULL, created_at INTEGER NOT NULL, ok_at INTEGER);
CREATE TABLE IF NOT EXISTS push_item (id TEXT PRIMARY KEY, at INTEGER NOT NULL, title TEXT NOT NULL, body TEXT NOT NULL, open TEXT NOT NULL, sent INTEGER NOT NULL DEFAULT 0);
CREATE INDEX IF NOT EXISTS push_item_due ON push_item(sent,at);
CREATE TABLE IF NOT EXISTS push_rev (id INTEGER PRIMARY KEY CHECK(id=1), rev INTEGER NOT NULL);
