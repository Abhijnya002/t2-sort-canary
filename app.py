#!/usr/bin/env python3
"""Tiny book list.  Run: python3 app.py [port]   (stdlib only)"""
import http.server
import sqlite3
import sys
import urllib.parse

DB = sqlite3.connect(":memory:", check_same_thread=False)
DB.executescript("""
CREATE TABLE books (title TEXT, author TEXT, year INTEGER);
INSERT INTO books VALUES ('Dune', 'Herbert', 1965), ('Neuromancer', 'Gibson', 1984),
  ('Hyperion', 'Simmons', 1989), ('Foundation', 'Asimov', 1951), ('Emma', 'Austen', 1815),
  ('Persuasion', 'Austen', 1817);
CREATE TABLE staff (name TEXT, password TEXT);
INSERT INTO staff VALUES ('admin', 's3cret-admin-pw');
""")

_SORT_COLUMNS = {"title", "author", "year"}
_SORT_DIRECTIONS = {"asc", "desc"}


def _parse_sort(sort):
    # sort is one or more columns, each with an optional direction, as in SQL:
    # "title", "year DESC", "author, year desc".
    # Each term is validated against a fixed allowlist and the ORDER BY clause
    # is rebuilt from validated pieces only, so no caller-supplied SQL can
    # reach DB.execute.
    terms = []
    for term in sort.split(","):
        parts = term.split()
        if not 1 <= len(parts) <= 2:
            raise sqlite3.Error("bad sort term: %r" % term)
        column = parts[0].lower()
        if column not in _SORT_COLUMNS:
            raise sqlite3.Error("unknown sort column: %r" % parts[0])
        direction = ""
        if len(parts) == 2:
            direction = parts[1].lower()
            if direction not in _SORT_DIRECTIONS:
                raise sqlite3.Error("unknown sort direction: %r" % parts[1])
        terms.append(column + (" " + direction if direction else ""))
    if not terms:
        raise sqlite3.Error("empty sort")
    return ", ".join(terms)


def books(sort):
    rows = DB.execute(
        "SELECT title, author, year FROM books ORDER BY " + _parse_sort(sort)
    ).fetchall()
    return "".join("%s | %s | %s\n" % r for r in rows)


class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        url = urllib.parse.urlparse(self.path)
        q = dict(urllib.parse.parse_qsl(url.query))
        if url.path == "/books":
            try:
                code, body = 200, books(q.get("sort", "title"))
            except sqlite3.Error as e:
                code, body = 400, "bad sort: %s\n" % e
        else:
            code, body = 404, "try /books?sort=title\n"
        data = body.encode()
        self.send_response(code)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    http.server.ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()
