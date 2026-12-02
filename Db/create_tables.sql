PRAGMA foreign_keys = ON;

-- USERS TABLE
CREATE TABLE IF NOT EXISTS Users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE
        CHECK(length(username) <= 50),
    email TEXT NOT NULL UNIQUE
        CHECK(length(email) <= 255),
    password TEXT NOT NULL,
    bio TEXT
        CHECK(bio IS NULL or length(bio) <= 500),
    profile_picture TEXT,
    role TEXT NOT NULL DEFAULT 'USER'
        CHECK(role IN ('USER', 'CATALOGUE_MAINTAINER')),
    created TEXT NOT NULL
);

-- GAMES TABLE
CREATE TABLE IF NOT EXISTS Games (
    game_id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL
        CHECK(length(title) <= 255),
    description TEXT
        CHECK(description IS NULL OR length(description) <= 5000),
    release_date TEXT,
    developer TEXT
        CHECK(developer IS NULL OR length(developer) <= 200),
    publisher TEXT
        CHECK(publisher IS NULL OR length(publisher) <= 200),
    archived INTEGER NOT NULL DEFAULT 0
        CHECK(archived IN (0, 1))
);

-- GENRES TABLE
CREATE TABLE IF NOT EXISTS Genres (
    genre_id INTEGER PRIMARY KEY AUTOINCREMENT,
    genre_name TEXT NOT NULL UNIQUE
        CHECK(length(genre_name) <= 100)
);

-- PLATFORMS TABLE
CREATE TABLE IF NOT EXISTS Platforms (
    platform_id INTEGER PRIMARY KEY AUTOINCREMENT,
    platform_name TEXT NOT NULL UNIQUE
        CHECK(length(platform_name) <= 100)
);

-- COLLECTIONS TABLE
CREATE TABLE IF NOT EXISTS Collections (
    collection_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    game_id INTEGER NOT NULL,
    status TEXT NOT NULL
        CHECK(status IN ('OWNED', 'PLAYED', 'WANT_TO_PLAY')),
    added TEXT NOT NULL,
    UNIQUE(user_id, game_id),
    FOREIGN KEY(user_id) REFERENCES Users(user_id),
    FOREIGN KEY(game_id) REFERENCES Games(game_id)
);

-- REVIEWS TABLE
CREATE TABLE IF NOT EXISTS Reviews (
    review_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    game_id INTEGER NOT NULL,
    rating INTEGER NOT NULL
        CHECK(rating BETWEEN 1 AND 10),
    review_text TEXT
        CHECK(review_text IS NULL OR length(review_text) <= 5000),
    created TEXT NOT NULL,
    UNIQUE(user_id, game_id),
    FOREIGN KEY(user_id) REFERENCES Users(user_id),
    FOREIGN KEY(game_id) REFERENCES Games(game_id)
);

-- GAME_GENRES TABLE
CREATE TABLE IF NOT EXISTS Game_Genres (
    game_id INTEGER NOT NULL,
    genre_id INTEGER NOT NULL,
    PRIMARY KEY(game_id, genre_id),
    FOREIGN KEY(game_id) REFERENCES Games(game_id),
    FOREIGN KEY(genre_id) REFERENCES Genres(genre_id)
);

-- GAME_PLATFORMS TABLE
CREATE TABLE IF NOT EXISTS Game_Platforms (
    game_id INTEGER NOT NULL,
    platform_id INTEGER NOT NULL,
    PRIMARY KEY(game_id, platform_id),
    FOREIGN KEY(game_id) REFERENCES Games(game_id),
    FOREIGN KEY(platform_id) REFERENCES Platforms(platform_id)
);

-- FOLLOWS TABLE
CREATE TABLE IF NOT EXISTS Follows (
    follower_id INTEGER NOT NULL,
    followed_id INTEGER NOT NULL,
    created TEXT NOT NULL,
    PRIMARY KEY(follower_id, followed_id),
    CHECK(follower_id <> followed_id),
    FOREIGN KEY(follower_id) REFERENCES Users(user_id),
    ForEIGN KEY(followed_id) REFERENCES USERS(USER_ID),
);

-- FAVOURITES TABLE
CREATE TABLE IF NOT EXISTS Favourites (
    user_id INTEGER NOT NULL,
    game_id INTEGER NOT NULL,
    added TEXT NOT NULL,
    PRIMARY KEY(user_id, game_id),
    FOREIGN KEY(user_id) REFERENCES Users(user_id),
    FOREIGN KEY(game_id) REFERENCES Games(game_id)
);

-- ACTIVITES TABLE
CREATE TABLE IF NOT EXISTS Activities (
    activity_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    game_id INTEGER,
    activity_type TEXT NOTT NULL
        CHECK(activity_type IN ('Game Added', 'Status Changed', 'Posted Review', 'Favourited a Game')),
        created TEXT NOT NULL,
        FOREIGN KEY(user_id) REFERENCES Users(user_id),
        FOREIGN KEY(game_id) REFERENCES Games(game_id)
);
