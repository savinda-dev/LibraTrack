
from flask import Flask, render_template, request, redirect, url_for, flash, session
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "libratrack-development-key"


def init_db():
    connection = sqlite3.connect("library.db")

    connection.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            isbn TEXT UNIQUE,
            category TEXT,
            quantity INTEGER NOT NULL DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS members (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            phone TEXT,
            address TEXT,
            joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.execute("""
    CREATE TABLE IF NOT EXISTS loans (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        book_id INTEGER NOT NULL,
        member_id INTEGER NOT NULL,
        borrow_date DATE NOT NULL,
        due_date DATE NOT NULL,
        return_date DATE,
        status TEXT DEFAULT 'Borrowed',
        FOREIGN KEY (book_id) REFERENCES books(id),
        FOREIGN KEY (member_id) REFERENCES members(id)
    )
""")


    connection.commit()
    connection.close()




@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        connection = sqlite3.connect("library.db")
        connection.row_factory = sqlite3.Row

        user = connection.execute(
            "SELECT * FROM users WHERE email = ?",
            (email,)
        ).fetchone()

        connection.close()

        if user and check_password_hash(user["password"], password):
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            return redirect(url_for("dashboard"))

        return "Invalid email or password!"

    return render_template("login.html")




@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect(url_for("home"))

    connection = sqlite3.connect("library.db")

    total_books = connection.execute(
        "SELECT COALESCE(SUM(quantity), 0) FROM books"
    ).fetchone()[0]

    total_members = connection.execute(
        "SELECT COUNT(*) FROM members"
    ).fetchone()[0]

    borrowed_books = connection.execute(
        "SELECT COUNT(*) FROM loans WHERE status = 'Borrowed'"
    ).fetchone()[0]

    overdue_books = connection.execute(
        """SELECT COUNT(*) FROM loans
           WHERE status = 'Borrowed'
           AND due_date < date('now')"""
    ).fetchone()[0]

    connection.close()

    return render_template(
        "dashboard.html",
        total_books=total_books,
        total_members=total_members,
        borrowed_books=borrowed_books,
        overdue_books=overdue_books
    )


@app.route("/books")
def books():
    if "user_id" not in session:
        return redirect(url_for("home"))

    connection = sqlite3.connect("library.db")
    connection.row_factory = sqlite3.Row

    books = connection.execute(
        "SELECT * FROM books ORDER BY title"
    ).fetchall()

    connection.close()

    return render_template("books.html", books=books)


@app.route("/members")
def members():
    if "user_id" not in session:
        return redirect(url_for("home"))

    connection = sqlite3.connect("library.db")
    connection.row_factory = sqlite3.Row

    members = connection.execute(
        "SELECT * FROM members ORDER BY name"
    ).fetchall()

    connection.close()

    return render_template("members.html", members=members)


@app.route("/add_member", methods=["GET", "POST"])
def add_member():
    if "user_id" not in session:
        return redirect(url_for("home"))

    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        phone = request.form["phone"]
        address = request.form["address"]

        connection = sqlite3.connect("library.db")

        try:
            connection.execute(
                """INSERT INTO members
                   (name, email, phone, address)
                   VALUES (?, ?, ?, ?)""",
                (name, email, phone, address)
            )
            connection.commit()

        except sqlite3.IntegrityError:
            connection.close()
            return "This email is already registered!"

        connection.close()

        return redirect(url_for("members"))

    return render_template("add_member.html")


@app.route("/edit_member/<int:member_id>", methods=["GET", "POST"])
def edit_member(member_id):
    if "user_id" not in session:
        return redirect(url_for("home"))

    connection = sqlite3.connect("library.db")
    connection.row_factory = sqlite3.Row

    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        phone = request.form["phone"]
        address = request.form["address"]

        try:
            connection.execute(
                """UPDATE members
                   SET name = ?, email = ?, phone = ?, address = ?
                   WHERE id = ?""",
                (name, email, phone, address, member_id)
            )
            connection.commit()

        except sqlite3.IntegrityError:
            connection.close()
            return "This email is already registered!"

        connection.close()
        return redirect(url_for("members"))

    member = connection.execute(
        "SELECT * FROM members WHERE id = ?",
        (member_id,)
    ).fetchone()

    connection.close()

    if member is None:
        return "Member not found!", 404

    return render_template("edit_member.html", member=member)


@app.route("/delete_member/<int:member_id>", methods=["POST"])
def delete_member(member_id):
    if "user_id" not in session:
        return redirect(url_for("home"))

    connection = sqlite3.connect("library.db")

    active_loans = connection.execute(
        """SELECT COUNT(*) FROM loans
           WHERE member_id = ? AND status = 'Borrowed'""",
        (member_id,)
    ).fetchone()[0]

    if active_loans > 0:
        connection.close()
        return "Cannot delete this member because they have active borrowed books."

    connection.execute(
        "DELETE FROM members WHERE id = ?",
        (member_id,)
    )

    connection.commit()
    connection.close()

    return redirect(url_for("members"))



@app.route("/borrow", methods=["GET", "POST"])
def borrow():
    if "user_id" not in session:
        return redirect(url_for("home"))

    connection = sqlite3.connect("library.db")
    connection.row_factory = sqlite3.Row

    if request.method == "POST":
        book_id = request.form["book_id"]
        member_id = request.form["member_id"]
        borrow_date = request.form["borrow_date"]
        due_date = request.form["due_date"]

        if due_date < borrow_date:
            connection.close()
            return "Due date cannot be earlier than borrowing date!"

        book = connection.execute(
            "SELECT * FROM books WHERE id = ?",
            (book_id,)
        ).fetchone()

        member = connection.execute(
            "SELECT * FROM members WHERE id = ?",
            (member_id,)
        ).fetchone()

        if book is None or member is None:
            connection.close()
            return "Invalid book or member!"

        active_loans = connection.execute(
            """SELECT COUNT(*) FROM loans
               WHERE book_id = ? AND status = 'Borrowed'""",
            (book_id,)
        ).fetchone()[0]

        if active_loans >= book["quantity"]:
            connection.close()
            return "No available copies of this book!"

        connection.execute(
            """INSERT INTO loans
               (book_id, member_id, borrow_date, due_date, status)
               VALUES (?, ?, ?, ?, 'Borrowed')""",
            (book_id, member_id, borrow_date, due_date)
        )

        connection.commit()
        connection.close()

        return redirect(url_for("loans"))

    books = connection.execute(
        "SELECT * FROM books ORDER BY title"
    ).fetchall()

    members = connection.execute(
        "SELECT * FROM members ORDER BY name"
    ).fetchall()

    connection.close()

    return render_template(
        "borrow.html",
        books=books,
        members=members
    )




@app.route("/loans")
def loans():
    if "user_id" not in session:
        return redirect(url_for("home"))

    connection = sqlite3.connect("library.db")
    connection.row_factory = sqlite3.Row

    loans = connection.execute("""
        SELECT
            loans.id,
            books.title,
            members.name,
            members.email,
            loans.borrow_date,
            loans.due_date,
            loans.return_date,
            loans.status
        FROM loans
        JOIN books ON loans.book_id = books.id
        JOIN members ON loans.member_id = members.id
        ORDER BY loans.id DESC
    """).fetchall()

    today = connection.execute(
        "SELECT date('now')"
    ).fetchone()[0]

    connection.close()

    return render_template(
        "loans.html",
        loans=loans,
        today=today
    )


@app.route("/return_book/<int:loan_id>", methods=["POST"])
def return_book(loan_id):
    if "user_id" not in session:
        return redirect(url_for("home"))

    connection = sqlite3.connect("library.db")

    loan = connection.execute(
        "SELECT * FROM loans WHERE id = ?",
        (loan_id,)
    ).fetchone()

    if loan is None:
        connection.close()
        return "Loan not found!", 404

    if loan[6] == "Returned":
        connection.close()
        return redirect(url_for("loans"))

    connection.execute("""
        UPDATE loans
        SET status = 'Returned',
            return_date = date('now')
        WHERE id = ?
    """, (loan_id,))

    connection.commit()
    connection.close()

    return redirect(url_for("loans"))




@app.route("/add_book", methods=["GET", "POST"])
def add_book():
    if "user_id" not in session:
        return redirect(url_for("home"))

    if request.method == "POST":
        title = request.form["title"]
        author = request.form["author"]
        isbn = request.form["isbn"]
        category = request.form["category"]
        quantity = request.form["quantity"]

        connection = sqlite3.connect("library.db")

        connection.execute(
            """INSERT INTO books
               (title, author, isbn, category, quantity)
               VALUES (?, ?, ?, ?, ?)""",
            (title, author, isbn or None, category, quantity)
        )

        connection.commit()
        connection.close()

        return redirect(url_for("books"))

    return render_template("add_book.html")


@app.route("/edit_book/<int:book_id>", methods=["GET", "POST"])
def edit_book(book_id):
    if "user_id" not in session:
        return redirect(url_for("home"))

    connection = sqlite3.connect("library.db")
    connection.row_factory = sqlite3.Row

    if request.method == "POST":
        title = request.form["title"]
        author = request.form["author"]
        isbn = request.form["isbn"]
        category = request.form["category"]
        quantity = request.form["quantity"]

        connection.execute(
            """UPDATE books
               SET title = ?, author = ?, isbn = ?,
                   category = ?, quantity = ?
               WHERE id = ?""",
            (title, author, isbn or None, category, quantity, book_id)
        )

        connection.commit()
        connection.close()

        return redirect(url_for("books"))

    book = connection.execute(
        "SELECT * FROM books WHERE id = ?",
        (book_id,)
    ).fetchone()

    connection.close()

    if book is None:
        return "Book not found!", 404

    return render_template("edit_book.html", book=book)


@app.route("/delete_book/<int:book_id>", methods=["POST"])
def delete_book(book_id):
    if "user_id" not in session:
        return redirect(url_for("home"))

    connection = sqlite3.connect("library.db")

    connection.execute(
        "DELETE FROM books WHERE id = ?",
        (book_id,)
    )

    connection.commit()
    connection.close()

    return redirect(url_for("books"))


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))



@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form["username"]
        email = request.form["email"]
        password = request.form["password"]
        confirm_password = request.form["confirm_password"]

        if password != confirm_password:
            return "Passwords do not match!"

        hashed_password = generate_password_hash(password)

        connection = sqlite3.connect("library.db")

        try:
            connection.execute(
                "INSERT INTO users (username, email, password) VALUES (?, ?, ?)",
                (username, email, hashed_password)
            )

            connection.commit()

        except sqlite3.IntegrityError:
            connection.close()
            return "Email already registered!"

        connection.close()

        return "Registration successful!"

    return render_template("register.html")

init_db()

if __name__ == "__main__":
    app.run(debug=True)
