# E-commerce Store

A small online shop built with Flask + SQLite. You can browse products, add
them to a cart (kept in your session), and checkout which saves the order to
the database. Products are seeded automatically on first run.

## features

- product grid with prices
- session-based shopping cart with quantities
- add / remove items, live cart badge
- checkout that records the order and clears the cart

## run

```bash
pip install flask
python app.py
```

open http://127.0.0.1:5000

tags: python, flask, backend, sqlite

cart logic was the fun part, figuring out how to keep it in the session.
