import json, os, urllib.request
import psycopg2
from flask import Flask, jsonify

app = Flask(__name__)
FILES_URL = os.environ["FILES_URL"]


@app.route("/api/status")
def status():
    out = {"backend": True, "db": False, "files": False, "items": [], "file_data": {}}
    try:
        c = psycopg2.connect(host=os.environ["DB_HOST"], port=os.environ["DB_PORT"], dbname="demo",
                             user="demo", password="demo", connect_timeout=2)
        cur = c.cursor()
        cur.execute("select id, name from items order by id")
        out["items"] = [{"id": i, "name": n} for i, n in cur.fetchall()]
        out["db"] = True
        c.close()
    except Exception as e:
        out["db_error"] = str(e).strip()
    try:
        out["file_data"] = json.load(urllib.request.urlopen(FILES_URL + "/data.json", timeout=2))
        out["files"] = True
    except Exception as e:
        out["files_error"] = str(e)
    return jsonify(out)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
