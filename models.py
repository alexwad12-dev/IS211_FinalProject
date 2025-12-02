from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Book(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(250))
    authors = db.Column(db.String(250))
    pageCount = db.Column(db.String(50))
    categories = db.Column(db.String(250))
    averageRating = db.Column(db.String(50))

    def __repr__(self):
        return f"<Book {self.title}>"
