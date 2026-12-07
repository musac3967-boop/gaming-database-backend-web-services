# gaming-database-backend-web-services

# Gaming Database Backend Web Services

## Project Overview
This is a group project for Birmingham City University, developed as part of our Computer Science coursework.

The aim is to create a gaming database system where users can browse games, manage their personal game collections, leave reviews and interact with other users.

## Technologies Used
- **Python** – Backend development
- **Flask** – REST API development
- **SQLite** – Database management
- **Git & GitHub** – Version control and group collaboration
- **Bruno** – API testing

## Main Features
- User registration and login
- Browse and search games
- Add games to personal collections
- Rate and review games
- Follow other users
- Manage favourites and view activity

## Group Collaboration
Each group member works on their assigned features using Git and GitHub.

To contribute:
1. Pull the latest changes from GitHub.
2. Create a branch for your feature.
3. Write and test your code.
4. Commit and push your changes.
5. Create a pull request to merge your work into the main branch.

## Project Status
Currently in development.

## Run the application
From the project root, install the Python dependency and start Flask:

```sh
python -m pip install -r requirements.txt
python -m Backend.database
```

Open `http://127.0.0.1:5001`. The frontend is served by Flask and calls the JSON API on the same origin. Discover, My library, Community, and Reviews are separate pages (`/index.html`, `/library.html`, `/community.html`, and `/reviews.html`) with shared navigation. Do not open the HTML files directly for database features; direct file preview displays the page but cannot connect to the API.

For the seeded local database, sign in with `user1@example.com` / `password1`. The other seeded accounts are `user2@example.com` / `password2` and `catalogue.maintainer@example.com` / `password3`. Legacy seeded passwords are upgraded to password hashes the first time they are used to sign in. New accounts are also stored with password hashes.

The app supports game search and genre filters, collections and collection statuses, favourites, genre-based recommendations, reviews, following and unfollowing users, and an activity feed for followed players. API routes are under `/api/`; account and user IDs are passed by the current coursework API design, so this is not production authentication.
