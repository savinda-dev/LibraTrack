# YOUR PROJECT TITLE: LibraTrack

#### Video Demo:  <[URL HERE](https://youtu.be/pnBStFr9FD0)>

#### Description:

LibraTrack is a web-based Library Management System. I built it with Python, Flask and SQLite as my project for Harvard University CS50 course.This project makes basic library tasks easier through a web app. People can keep track of books, store member details, log borrowings, watch loans and spot books that're overdue.I picked this project because I wanted to make something with what I learned in CS50. Building LibraTrack let me dig into web development, databases, user login and solving problems. It also gave me an app with many connected parts.


## Features

- **User Authentication:** People can make accounts. Log in to use the system. Passwords are kept as values.

- **Dashboard:** Shows a view of library activity. This includes books, members signed up, books on loan and books past due.

- **Book Management:** Lets users add, view, edit and remove book records.

- **Member Management:** Lets users sign up members, see their details, change info and delete records.

- **Borrowing System:** Logs each time a book is borrowed by picking a book and a member already in the system.

- **Search Functionality:** Lets users look up books and members when making a borrowing record.

- **Loan Management:** Shows borrowing records with book details, member info, borrow dates, due dates and loan status.

- **Book Returns:** Lets users mark books as returned and update the loan status.

- **Overdue Tracking:** Finds borrowed books that're past their due date.


## Technologies Used

- **Python:** The main language I used to build the app.

- **Flask:** A Python web framework I used to set up routes and handle requests.

- **SQLite:** The database that stores and manages the apps data.

- **HTML:** Used to build the structure of the web pages.

- **CSS:** Used for the layout, colours and look of the app.

- **JavaScript:** Used for parts, like the search when borrowing.


## Project Structure and File Descriptions

The project is split into these files and folders:

### Main Files

- **app.py:** The main app file. It holds the Flask app, database setup, routes, user login and the logic for books, members, borrowing and returns.

- **library.db:** The SQLite database file. It stores user accounts, book records, member info and loan records.

- **requirements.txt:** Lists the Python packages needed to run the app, including Flask.

- **README.md:** Gives info about the project, its features, technologies, file layout and how to install it.

### Templates Folder

The `templates` folder holds the HTML files that show the pages of the app.

- **login.html:** The login page for users who already have an account.

- **register.html:** Lets new users make an account.

- **dashboard.html:** Shows the dashboard and library stats.

- **books.html:** Shows the list of books in the database.

- **add_book.html:** A form for adding books.

- **edit_book.html:** Lets users change info for a book.

- **members.html:** Shows the members signed up.

- **add_member.html:** A form to sign up members.

- **edit_member.html:** Lets users change member info.

- **borrow.html:** The page for logging borrowings, with book and member search.

- **loans.html:** Shows loan records. Lets users mark books as returned.

### Static Folder

The `static` folder holds the files that control how the app looks and behaves.

- **style.css:** Holds the CSS that shapes the apps design, layout and responsive parts.

- **script.js:** Holds the JavaScript for parts, mainly the search for books and members when borrowing.

##. Setup

To run LibraTrack on your own machine:

**1. Download the project**

Download the project files. Open the `library-management` folder in Visual Studio Code.

**2. Install dependencies**

Open the terminal in the project folder. Run:

```bash

pip install -r requirements.txt

```

**3. Run the application**

Run this command:

```bash

python app.py

```

**4. Open the application**

Open a web browser. Go to:

```text

http://127.0.0.1:5000

```

Make an account or log in to use the system.

## Database

LibraTrack uses SQLite to manage its data. The database has tables for users, books, members and loans. These tables link to each other, so each borrowing record connects to the book and member.

## Purpose and Learning Experience

Building LibraTrack let me put what I learned in CS50 into a project. I got better at Python, Flask routes, SQL queries, database links, HTML forms, CSS styling and JavaScript.

I also learned how the parts of a web app fit together.. I got practice finding and fixing bugs as I built it.

## AI Assistance and Acknowledgements

I used ChatGPT by OpenAI as a learning and building helper on this project. It helped me grasp programming ideas, fix errors and work through building features. I. Tested the suggested code as I built the app.

## License

This project was built for learning purposes as part of Harvard Universitys CS50 course.




I also want to say a thank you to Harvard Universitys CS50 team, especially Professor David J. Malan, for a great learning experience. The course pushed me to think solve problems and keep learning even when ideas were hard.I am thankful for the chance to build LibraTrack as my project and to use what I learned in CS50.
