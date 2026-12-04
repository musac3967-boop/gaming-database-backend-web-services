INSERT INTO Users (username, email, password, role, created) VALUES
('user1', 'user1@example.com', 'password1', 'USER', '2026-01-01'),
('user2', 'user2@example.com', 'password2', 'USER', '2026-01-01'),
('catalogue_maintainer', 'catalogue.maintainer@example.com', 'password3', 'CATALOGUE_MAINTAINER', '2026-01-01');

INSERT INTO Games (title, description, release_date, developer, publisher) VALUES
('Minecraft', 'A sandbox video game', '2011-11-18', 'Mojang Studios', 'Mojang Studios'),
('The Legend of Zelda: Breath of the Wild', 'An action-adventure game', '2017-03-03', 'Nintendo EPD', 'Nintendo'),
('Cyberpunk 2077', 'An open-world, action-adventure story set in Night City', '2020-12-10', 'CD Projekt Red', 'CD Projekt');
('Rocket League', 'A vehicular soccer video game', '2015-07-07', 'Psyonix', 'Psyonix');
('Stardew Valley', 'An open-ended country-life RPG', '2016-02-26', 'ConcernedApe', 'Chucklefish');
('Hollow Knight', 'A Metroidvania action-adventure game', '2017-02-24', 'Team Cherry', 'Team Cherry');

INSERT INTO Genres (genre_name) VALUES
('Action'),
('Adventure'),
('Role-Playing'),
('Simulation'),
('Strategy'),
('Sports');

INSERT INTO Platforms (platform_name) VALUES
('PC'),
('PlayStation 4'),
('PlayStation 5'),
('Xbox One'),
('Xbox Series X/S'),
('Nintendo Switch');

INSERT INTO Game_Genres (game_id, genre_id) VALUES
(1, 1),
(1, 2),
(2, 1),
(2, 2),
(3, 1),
(3, 3);

INSERT INTO Game_Platforms (game_id, platform_id) VALUES
(1, 1),
(2, 1),
(2, 2),
(2, 3),
(3, 1),
(3, 4),
(3, 5);

Insert INTO Collections (user_id, game_id, status, added) VALUES
(1, 1, 'OWNED', '2026-11-20'),
(1, 2, 'WANT_TO_PLAY', '2026-11-21'),
(2, 2, 'PLAYED', '2026-11-22'),
(3, 3, 'OWNED', '2026-11-23');

INSERT INTO Reviews (user_id, game_id, rating, review_text, created) VALUES
(1, 1, 5, 'Amazing game! Highly recommend.', '2026-11-20'),
(1, 2, 4, 'Great game with a few bugs.', '2026-11-21'),
(2, 2, 3, 'Good game but not my favorite.', '2026-11-22'),
(3, 3, 2, 'Disappointing experience.', '2026-11-23');

INSERT INTO Follows (follower_id, followed_id, added) VALUES
(1, 2, '2026-11-20'),
(1, 3, '2026-11-21'),
(2, 1, '2026-11-22'),
(3, 1, '2026-11-23');

INSERT INTO Favourites (user_id, game_id, added) VALUES
(1, 1, '2026-11-20'),
(1, 2, '2026-11-21'),
(2, 2, '2026-11-22'),
(3, 1, '2026-11-23');

INSERT INTO Activites (user_id, game_id, activity_type, created) VALUES
(1, 1, 'POSTED_REVIEW', '2026-11-20'),
(1, 2, 'ADDED_GAME', '2026-11-21'),
(2, 2, 'POSTED_REVIEW', '2026-11-22'),
(3, 3, 'STATUS_CHANGED', '2026-11-23'),
(1, 1, 'FAVOURITED', '2026-11-20'),
(1, 2, 'ADDED_GAME', '2026-11-21'),
(2, 2, 'FAVOURITED', '2026-11-22'),
(3, 1, 'STATUS_CHANGED', '2026-11-23');