import sqlite3
from datetime import datetime, timedelta
conn = sqlite3.connect("library.db")
cursor = conn.cursor()
cursor.execute("""
CREATE TABLE IF NOT EXISTS books(
    book_id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT,
    author TEXT,
    status TEXT
)
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS login(
    username TEXT PRIMARY KEY,
    password TEXT,
    role TEXT
)
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS rentals(
    rent_id INTEGER PRIMARY KEY AUTOINCREMENT,
    book_id INTEGER,
    student_name TEXT,
    issue_date TEXT,
    due_date TEXT,
    return_date TEXT,
    fine INTEGER DEFAULT 0,
    status TEXT,
    FOREIGN KEY(book_id) REFERENCES books(book_id)
)
""")
cursor.execute("""
INSERT OR IGNORE INTO login VALUES
('librarian','admin123','librarian')
""")
cursor.execute("""
INSERT OR IGNORE INTO login VALUES
('public','public123','public')
""")
cursor.execute("SELECT COUNT(*) FROM books")
count = cursor.fetchone()[0]
if count == 0:
    books = [
        ("Harry Potter and the Philosopher's Stone", "J.K. Rowling", "Available"),
        ("The Hobbit", "J.R.R. Tolkien", "Available"),
        ("Atomic Habits", "James Clear", "Available")
    ]
    cursor.executemany("""
    INSERT INTO books(title,author,status)
    VALUES(?,?,?)
    """, books)
conn.commit()
conn.close()
def add_book():
    conn = sqlite3.connect("library.db")
    cursor = conn.cursor()
    title = input("Enter Book Title : ")
    author = input("Enter Author Name : ")
    cursor.execute("""
    INSERT INTO books(title,author,status)
    VALUES(?,?,?)
    """,(title,author,"Available"))
    conn.commit()
    conn.close()
    print("\nBook Added Successfully.\n")
def view_books():
    conn = sqlite3.connect("library.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM books")
    books = cursor.fetchall()
    print("\n========== BOOK LIST ==========\n")
    if len(books)==0:
        print("No Books Found")
    else:
        for book in books:
            print("Book ID :",book[0])
            print("Title   :",book[1])
            print("Author  :",book[2])
            print("Status  :",book[3])
            print("------------------------------")
    conn.close()
def remove_book():
    view_books()
    book = input("\nEnter Book ID : ")
    conn = sqlite3.connect("library.db")
    cursor = conn.cursor()
    cursor.execute("""
    DELETE FROM books
    WHERE book_id=?
    """,(book,))
    conn.commit()
    conn.close()
    print("\nBook Removed Successfully.\n")
def rented_books():
    conn = sqlite3.connect("library.db")
    cursor = conn.cursor()
    cursor.execute("""
    SELECT * FROM books
    WHERE status='Rented'
    """)
    books = cursor.fetchall()
    print("\n======= RENTED BOOKS =======\n")
    if len(books)==0:
        print("No Rented Books")
    else:
        for book in books:
            print("Book ID :",book[0])
            print("Title   :",book[1])
            print("Author  :",book[2])
            print("Status  :",book[3])
            print("---------------------------")
    conn.close()
def issue_book():
    conn = sqlite3.connect("library.db")
    cursor = conn.cursor()
    view_books()
    book_id = input("\nEnter Book ID : ")
    student = input("Enter Student Name : ")
    cursor.execute("""
    SELECT status,title
    FROM books
    WHERE book_id=?
    """,(book_id,))
    book = cursor.fetchone()
    if book is None:
        print("\nBook Not Found.")
        conn.close()
        return
    if book[0] == "Rented":
        print("\nBook Already Issued.")
        conn.close()
        return
    issue_date = datetime.today()
    due_date = issue_date + timedelta(days=7)
    cursor.execute("""
    INSERT INTO rentals
    (book_id,student_name,issue_date,due_date,status)
    VALUES(?,?,?,?,?)
    """,
    (
        book_id,
        student,
        issue_date.strftime("%Y-%m-%d"),
        due_date.strftime("%Y-%m-%d"),
        "Issued"
    ))
    cursor.execute("""
    UPDATE books
    SET status='Rented'
    WHERE book_id=?
    """,(book_id,))
    conn.commit()
    conn.close()
    print("\nBook Issued Successfully")
    print("Issue Date :",issue_date.strftime("%Y-%m-%d"))
    print("Due Date   :",due_date.strftime("%Y-%m-%d"))
def return_book():
    conn = sqlite3.connect("library.db")
    cursor = conn.cursor()
    book_id = input("\nEnter Book ID : ")
    cursor.execute("""
    SELECT rent_id,
           student_name,
           issue_date,
           due_date
    FROM rentals
    WHERE book_id=? AND status='Issued'
    """,(book_id,))
    data = cursor.fetchone()
    if data is None:
        print("\nThis Book is not Issued.")
        conn.close()
        return
    rent_id = data[0]
    student = data[1]
    issue = data[2]
    due = data[3]
    return_date = datetime.today()
    due_date = datetime.strptime(due,"%Y-%m-%d")
    days = (return_date - due_date).days
    fine = 0
    if days > 0:
        fine = days * 10
    cursor.execute("""
    UPDATE rentals
    SET
        return_date=?,
        fine=?,
        status='Returned'
    WHERE rent_id=?
    """,
    (
        return_date.strftime("%Y-%m-%d"),
        fine,
        rent_id
    ))
    cursor.execute("""
    UPDATE books
    SET status='Available'
    WHERE book_id=?
    """,(book_id,))
    conn.commit()
    conn.close()
    print("\n========== BOOK RETURN ==========\n")
    print("Student      :",student)
    print("Issue Date   :",issue)
    print("Due Date     :",due)
    print("Return Date  :",return_date.strftime("%Y-%m-%d"))
    print("Fine         : ₹",fine)
    print("\nBook Returned Successfully.\n")
def rental_details():
    conn = sqlite3.connect("library.db")
    cursor = conn.cursor()
    cursor.execute("""
    SELECT
    rentals.book_id,
    books.title,
    rentals.student_name,
    rentals.issue_date,
    rentals.due_date,
    rentals.return_date,
    rentals.fine,
    rentals.status
    FROM rentals
    JOIN books
    ON rentals.book_id=books.book_id
    ORDER BY rentals.rent_id DESC
    """)
    rows = cursor.fetchall()
    print("\n=========== RENTAL DETAILS ===========\n")
    if len(rows)==0:
        print("No Rental Records")
    else:
        for row in rows:

            print("Book ID      :",row[0])
            print("Title        :",row[1])
            print("Student      :",row[2])
            print("Issue Date   :",row[3])
            print("Due Date     :",row[4])
            print("Return Date  :",row[5])
            print("Fine         : ₹",row[6])
            print("Status       :",row[7])
            print("--------------------------------------")
    conn.close()
def issued_books():
    conn = sqlite3.connect("library.db")
    cursor = conn.cursor()
    cursor.execute("""
    SELECT
    rentals.book_id,
    books.title,
    rentals.student_name,
    rentals.issue_date,
    rentals.due_date
    FROM rentals
    JOIN books
    ON rentals.book_id=books.book_id
    WHERE rentals.status='Issued'
    """)
    rows = cursor.fetchall()
    print("\n========== CURRENTLY ISSUED BOOKS ==========\n")
    if len(rows)==0:
        print("No Books Issued")
    else:
        for row in rows:
            print("Book ID    :",row[0])
            print("Title      :",row[1])
            print("Student    :",row[2])
            print("Issue Date :",row[3])
            print("Due Date   :",row[4])
            print("---------------------------------------")
    conn.close()
def librarian():
    while True:
        print("\n========== HOWARDS LIBRARY ==========")
        print("""
1. View Books
2. Add Book
3. Remove Book
4. Issue Book
5. Return Book
6. View Issued Books
7. View Rental History
8. Logout
""")
        ch = input("Enter Choice : ")
        if ch == "1":
            view_books()
        elif ch == "2":
            add_book()
        elif ch == "3":
            remove_book()
        elif ch == "4":
            issue_book()
        elif ch == "5":
            return_book()
        elif ch == "6":
            issued_books()
        elif ch == "7":
            rental_details()
        elif ch == "8":
            print("\nLogged Out Successfully.\n")
            break
        else:
            print("\nInvalid Choice")
def public():
    while True:
        print("\n<========== HOWARDS LIBRARY ==========>")
        print("""
1. View Books
2. View Rented Books
3. Logout
""")
        ch = input("Enter Choice : ")
        if ch == "1":
            view_books()
        elif ch == "2":
            rented_books()
        elif ch == "3":
            print("\nLogged Out Successfully.\n")
            break
        else:
            print("\nInvalid Choice")
def login():
    print("\n<========== HOWARDS LIBRARY LOGIN ==========>\n")
    username = input("Username : ")
    password = input("Password : ")
    conn = sqlite3.connect("library.db")
    cursor = conn.cursor()
    cursor.execute("""
    SELECT role
    FROM login
    WHERE username=? AND password=?
    """,(username,password))
    data = cursor.fetchone()
    conn.close()
    if data is None:
        print("\nInvalid Username or Password\n")
        return
    if data[0] == "librarian":
        librarian()
    elif data[0] == "public":
        public()
while True:
    print('''<========= HOWARDS LIBRARY ==========>
1. Login
2. Exit
''')
    ch = input("Enter Choice : ")
    if ch == "1":
        login()
    elif ch == "2":
        print("\nThank You For Using HOWARDS LIBRARY")
        break
    else:
        print("\nInvalid Choice")
