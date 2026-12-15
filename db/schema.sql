CREATE TABLE IF NOT EXISTS rest (id TEXT PRIMARY KEY, n INTEGER UNIQUE, name TEXT, lat REAL, lon REAL, address TEXT, website TEXT, menu_url TEXT, place_id TEXT, booking TEXT, hash TEXT);
CREATE VIRTUAL TABLE IF NOT EXISTS docs USING fts5(body, tokenize = 'trigram remove_diacritics 1');
CREATE TABLE IF NOT EXISTS searches (term TEXT PRIMARY KEY, n INTEGER NOT NULL DEFAULT 0, results INTEGER, first_seen TEXT, last_seen TEXT);
CREATE TABLE IF NOT EXISTS meta (k TEXT PRIMARY KEY, v TEXT);
