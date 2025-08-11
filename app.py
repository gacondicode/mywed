from flask import Flask, render_template, request, redirect, url_for, flash
from models import db, Book
import os
import time
from sqlalchemy.exc import OperationalError

app = Flask(__name__)
app.secret_key = os.getenv('FLASK_SECRET', 'devsecret')

# Lấy DATABASE_URL từ env, mặc định dùng service name `db` trong docker-compose
DATABASE_URL = os.getenv(
    'DATABASE_URL',
    'postgresql://postgres:mypassword@db:5432/bookstore'
)
app.config['SQLALCHEMY_DATABASE_URI'] = DATABASE_URL
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

# Thử kết nối lại nhiều lần nếu DB chưa sẵn sàng
with app.app_context():
    for _ in range(10):
        try:
            db.create_all()
            break
        except OperationalError:
            print("⏳ Waiting for database to be ready...")
            time.sleep(2)

@app.route('/')
def index():
    books = Book.query.order_by(Book.id.desc()).all()
    return render_template('index.html', books=books)

@app.route('/add', methods=['GET', 'POST'])
def add_book():
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        author = request.form.get('author', '').strip()
        price = request.form.get('price', '0').strip()
        if not title:
            flash('Title is required', 'danger')
            return redirect(url_for('add_book'))
        try:
            price_val = float(price) if price else 0.0
        except:
            price_val = 0.0
        b = Book(title=title, author=author, price=price_val)
        db.session.add(b)
        db.session.commit()
        flash('Book added', 'success')
        return redirect(url_for('index'))
    return render_template('add_book.html')

@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_book(id):
    book = Book.query.get_or_404(id)
    if request.method == 'POST':
        book.title = request.form.get('title', book.title).strip()
        book.author = request.form.get('author', book.author).strip()
        try:
            book.price = float(request.form.get('price', book.price))
        except:
            pass
        db.session.commit()
        flash('Book updated', 'success')
        return redirect(url_for('index'))
    return render_template('edit_book.html', book=book)

@app.route('/delete/<int:id>', methods=['POST'])
def delete_book(id):
    book = Book.query.get_or_404(id)
    db.session.delete(book)
    db.session.commit()
    flash('Book deleted', 'success')
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
