USE `LibraryManagement`;

INSERT INTO `authors` (`author_name`)
VALUES
    ('J.K. Rowling'),
    ('George Orwell');

INSERT INTO `genres` (`genre_name`)
VALUES
    ('Fantasy'),
    ('Dystopian');

INSERT INTO `books` (`title`, `publication_year`, `author_id`, `genre_id`)
VALUES
    ('Harry Potter and the Philosopher''s Stone', 1997, 1, 1),
    ('1984', 1949, 2, 2);

INSERT INTO `users` (`username`, `email`)
VALUES
    ('anna_reader', 'anna@example.com'),
    ('oleh_reader', 'oleh@example.com');

INSERT INTO `borrowed_books` (`book_id`, `user_id`, `borrow_date`, `return_date`)
VALUES
    (1, 1, '2024-03-01', '2024-03-15'),
    (2, 2, '2024-03-03', NULL);
