
from library.models import Book, Copy


def seed_library(book_repository, copy_repository):
    books = [
        Book("Python Programming", "John Smith", "ISBN001"),
        Book("Advanced Python Programming", "David Brown", "ISBN002"),
        Book("Python for Beginners", "John Smith", "ISBN003"),
        Book("Java Programming", "James Wilson", "ISBN004"),
        Book("Advanced Java", "Robert Martin", "ISBN005"),
        Book("Data Science with Python", "David Brown", "ISBN006"),
        Book("Machine Learning Basics", "Andrew Ng", "ISBN007"),
        Book("Deep Learning", "Ian Goodfellow", "ISBN008"),
        Book("Artificial Intelligence", "Stuart Russell", "ISBN009"),
        Book("Web Development", "Jon Duckett", "ISBN010"),
        Book("HTML and CSS", "Jon Duckett", "ISBN011"),
        Book("JavaScript Programming", "David Flanagan", "ISBN012"),
        Book("Database Management", "Abraham Silberschatz", "ISBN013"),
        Book("SQL for Beginners", "John Smith", "ISBN014"),
        Book("Computer Networks", "James Wilson", "ISBN015"),
        Book("Operating Systems", "Abraham Silberschatz", "ISBN016"),
        Book("Software Engineering", "Ian Sommerville", "ISBN017"),
        Book("Data Structures and Algorithms", "Mark Allen", "ISBN018"),
        Book("C Programming", "Dennis Ritchie", "ISBN019"),
        Book("Cloud Computing", "Thomas Erl", "ISBN020"),
    ]

    for index, book in enumerate(books, start=1):
        book_repository.add(book)

        copy = Copy(
            copy_id=f"COPY{index:03d}",
            book=book,
            is_available=True,
        )

        copy_repository.add(copy)
