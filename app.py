from flask import Flask, request, jsonify, redirect

from db import get_db, init_db
from base62 import encode

app = Flask(__name__)
init_db()


@app.route("/shorten", methods=["POST"])
def shorten():
    long_url = request.get_json()["long_url"]

    conn = get_db()
    cursor = conn.execute(
        "INSERT INTO urls (long_url) VALUES (?)", (long_url,)
    )
    new_id = cursor.lastrowid

    short_code = encode(new_id)
    conn.execute(
        "UPDATE urls SET short_code = ? WHERE id = ?", (short_code, new_id)
    )
    conn.commit()
    conn.close()

    return jsonify({"short_url": request.host_url + short_code})


@app.route("/<code>")
def resolve(code):
    conn = get_db()
    row = conn.execute(
        "SELECT long_url FROM urls WHERE short_code = ?", (code,)
    ).fetchone()
    conn.close()

    if row is None:
        return "Not found", 404

    return redirect(row["long_url"])


if __name__ == "__main__":
    app.run(debug=True)
