INSERT INTO Users (username, email, password, role, created) VALUES
('user1', 'user1@example.com', 'password1', 'USER', '2026-01-01'),
('user2', 'user2@example.com', 'password2', 'USER', '2026-01-01'),
('catalogue_maintainer', 'catalogue.maintainer@example.com', 'password3', 'CATALOGUE_MAINTAINER', '2026-01-01');

INSERT INTO Games (title, description, release_date, developer, publisher) VALUES
('Minecraft', 'A sandbox video game developed by Mojang Studios.', '2011-11-18', 'Mojang Studios', 'Mojang Studios'),
('The Legend of Zelda: Breath of the Wild', 'An action-adventure game developed and published by Nintendo.', '2017-03-03', 'Nintendo EPD', 'Nintendo'),
('Cyberpunk 2077', 'An open-world, action-adventure story set in Night City.', '2020-12-10', 'CD Projekt Red', 'CD Projekt');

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