"""Step 3, data: a tiny stand-in ERP with cryptic names, decoded in one place.

All rows are made up. Cost prices sit next to sale prices, as they often do,
and must never leave the customer's network.
"""
import datetime
import hashlib
import json
import sqlite3

SCHEMA = """
CREATE TABLE ITMMST (ITNBR TEXT PRIMARY KEY, ITDSC TEXT, UNPRC INTEGER, UNCST INTEGER);
CREATE TABLE STKBAL (ITNBR TEXT PRIMARY KEY, QTYOH INTEGER);
CREATE TABLE CUSMST (CUSNO TEXT PRIMARY KEY, CRSTS TEXT);
CREATE TABLE ORDHDR (ORDNO INTEGER PRIMARY KEY, CUSNO TEXT, CUSPO TEXT, ORDDT INTEGER);
INSERT INTO ITMMST VALUES ('BRG-100','Ball bearing 20mm',1250,700),
                          ('SEAL-7','Shaft seal',340,150),
                          ('BELT-A42','V-belt A42',899,410);
INSERT INTO STKBAL VALUES ('BRG-100',500),('SEAL-7',40),('BELT-A42',0);
INSERT INTO CUSMST VALUES ('C001','A'),('C002','H');
"""
# Every column the connector depends on. An ERP patch that moves one must be noticed.
MAPPED = {"ITMMST": {"ITNBR", "ITDSC", "UNPRC"}, "STKBAL": {"ITNBR", "QTYOH"},
          "CUSMST": {"CUSNO", "CRSTS"}, "ORDHDR": {"ORDNO", "CUSNO", "CUSPO", "ORDDT"}}
CREDIT_CODES = {"A": "ok", "H": "on hold"}
PART_NUMBERS = {"ACME-BEARING": "BRG-100", "ACME-SEAL": "SEAL-7", "ACME-BELT": "BELT-A42"}


class BadFile(Exception):
    pass


def new_database() -> sqlite3.Connection:
    db = sqlite3.connect(":memory:")
    db.executescript(SCHEMA)
    return db


def decode_date(cyyddd: int) -> datetime.date:
    """126360 -> century 1 (2000s), year 26, day 360 of that year."""
    century, rest = divmod(cyyddd, 100_000)
    year, day = divmod(rest, 1000)
    return datetime.date(1900 + 100 * century + year, 1, 1) + datetime.timedelta(days=day - 1)


def decode_money(stored: int) -> float:
    return stored / 100                       # two implied decimals


def changed_tables(db) -> list:
    """Tables where a mapped column has gone missing."""
    return [table for table, columns in MAPPED.items()
            if not columns <= {row[1] for row in db.execute(f"PRAGMA table_info({table})")}]


def export_items(db) -> tuple:
    """The nightly file: named columns only, plus a manifest to check it against."""
    rows = [{"item": i, "description": d, "price": decode_money(p)}
            for i, d, p in db.execute("SELECT ITNBR, ITDSC, UNPRC FROM ITMMST ORDER BY ITNBR")]
    body = json.dumps(rows)
    return body, {"rows": len(rows), "sha256": hashlib.sha256(body.encode()).hexdigest()}


def load_file(body: str, manifest: dict) -> dict:
    """Accept the whole file or none of it."""
    if hashlib.sha256(body.encode()).hexdigest() != manifest["sha256"]:
        raise BadFile("checksum does not match")
    rows = json.loads(body)
    if len(rows) != manifest["rows"]:
        raise BadFile("row count does not match")
    return {row["item"]: row for row in rows}
