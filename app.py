from flask import Flask, render_template, request
from models import db, Book
import requests
import os

app = Flask(__name__)

# ------------ DATABASE CONFIGURATION ---------------
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///books.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

with app.app_context():
    db.create_all()

GOOGLE_API_URL = 'https://www.googleapis.com/books/v1/volumes'


# ------------ GOOGLE BOOKS API FUNCTION ------------
def search_google_books(title):
    params = {"q": title, "maxResults": 1}

    try:
        response = requests.get(GOOGLE_API_URL, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()

        if "items" not in data:
            return None

        book = data["items"][0]["volumeInfo"]

        return {
            "title": book.get("title", "N/A"),
            "authors": ", ".join(book.get("authors", [])),
            "pageCount": book.get("pageCount", "N/A"),
            "categories": ", ".join(book.get("categories", [])),
            "averageRating": book.get("averageRating", "N/A")
        }

    except Exception:
        return None


# -------------- ROUTE: HOME + SEARCH ----------------
@app.route('/', methods=['GET', 'POST'])
def index():
    result = None

    if request.method == "POST":
        title = request.form.get("title")
        if title:
            result = search_google_books(title)

            if result:
                # Save to database
                new_book = Book(
                    title=result["title"],
                    authors=result["authors"],
                    pageCount=result["pageCount"],
                    categories=result["categories"],
                    averageRating=result["averageRating"]
                )
                db.session.add(new_book)
                db.session.commit()

    # Load entire search history
    history = Book.query.all()

    return render_template("index.html", result=result, history=history)

@app.route('/delete/<int:book_id>', methods=['POST'])
def delete_book(book_id):
    book = Book.query.get(book_id)
    if book:
        db.session.delete(book)
        db.session.commit()
    return ("", 204)  # Return empty response so form can redirect


if __name__ == "__main__":
    app.run(debug=True)
