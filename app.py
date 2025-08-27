from flask import Flask, render_template, request
from scraper import scrape_detik

app = Flask(__name__)

@app.route("/", methods=["GET"])
def home():
    query = request.args.get("q", "").strip()
    page = int(request.args.get("page", 1))

    articles, error_message = [], None
    if query:
        articles, error_message = scrape_detik(query, page)

    return render_template("index.html", query=query, page=page, articles=articles, error_message=error_message)

if __name__ == "__main__":
    app.run(debug=True)
