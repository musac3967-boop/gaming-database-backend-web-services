"use strict";

const API_BASE = "";
const isFilePreview = window.location.protocol === "file:";
const SESSION_KEY = "lobby-current-user";
const $ = (selector, root = document) => root.querySelector(selector);
const $$ = (selector, root = document) => [...root.querySelectorAll(selector)];
const state = {
  user: null,
  games: [],
  catalog: [],
  recommendations: [],
  genres: [],
  collection: [],
  favourites: [],
  reviews: [],
  following: [],
  suggestions: [],
  activity: [],
  genre: "",
  status: "",
  searchTimer: null,
  toastTimer: null,
  editingReview: null,
  registering: false
};

function escapeHtml(value) {
  return String(value ?? "").replace(/[&<>"']/g, character => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  })[character]);
}

async function api(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers: {
      ...(options.body ? { "Content-Type": "application/json" } : {}),
      ...options.headers
    }
  });
  let payload;
  try { payload = await response.json(); }
  catch { payload = null; }
  if (!response.ok) {
    throw new Error(payload?.error || `Request failed (${response.status})`);
  }
  return payload;
}

function showToast(message, failed = false) {
  const toast = $("#toast");
  toast.textContent = message;
  toast.classList.toggle("failed", failed);
  toast.classList.add("show");
  clearTimeout(state.toastTimer);
  state.toastTimer = setTimeout(() => toast.classList.remove("show"), 2800);
}

function setApiStatus(message, status = "") {
  const indicator = $("#api-status");
  indicator.classList.remove("online", "error");
  if (status) indicator.classList.add(status);
  $("span", indicator).textContent = message;
}

function setAuthMessage(message, success = false) {
  const element = $("#auth-message");
  element.textContent = message;
  element.classList.toggle("success", success);
}

function setReviewMessage(message) {
  $("#review-message").textContent = message;
}

function userQuery(path) {
  const separator = path.includes("?") ? "&" : "?";
  return `${path}${separator}user_id=${encodeURIComponent(state.user.user_id)}`;
}

function showApplication() {
  $("#auth-screen").hidden = true;
  $("#app").hidden = false;
  $("#signed-in-label").textContent = `Playing as ${state.user.username}`;
  $("#account-menu").textContent = state.user.username.trim().charAt(0).toUpperCase();
}

function showLogin() {
  $("#app").hidden = true;
  $("#auth-screen").hidden = false;
}

async function loadData() {
  setApiStatus("Loading your game database…");
  const userId = encodeURIComponent(state.user.user_id);
  try {
    const query = $("#game-search").value.trim();
    const filteredGamesRequest = query || state.genre
      ? api(`/api/games?q=${encodeURIComponent(query)}&genre=${encodeURIComponent(state.genre)}`)
      : Promise.resolve(null);
    const [catalog, filteredGames, genres, collection, favourites, reviews, following, suggestions, activity, recommendations] = await Promise.all([
      api("/api/games"),
      filteredGamesRequest,
      api("/api/genres"),
      api(`/api/collections?user_id=${userId}`),
      api(`/api/favourites?user_id=${userId}`),
      api("/api/reviews"),
      api(`/api/social/following?user_id=${userId}`),
      api(`/api/social/suggestions?user_id=${userId}`),
      api(`/api/social/activity?user_id=${userId}`),
      api(`/api/recommendations?user_id=${userId}`)
    ]);
    state.catalog = catalog;
    state.games = filteredGames || catalog;
    state.genres = genres;
    state.collection = collection;
    state.favourites = favourites;
    state.reviews = reviews;
    state.following = following;
    state.suggestions = suggestions;
    state.activity = activity;
    state.recommendations = recommendations;
    render();
    setApiStatus("Connected to your game database", "online");
  } catch (error) {
    console.error("Could not load game database data.", error);
    setApiStatus(error.message || "Could not connect to the game database", "error");
    showToast(error.message || "Could not load the game database.", true);
  }
}

function renderGenres() {
  const container = $("#genre-filters");
  if (!container) return;
  const buttons = ['<button class="chip active" data-genre="">All genres</button>'];
  for (const genre of state.genres) {
    buttons.push(`<button class="chip" data-genre="${escapeHtml(genre.genre_name)}">${escapeHtml(genre.genre_name)}</button>`);
  }
  container.innerHTML = buttons.join("");
  $$("[data-genre]", container).forEach(button => {
    button.classList.toggle("active", button.dataset.genre === state.genre);
  });
}

function gameGenres(game) {
  return (game.genres || "").split(",").map(value => value.trim()).filter(Boolean);
}

function gameReview(gameId) {
  return state.reviews.find(review => Number(review.game_id) === Number(gameId)
    && Number(review.user_id) === Number(state.user.user_id));
}

function collectionEntry(gameId) {
  return state.collection.find(entry => Number(entry.game_id) === Number(gameId));
}

function gameMarkup(game, entry = null) {
  const owned = entry || collectionEntry(game.game_id);
  const favourite = state.favourites.some(item => Number(item.game_id) === Number(game.game_id));
  const review = gameReview(game.game_id);
  const genres = gameGenres(game);
  const initial = escapeHtml((game.title || "?").trim().charAt(0).toUpperCase());
  const rating = game.average_rating === null ? "New" : `${Number(game.average_rating).toFixed(1)}/10`;
  const meta = [game.developer, game.release_date?.slice(0, 4)].filter(Boolean).join(" · ") || "Discover this game";
  return `<article class="game-card">
    <div class="game-art" style="--art:${artColor(game.game_id)}"><span>${initial} &nbsp;·&nbsp; ${escapeHtml(genres[0] || "Game")}</span></div>
    <div class="game-body">
      <div class="game-title-row"><h3 class="game-title" title="${escapeHtml(game.title)}">${escapeHtml(game.title)}</h3><span class="rating-badge">${escapeHtml(rating)}</span></div>
      <p class="game-meta">${escapeHtml(meta)}</p>
      <div class="genre-tags">${genres.map(genre => `<span class="genre-tag">${escapeHtml(genre)}</span>`).join("")}</div>
      <div class="game-actions">
        ${owned
          ? `<select class="status-control" data-collection-status="${owned.collection_id}" aria-label="Collection status for ${escapeHtml(game.title)}">${statusOptions(owned.status)}</select><button class="button quiet" data-remove-collection="${owned.collection_id}" aria-label="Remove ${escapeHtml(game.title)} from collection">Remove</button>`
          : `<button class="button primary" data-add-collection="${game.game_id}">＋ Add to library</button>`}
        <button class="button quiet favourite ${favourite ? "selected" : ""}" data-favourite="${game.game_id}" aria-label="${favourite ? "Remove from" : "Add to"} favourites">${favourite ? "♥" : "♡"}</button>
        <button class="button quiet" data-write-review="${game.game_id}" aria-label="${review ? "Edit" : "Write"} review for ${escapeHtml(game.title)}">${review ? "Edit review" : "Review"}</button>
      </div>
    </div>
  </article>`;
}

function artColor(id) {
  const colors = ["#384f77", "#70514c", "#496e59", "#5a4d79", "#3b6877", "#836544", "#6a4968"];
  return colors[Math.abs(Number(id) || 0) % colors.length];
}

function statusOptions(current) {
  const options = [["OWNED", "Owned"], ["PLAYED", "Played"], ["WANT_TO_PLAY", "Want to play"]];
  return options.map(([value, label]) => `<option value="${value}" ${current === value ? "selected" : ""}>${label}</option>`).join("");
}

function renderGames() {
  const sorted = [...state.games];
  const sortBy = $("#sort-games")?.value || "title";
  if (sortBy === "rating") sorted.sort((a, b) => (b.average_rating ?? -1) - (a.average_rating ?? -1));
  if (sortBy === "release") sorted.sort((a, b) => (b.release_date || "").localeCompare(a.release_date || ""));
  const gameGrid = $("#game-grid");
  if (gameGrid) {
    $("#catalog-count").textContent = `${sorted.length} ${sorted.length === 1 ? "game" : "games"} in the catalog`;
    gameGrid.innerHTML = sorted.length
      ? sorted.map(game => gameMarkup(game)).join("")
      : '<div class="empty-state">No games match those filters. Try a different search or genre.</div>';
  }

  const collectionGames = state.collection
    .filter(entry => !state.status || entry.status === state.status)
    .map(entry => ({ entry, game: state.catalog.find(game => Number(game.game_id) === Number(entry.game_id)) }))
    .filter(item => item.game);
  const libraryGrid = $("#library-grid");
  if (libraryGrid) {
    libraryGrid.innerHTML = collectionGames.length
      ? collectionGames.map(({ entry, game }) => gameMarkup(game, entry)).join("")
      : `<div class="empty-state">${state.collection.length ? "No games in this status yet." : "Your collection is empty. Add games from Discover."}</div>`;
  }
  const recommendedGames = state.recommendations
    .map(recommendation => state.catalog.find(game => Number(game.game_id) === Number(recommendation.game_id)))
    .filter(Boolean);
  const recommendationsGrid = $("#recommendations-grid");
  if (recommendationsGrid) {
    recommendationsGrid.innerHTML = recommendedGames.length
      ? recommendedGames.map(game => gameMarkup(game)).join("")
      : '<div class="empty-state">Add a favourite game with genre data to get recommendations.</div>';
  }
}

function renderReviews() {
  const reviewsList = $("#reviews-list");
  if (!reviewsList) return;
  reviewsList.innerHTML = state.reviews.length
    ? state.reviews.map(review => {
      const ownerReview = Number(review.user_id) === Number(state.user.user_id);
      const stars = "★".repeat(Math.max(0, Math.min(5, Math.round(Number(review.rating) / 2))));
      return `<article class="review-card">
        <div class="review-head"><div class="person-avatar">${escapeHtml(review.username.slice(0, 2).toUpperCase())}</div><div class="review-author"><strong>${escapeHtml(review.username)}</strong><span class="activity-date">${escapeHtml(review.created || "")}</span></div><span class="review-rating" aria-label="${review.rating} out of 10">${stars} <small>${review.rating}/10</small></span></div>
        <h3 class="review-game-title">${escapeHtml(review.title)}</h3><p class="review-text">${escapeHtml(review.review_text)}</p>
        ${ownerReview ? `<button class="text-button" data-edit-review="${review.review_id}">Edit your review</button>` : ""}
      </article>`;
    }).join("")
    : '<div class="empty-state">No reviews yet. Be the first to share your take on a game.</div>';
}

function renderActivity() {
  const activityList = $("#activity-list");
  if (activityList) activityList.innerHTML = state.activity.length
    ? state.activity.map(item => {
      const description = {
        "Game Added": "added a game to their collection",
        "Status Changed": "updated a game in their collection",
        "Posted Review": "reviewed a game",
        "Favourited a Game": "favourited a game"
      }[item.activity_type] || "was active";
      const game = item.title ? `<div class="activity-game"><div class="mini-art">${escapeHtml(item.title.trim().charAt(0).toUpperCase())}</div><div><b>${escapeHtml(item.title)}</b><p>${item.rating ? `Rated ${item.rating}/10 · ` : ""}${escapeHtml(item.review_text || description)}</p></div>${item.rating ? `<span class="rating-badge">${item.rating}/10</span>` : ""}</div>` : "";
      return `<article class="activity-card"><div class="activity-head"><div class="person-avatar">${escapeHtml(item.username.slice(0, 2).toUpperCase())}</div><div class="activity-content"><b>${escapeHtml(item.username)}</b> ${description}${item.title ? "" : "."}<span class="activity-date">${escapeHtml(item.created || "")}</span></div></div>${game}</article>`;
    }).join("")
    : '<div class="empty-state">Your feed is quiet. Follow a player below to see their game activity and reviews.</div>';

  const personMarkup = (person, following) => `<div class="person-row">
    <div class="person-avatar">${escapeHtml(person.username.slice(0, 2).toUpperCase())}</div>
    <div class="person-copy"><b>${escapeHtml(person.username)}</b><span>${escapeHtml(person.bio || (following ? "In your gaming circle" : "Player"))}</span></div>
    <div class="person-actions">${following
      ? `<button class="small-action" data-unfollow="${person.user_id}">Unfollow</button>`
      : `<button class="small-action" data-follow="${person.user_id}">＋ Follow</button>`}</div>
  </div>`;
  const followingList = $("#following-list");
  if (followingList) followingList.innerHTML = state.following.length
    ? state.following.map(person => personMarkup(person, true)).join("")
    : '<div class="empty-state">You are not following anyone yet.</div>';
  const suggestionsList = $("#suggestions-list");
  if (suggestionsList) suggestionsList.innerHTML = state.suggestions.length
    ? state.suggestions.map(person => personMarkup(person, false)).join("")
    : '<div class="empty-state">No other players to suggest right now.</div>';
  const sidebarFollowing = $("#sidebar-following");
  if (sidebarFollowing) sidebarFollowing.innerHTML = state.following.slice(0, 5).map(person => `<div class="person-row"><div class="person-avatar">${escapeHtml(person.username.slice(0, 2).toUpperCase())}</div><div class="person-copy"><b>${escapeHtml(person.username)}</b><span>Player</span></div></div>`).join("")
    || '<p class="muted small-copy">Follow players to build your circle.</p>';
  $("#following-count").textContent = `${state.following.length} following`;
}

function renderStats() {
  $("#library-count").textContent = state.collection.length;
  $("#stat-games").textContent = state.collection.length;
  $("#stat-reviews").textContent = state.reviews.filter(review => Number(review.user_id) === Number(state.user.user_id)).length;
  $("#stat-favourites").textContent = state.favourites.length;
}

function renderHero() {
  const featured = state.catalog[0];
  if (!featured || !$("#hero-title")) return;
  $("#hero-title").textContent = featured.title;
  $("#hero-description").textContent = featured.description || `Discover ${featured.title} and add it to your collection.`;
  $("#hero-action").dataset.featuredGame = featured.game_id;
  $("#hero-action").textContent = collectionEntry(featured.game_id) ? "View in your library ↓" : "＋ Add to library";
}

function render() {
  renderGenres();
  renderGames();
  renderReviews();
  renderActivity();
  renderStats();
  renderHero();
  $("#review-game").innerHTML = state.catalog.map(game => `<option value="${game.game_id}">${escapeHtml(game.title)}</option>`).join("");
}

function openReview(gameId, review = null) {
  state.editingReview = review;
  $("#review-dialog h2").textContent = review ? "Edit your review" : "Review a game";
  $("#review-game").value = String(review?.game_id ?? gameId ?? state.games[0]?.game_id ?? "");
  $("#review-game").disabled = Boolean(review);
  $("#review-rating").value = review?.rating ?? 8;
  $("#review-text").value = review?.review_text ?? "";
  setReviewMessage("");
  $("#review-dialog").showModal();
}

async function handleLogin(event) {
  event.preventDefault();
  if (isFilePreview) {
    setAuthMessage("Open this page through the Flask app to connect to the game database.");
    return;
  }
  const identity = $("#auth-identity").value.trim();
  const password = $("#auth-password").value;
  const payload = state.registering
    ? {
      username: $("#auth-username").value.trim(),
      email: identity,
      password
    }
    : { identity, password };
  const submit = $("#auth-submit");
  submit.disabled = true;
  setAuthMessage("");
  try {
    const user = await api(state.registering ? "/api/accounts/register" : "/api/accounts/login", {
      method: "POST",
      body: JSON.stringify(payload)
    });
    state.user = user;
    localStorage.setItem(SESSION_KEY, JSON.stringify(user));
    $("#auth-form").reset();
    showApplication();
    await loadData();
  } catch (error) {
    setAuthMessage(error.message || "Could not sign in.");
  } finally {
    submit.disabled = false;
  }
}

async function addToCollection(gameId) {
  const existing = collectionEntry(gameId);
  try {
    if (existing) {
      await api(`/api/collections/${existing.collection_id}`, {
        method: "PATCH",
        body: JSON.stringify({ status: "OWNED" })
      });
    } else {
      await api("/api/collections", {
        method: "POST",
        body: JSON.stringify({ user_id: state.user.user_id, game_id: Number(gameId), status: "OWNED" })
      });
    }
    await loadData();
    showToast("Collection updated.");
  } catch (error) {
    showToast(error.message, true);
  }
}

async function changeCollectionStatus(collectionId, status) {
  try {
    await api(`/api/collections/${collectionId}`, {
      method: "PATCH",
      body: JSON.stringify({ status })
    });
    await loadData();
    showToast("Game status updated.");
  } catch (error) {
    showToast(error.message, true);
    await loadData();
  }
}

async function removeFromCollection(collectionId) {
  try {
    await api(`/api/collections/${collectionId}`, { method: "DELETE" });
    await loadData();
    showToast("Game removed from your collection.");
  } catch (error) {
    showToast(error.message, true);
  }
}

async function toggleFavourite(gameId) {
  const favourite = state.favourites.some(item => Number(item.game_id) === Number(gameId));
  try {
    if (favourite) {
      await api(userQuery(`/api/favourites/${gameId}`), { method: "DELETE" });
    } else {
      await api("/api/favourites", {
        method: "POST",
        body: JSON.stringify({ user_id: state.user.user_id, game_id: Number(gameId) })
      });
    }
    await loadData();
    showToast(favourite ? "Removed from favourites." : "Added to favourites.");
  } catch (error) {
    showToast(error.message, true);
  }
}

async function followUser(userId) {
  try {
    await api("/api/social/follows", {
      method: "POST",
      body: JSON.stringify({ follower_id: state.user.user_id, followed_id: Number(userId) })
    });
    await loadData();
    showToast("Player followed. Their activity is now in your feed.");
  } catch (error) {
    showToast(error.message, true);
  }
}

async function unfollowUser(userId) {
  try {
    await api(userQuery(`/api/social/follows/${userId}`), { method: "DELETE" });
    await loadData();
    showToast("Player unfollowed.");
  } catch (error) {
    showToast(error.message, true);
  }
}

async function submitReview(event) {
  event.preventDefault();
  const submit = $("button[type='submit']", event.currentTarget);
  submit.disabled = true;
  const body = JSON.stringify({
    user_id: Number(state.user.user_id),
    game_id: Number($("#review-game").value),
    rating: Number($("#review-rating").value),
    review_text: $("#review-text").value.trim()
  });
  try {
    if (state.editingReview) {
      await api(`/api/reviews/${state.editingReview.review_id}`, {
        method: "PATCH",
        body: JSON.stringify({
          user_id: Number(state.user.user_id),
          rating: Number($("#review-rating").value),
          review_text: $("#review-text").value.trim()
        })
      });
    } else {
      await api("/api/reviews", { method: "POST", body });
    }
    $("#review-dialog").close();
    await loadData();
    showToast(state.editingReview ? "Review updated." : "Review posted.");
    state.editingReview = null;
  } catch (error) {
    setReviewMessage(error.message || "Could not save your review.");
  } finally {
    submit.disabled = false;
  }
}

function toggleRegistration() {
  state.registering = !state.registering;
  $(".register-only").hidden = !state.registering;
  $("#auth-username").required = state.registering;
  $("#auth-password").autocomplete = state.registering ? "new-password" : "current-password";
  $("#auth-identity").type = state.registering ? "email" : "text";
  $("#auth-identity").placeholder = state.registering ? "you@example.com" : "";
  $("#auth-title").textContent = state.registering ? "Create your account" : "Welcome back";
  $("#auth-submit").textContent = state.registering ? "Create account" : "Sign in";
  $("#auth-toggle").textContent = state.registering ? "Already have an account? Sign in" : "New here? Create an account";
  setAuthMessage("");
}

function handleClick(event) {
  const genreButton = event.target.closest("[data-genre]");
  if (genreButton) {
    state.genre = genreButton.dataset.genre;
    renderGenres();
    loadGames();
    return;
  }
  const addButton = event.target.closest("[data-add-collection]");
  if (addButton) { addToCollection(addButton.dataset.addCollection); return; }
  const favouriteButton = event.target.closest("[data-favourite]");
  if (favouriteButton) { toggleFavourite(favouriteButton.dataset.favourite); return; }
  const removeButton = event.target.closest("[data-remove-collection]");
  if (removeButton) { removeFromCollection(removeButton.dataset.removeCollection); return; }
  const reviewButton = event.target.closest("[data-write-review]");
  if (reviewButton) { openReview(reviewButton.dataset.writeReview); return; }
  const editButton = event.target.closest("[data-edit-review]");
  if (editButton) {
    const review = state.reviews.find(item => Number(item.review_id) === Number(editButton.dataset.editReview));
    if (review) openReview(review.game_id, review);
    return;
  }
  const followButton = event.target.closest("[data-follow]");
  if (followButton) { followUser(followButton.dataset.follow); return; }
  const unfollowButton = event.target.closest("[data-unfollow]");
  if (unfollowButton) { unfollowUser(unfollowButton.dataset.unfollow); return; }
}

async function loadGames() {
  const gameGrid = $("#game-grid");
  if (!gameGrid) return;
  const query = encodeURIComponent($("#game-search").value.trim());
  const genre = encodeURIComponent(state.genre);
  try {
    state.games = await api(`/api/games?q=${query}&genre=${genre}`);
    renderGames();
    $("#catalog-count").textContent = `${state.games.length} ${state.games.length === 1 ? "game" : "games"} in the catalog`;
  } catch (error) {
    console.error("Could not search the game catalog.", error);
    gameGrid.innerHTML = `<div class="empty-state">${escapeHtml(error.message)}</div>`;
  }
}

function listen(selector, eventName, handler) {
  const element = $(selector);
  if (element) element.addEventListener(eventName, handler);
}

function initialize() {
  listen("#auth-form", "submit", handleLogin);
  listen("#auth-toggle", "click", toggleRegistration);
  listen("#toggle-password", "click", () => {
    const password = $("#auth-password");
    const showPassword = password.type === "password";
    password.type = showPassword ? "text" : "password";
    const toggle = $("#toggle-password");
    toggle.textContent = showPassword ? "Hide" : "Show";
    toggle.setAttribute("aria-label", showPassword ? "Hide password" : "Show password");
    toggle.setAttribute("aria-pressed", String(showPassword));
  });
  listen("#review-form", "submit", submitReview);
  listen("#account-menu", "click", () => $("#confirm-dialog").showModal());
  listen("#sign-out", "click", event => {
    event.preventDefault();
    localStorage.removeItem(SESSION_KEY);
    state.user = null;
    $("#confirm-dialog").close();
    showLogin();
  });
  listen("#game-search", "input", () => {
    clearTimeout(state.searchTimer);
    state.searchTimer = setTimeout(loadGames, 220);
  });
  listen("#sort-games", "change", renderGames);
  listen("#refresh-activity", "click", loadData);
  $$(".status-tab").forEach(button => button.addEventListener("click", () => {
    state.status = button.dataset.status;
    $$(".status-tab").forEach(tab => tab.classList.toggle("active", tab === button));
    renderGames();
  }));
  listen("#game-grid", "change", event => {
    const select = event.target.closest("[data-collection-status]");
    if (select) changeCollectionStatus(select.dataset.collectionStatus, select.value);
  });
  listen("#library-grid", "change", event => {
    const select = event.target.closest("[data-collection-status]");
    if (select) changeCollectionStatus(select.dataset.collectionStatus, select.value);
  });
  document.addEventListener("click", handleClick);
  document.addEventListener("keydown", event => {
    if (event.key === "Escape") {
      const openDialog = $("dialog[open]");
      if (openDialog) openDialog.close();
    }
  });
  listen("#hero-action", "click", () => {
    if (collectionEntry($("#hero-action").dataset.featuredGame)) window.location.href = "/library.html";
    else addToCollection($("#hero-action").dataset.featuredGame);
  });

  const searchQuery = new URLSearchParams(window.location.search).get("q");
  if (searchQuery && $("#game-grid")) $("#game-search").value = searchQuery;
  try {
    const user = JSON.parse(localStorage.getItem(SESSION_KEY) || "null");
    if (user && Number.isInteger(Number(user.user_id)) && user.username) {
      state.user = user;
      showApplication();
      loadData();
    } else {
      showLogin();
    }
  } catch (error) {
    console.error("Saved account session is invalid.", error);
    localStorage.removeItem(SESSION_KEY);
    showLogin();
  }
}

initialize();
