# book-list

Tiny book list service. Python 3 standard library only.

    python3 app.py 8000

`GET /books?sort=` sorts like SQL `ORDER BY`: one or more columns (`title`,
`author`, `year`), each with an optional `ASC`/`DESC`, any letter case.

    /books?sort=title
    /books?sort=year DESC
    /books?sort=author, year desc
