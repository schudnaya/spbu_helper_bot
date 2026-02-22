BEGIN TRANSACTION;
CREATE TABLE IF NOT EXISTS "admin" (
	"id"	INTEGER,
	"current_password"	TEXT NOT NULL,
	"password_updated_at"	TEXT,
	PRIMARY KEY("id" AUTOINCREMENT)
);
CREATE TABLE IF NOT EXISTS "files" (
	"id"	INTEGER,
	"path"	TEXT UNIQUE,
	"category"	TEXT,
	"material_type"	TEXT,
	"degree"	TEXT,
	"direction"	TEXT,
	"semester"	TEXT,
	"discipline"	TEXT,
	"external_url"	TEXT,
	PRIMARY KEY("id" AUTOINCREMENT)
);
CREATE TABLE IF NOT EXISTS "monthly_passwords" (
	"id"	INTEGER,
	"password"	TEXT NOT NULL,
	"month"	TEXT NOT NULL,
	"created_at"	TEXT NOT NULL,
	PRIMARY KEY("id" AUTOINCREMENT)
);
CREATE TABLE IF NOT EXISTS "search_logs" (
	"id"	INTEGER,
	"telegram_id"	INTEGER,
	"query"	TEXT,
	"created_at"	TEXT,
	PRIMARY KEY("id" AUTOINCREMENT)
);
CREATE TABLE IF NOT EXISTSAL TABLE text_index
USING fts5(
    content,
    file_id UNINDEXED
);
CREATE TABLE IF NOT EXISTS "text_index_config" (
	"k"	,
	"v"	,
	PRIMARY KEY("k")
) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS "text_index_content" (
	"id"	INTEGER,
	"c0"	,
	"c1"	,
	PRIMARY KEY("id")
);
CREATE TABLE IF NOT EXISTS "text_index_data" (
	"id"	INTEGER,
	"block"	BLOB,
	PRIMARY KEY("id")
);
CREATE TABLE IF NOT EXISTS "text_index_docsize" (
	"id"	INTEGER,
	"sz"	BLOB,
	PRIMARY KEY("id")
);
CREATE TABLE IF NOT EXISTS "text_index_idx" (
	"segid"	,
	"term"	,
	"pgno"	,
	PRIMARY KEY("segid","term")
) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS "users" (
	"id"	INTEGER,
	"telegram_id"	INTEGER NOT NULL UNIQUE,
	"is_authorized"	INTEGER DEFAULT 0,
	"direction"	TEXT,
	"course"	INTEGER,
	"semester"	INTEGER,
	"access_month"	TEXT,
	PRIMARY KEY("id" AUTOINCREMENT)
);
COMMIT;
