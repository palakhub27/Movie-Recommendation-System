import random

import streamlit as st

st.set_page_config(page_title="CineNest", page_icon="🎬", layout="wide")

# ---------------- DATA ----------------
MOODS = {
    "😄 Happy": ["Comedy", "Animation", "Musical"],
    "😢 Sad": ["Drama", "Romance", "Feel-good"],
    "😴 Bored": ["Adventure", "Action", "Fantasy"],
    "😱 Want something thrilling": ["Thriller", "Horror", "Mystery"],
    "❤️ Romantic": ["Romance", "Drama"],
    "🤯 Want to think": ["Sci-Fi", "Mystery", "Thriller"],
    "😎 Full on fun": ["Action", "Comedy", "Adventure"],
}

# title, year, rating, genres
MOVIES = [
    ("3 Idiots", 2009, 8.4, ["Comedy", "Drama", "Feel-good"]),
    ("Zindagi Na Milegi Dobara", 2011, 8.2, ["Comedy", "Drama", "Adventure", "Feel-good"]),
    ("Chhichhore", 2019, 8.0, ["Comedy", "Drama", "Feel-good"]),
    ("Toy Story", 1995, 8.3, ["Animation", "Comedy", "Adventure"]),
    ("Inside Out", 2015, 8.1, ["Animation", "Comedy", "Drama"]),
    ("La La Land", 2016, 8.0, ["Musical", "Romance", "Drama"]),
    ("The Notebook", 2004, 7.8, ["Romance", "Drama"]),
    ("Jab We Met", 2007, 7.9, ["Romance", "Comedy", "Feel-good"]),
    ("Pirates of the Caribbean", 2003, 8.1, ["Adventure", "Fantasy", "Action"]),
    ("Avengers: Endgame", 2019, 8.4, ["Action", "Adventure", "Sci-Fi"]),
    ("Mad Max: Fury Road", 2015, 8.1, ["Action", "Adventure", "Sci-Fi"]),
    ("Dhoom 2", 2006, 6.5, ["Action", "Thriller", "Comedy"]),
    ("Inception", 2010, 8.8, ["Sci-Fi", "Thriller", "Mystery"]),
    ("Interstellar", 2014, 8.7, ["Sci-Fi", "Drama", "Adventure"]),
    ("Shutter Island", 2010, 8.2, ["Thriller", "Mystery"]),
    ("Drishyam", 2015, 8.2, ["Thriller", "Mystery", "Drama"]),
    ("Andhadhun", 2018, 8.2, ["Thriller", "Mystery", "Comedy"]),
    ("The Conjuring", 2013, 7.5, ["Horror", "Thriller", "Mystery"]),
    ("Stree", 2018, 7.5, ["Horror", "Comedy"]),
    ("Munna Bhai M.B.B.S.", 2003, 8.1, ["Comedy", "Drama", "Feel-good"]),
    ("Hera Pheri", 2000, 8.2, ["Comedy"]),
    ("Dangal", 2016, 8.3, ["Drama", "Feel-good", "Action"]),
]
ALL_GENRES = sorted({g for _, _, _, gs in MOVIES for g in gs})

QUIZ = [
    ("Who directed Inception?", ["Christopher Nolan", "Steven Spielberg", "James Cameron", "Ridley Scott"], "Christopher Nolan"),
    ("Which movie features the character Rancho?", ["3 Idiots", "Dangal", "Chhichhore", "Drishyam"], "3 Idiots"),
    ("Which animated movie is about emotions inside a girl's head?", ["Inside Out", "Toy Story", "Up", "Coco"], "Inside Out"),
    ("Jack Sparrow is the hero of which series?", ["Pirates of the Caribbean", "Avengers", "Mad Max", "Star Wars"], "Pirates of the Caribbean"),
    ("Which movie is about wrestlers Geeta and Babita Phogat?", ["Dangal", "Sultan", "Chak De India", "Mary Kom"], "Dangal"),
    ("Which of these is a Sci-Fi movie about space travel?", ["Interstellar", "The Notebook", "Hera Pheri", "Stree"], "Interstellar"),
]


# ---------------- STATE ----------------
def init(key, value):
    if key not in st.session_state:
        st.session_state[key] = value


init("watchlist", [])
init("surprise", None)
# Number guess
init("ng_diff", "Medium (1-100)")
init("ng_secret", random.randint(1, 100))
init("ng_range", 100)
init("ng_max", 7)
init("ng_history", [])
init("ng_over", False)
# Rock paper scissors
init("rps_you", 0)
init("rps_pc", 0)
init("rps_streak", 0)
init("rps_last", None)
# Tic tac toe
init("ttt_board", [""] * 9)
init("ttt_msg", "Your turn! You are ❌")
init("ttt_over", False)
# Quiz
init("quiz_i", 0)
init("quiz_score", 0)
init("quiz_feedback", None)
init("quiz_order", random.sample(range(len(QUIZ)), len(QUIZ)))


# ---------------- WATCHLIST ----------------
def add_watch(title):
    if title not in st.session_state.watchlist:
        st.session_state.watchlist.append(title)
        st.toast(f"Added: {title}", icon="✅")


def remove_watch(title):
    if title in st.session_state.watchlist:
        st.session_state.watchlist.remove(title)
        st.toast(f"Removed: {title}", icon="🗑️")


def clear_watch():
    st.session_state.watchlist = []


COLORS = [("#0f766e", "#111827"), ("#9d174d", "#1e1b4b"), ("#b45309", "#3f1d1d"),
          ("#1d4ed8", "#0f172a"), ("#6d28d9", "#134e4a")]


def movie_card(title, year, rating, genres, key_prefix):
    c1, c2 = COLORS[sum(map(ord, title)) % len(COLORS)]
    st.markdown(
        f'<div class="poster" style="background:linear-gradient(160deg,{c1},{c2})">{title}</div>'
        f'<div class="meta">⭐ {rating} · {year}<br>{", ".join(genres)}</div>',
        unsafe_allow_html=True,
    )
    if title in st.session_state.watchlist:
        st.button("✅ Added", key=f"{key_prefix}_in_{title}", on_click=remove_watch,
                  args=(title,), use_container_width=True)
    else:
        st.button("➕ Watchlist", key=f"{key_prefix}_add_{title}", on_click=add_watch,
                  args=(title,), use_container_width=True)


def movie_grid(movies, key_prefix, per_row=4):
    for start in range(0, len(movies), per_row):
        cols = st.columns(per_row)
        for col, movie in zip(cols, movies[start:start + per_row]):
            with col:
                movie_card(*movie, key_prefix)


# ---------------- NUMBER GUESS ----------------
DIFFS = {"Easy (1-50)": (50, 8), "Medium (1-100)": (100, 7), "Hard (1-500)": (500, 9)}


def ng_reset():
    rng, tries = DIFFS[st.session_state.ng_diff]
    st.session_state.ng_range = rng
    st.session_state.ng_max = tries
    st.session_state.ng_secret = random.randint(1, rng)
    st.session_state.ng_history = []
    st.session_state.ng_over = False


def ng_guess():
    s = st.session_state
    if s.ng_over:
        return
    guess, secret, rng = s.ng_input, s.ng_secret, s.ng_range
    if guess == secret:
        s.ng_history.append((guess, "🎯 Correct!"))
        s.ng_over = True
        return
    diff = abs(guess - secret)
    hint = "🔥 Very close!" if diff <= rng * 0.05 else ("🙂 Warm" if diff <= rng * 0.2 else "🥶 Cold")
    direction = "Go higher 👆" if guess < secret else "Go lower 👇"
    s.ng_history.append((guess, f"{direction} {hint}"))
    if len(s.ng_history) >= s.ng_max:
        s.ng_over = True


# ---------------- ROCK PAPER SCISSORS ----------------
RPS = ["🪨 Rock", "📄 Paper", "✂️ Scissors"]
RPS_WINS = {("🪨 Rock", "✂️ Scissors"), ("📄 Paper", "🪨 Rock"), ("✂️ Scissors", "📄 Paper")}


def rps_play(choice):
    pc = random.choice(RPS)
    if choice == pc:
        result = "draw"
    elif (choice, pc) in RPS_WINS:
        result = "win"
        st.session_state.rps_you += 1
        st.session_state.rps_streak += 1
    else:
        result = "lose"
        st.session_state.rps_pc += 1
        st.session_state.rps_streak = 0
    st.session_state.rps_last = (choice, pc, result)


def rps_reset():
    st.session_state.rps_you = 0
    st.session_state.rps_pc = 0
    st.session_state.rps_streak = 0
    st.session_state.rps_last = None


# ---------------- TIC TAC TOE ----------------
LINES = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]


def ttt_winner(b):
    for a, c, d in LINES:
        if b[a] and b[a] == b[c] == b[d]:
            return b[a]
    return None


def ttt_pc_move(b):
    empty = [i for i, v in enumerate(b) if not v]
    for mark in ("⭕", "❌"):  # try to win first, then block
        for i in empty:
            test = b.copy()
            test[i] = mark
            if ttt_winner(test) == mark:
                return i
    if 4 in empty:
        return 4
    return random.choice(empty)


def ttt_click(i):
    b = st.session_state.ttt_board
    if st.session_state.ttt_over or b[i]:
        return
    b[i] = "❌"
    if ttt_winner(b):
        st.session_state.ttt_msg = "🎉 You win!"
        st.session_state.ttt_over = True
        return
    if all(b):
        st.session_state.ttt_msg = "🤝 It's a draw!"
        st.session_state.ttt_over = True
        return
    b[ttt_pc_move(b)] = "⭕"
    if ttt_winner(b):
        st.session_state.ttt_msg = "😅 Computer wins!"
        st.session_state.ttt_over = True
    elif all(b):
        st.session_state.ttt_msg = "🤝 It's a draw!"
        st.session_state.ttt_over = True
    else:
        st.session_state.ttt_msg = "Your turn! You are ❌"


def ttt_reset():
    st.session_state.ttt_board = [""] * 9
    st.session_state.ttt_msg = "Your turn! You are ❌"
    st.session_state.ttt_over = False


# ---------------- QUIZ ----------------
def quiz_reset():
    st.session_state.quiz_i = 0
    st.session_state.quiz_score = 0
    st.session_state.quiz_feedback = None
    st.session_state.quiz_order = random.sample(range(len(QUIZ)), len(QUIZ))


# ---------------- STYLE ----------------
st.markdown("""<style>
.stApp { background: #121420; }
[data-testid="stSidebar"] { background: #1a1d2d; }
.logo { font-size: 28px; font-weight: 700; margin-bottom: 16px; }
.logo span { color: #ffb454; }
.hero { padding: 60px 28px 22px; border-radius: 18px; margin-bottom: 18px;
  background: radial-gradient(circle at 80% 30%, #ffd58a 0 6%, transparent 30%), linear-gradient(120deg, #3b1f5e, #155e75); }
.hero h2 { margin: 0; padding: 4px 0; }
.poster { height: 170px; border-radius: 14px; display: flex; align-items: flex-end; padding: 12px; font-weight: 700; }
.meta { font-size: 13px; color: #9aa0b8; min-height: 62px; margin-top: 6px; }
.top { display: flex; justify-content: space-between; gap: 8px; background: #232739; padding: 10px 12px; border-radius: 10px; margin-bottom: 8px; font-size: 14px; }
</style>""", unsafe_allow_html=True)

# ---------------- SIDEBAR ----------------
with st.sidebar:
    st.markdown('<div class="logo">Cine<span>Nest</span></div>', unsafe_allow_html=True)
    page = st.radio("Menu", ["🏠 Home", "📌 Watchlist", "🎮 Games"], label_visibility="collapsed")
    st.caption(f"{len(st.session_state.watchlist)} movie(s) in watchlist")

# ===== HOME =====
if page == "🏠 Home":
    main, panel = st.columns([3, 1], gap="large")

    with panel:
        query = st.text_input("🔍 Search by title")
        mood = st.selectbox("What's your mood today?", ["Any mood"] + list(MOODS.keys()))
        genres_pick = st.multiselect("Genres (optional)", ALL_GENRES)
        min_rating = st.slider("Minimum rating", 0.0, 10.0, 0.0, 0.1)
        years = st.slider("Release year", 1990, 2025, (1990, 2025))
        sort_by = st.selectbox("Sort by", ["Best match", "Rating", "Newest", "Oldest", "A-Z"])
        count = st.slider("Show up to", 1, 20, 8)
        st.markdown("#### Top rated")
        for t, _, r, _ in sorted(MOVIES, key=lambda m: m[2], reverse=True)[:4]:
            st.markdown(f'<div class="top"><span>{t}</span><span>★ {r}</span></div>', unsafe_allow_html=True)

    with main:
        st.title("Discover")
        best = max(MOVIES, key=lambda m: m[2])
        st.markdown(f'<div class="hero"><small>Top pick</small><h2>{best[0]}</h2>'
                    f'{" · ".join(best[3])} · ★ {best[2]}</div>', unsafe_allow_html=True)

        if st.button("🎲 Surprise me"):
            st.session_state.surprise = random.choice(MOVIES)
        if st.session_state.surprise:
            st.markdown("#### 🎁 Your surprise pick")
            movie_grid([st.session_state.surprise], "sur")

        wanted = set(MOODS[mood]) if mood != "Any mood" else set()
        results = []
        for title, year, rating, genres in MOVIES:
            if rating < min_rating or not (years[0] <= year <= years[1]):
                continue
            if query and query.lower() not in title.lower():
                continue
            if genres_pick and not set(genres_pick) & set(genres):
                continue
            match = len(wanted & set(genres)) if wanted else 0
            if wanted and match == 0:
                continue
            results.append((match, rating, year, title, genres))

        if sort_by == "Best match":
            results.sort(key=lambda r: (r[0], r[1]), reverse=True)
        elif sort_by == "Rating":
            results.sort(key=lambda r: r[1], reverse=True)
        elif sort_by == "Newest":
            results.sort(key=lambda r: r[2], reverse=True)
        elif sort_by == "Oldest":
            results.sort(key=lambda r: r[2])
        else:
            results.sort(key=lambda r: r[3])

        st.write(f"**{len(results)}** movie(s) found")
        if not results:
            st.warning("No movies match these filters. Try loosening them.")
        movie_grid([(t, y, r, g) for _, r, y, t, g in results[:count]], "res")

# ===== WATCHLIST =====
elif page == "📌 Watchlist":
    st.title("My Watchlist")
    saved = [m for m in MOVIES if m[0] in st.session_state.watchlist]
    if not saved:
        st.info("Nothing here yet. Add movies from Home.")
    else:
        st.button("Clear all", on_click=clear_watch)
        movie_grid(saved, "wl")

# ===== GAMES =====
else:
    st.title("Games")
    game = st.radio(
        "Pick a game",
        ["🔢 Number Guess", "✊ Rock Paper Scissors", "⭕ Tic Tac Toe", "🧠 Movie Quiz"],
        horizontal=True,
    )
    st.divider()

    # ---- Number Guess ----
    if game == "🔢 Number Guess":
        st.selectbox("Difficulty", list(DIFFS.keys()), key="ng_diff", on_change=ng_reset)
        rng = st.session_state.ng_range
        max_tries = st.session_state.ng_max
        used = len(st.session_state.ng_history)

        st.subheader(f"I'm thinking of a number between 1 and {rng}")
        st.progress(used / max_tries, text=f"Attempts used: {used} / {max_tries}")

        with st.form("ng_form", clear_on_submit=True):
            st.number_input("Your guess", min_value=1, max_value=rng, value=1, step=1, key="ng_input")
            st.form_submit_button("Guess!", on_click=ng_guess, disabled=st.session_state.ng_over)

        if st.session_state.ng_over:
            if st.session_state.ng_history[-1][1] == "🎯 Correct!":
                st.success(f"🎉 You got it in {used} tries!")
            else:
                st.error(f"💀 Out of tries! The number was {st.session_state.ng_secret}.")

        if st.session_state.ng_history:
            st.markdown("**Your guesses**")
            for n, (g, msg) in enumerate(st.session_state.ng_history, 1):
                st.write(f"{n}. **{g}** → {msg}")
        st.button("🔄 New game", on_click=ng_reset)

    # ---- Rock Paper Scissors ----
    elif game == "✊ Rock Paper Scissors":
        st.subheader("Pick your move")
        cols = st.columns(3)
        for col, opt in zip(cols, RPS):
            col.button(opt, key=f"rps_{opt}", on_click=rps_play, args=(opt,), use_container_width=True)

        last = st.session_state.rps_last
        if last:
            you, pc, result = last
            st.write(f"You: **{you}**  |  Computer: **{pc}**")
            if result == "win":
                st.success("You win this round! 🎉")
            elif result == "lose":
                st.error("Computer wins this round 😅")
            else:
                st.warning("Draw 🤝")

        m1, m2, m3 = st.columns(3)
        m1.metric("You", st.session_state.rps_you)
        m2.metric("Computer", st.session_state.rps_pc)
        m3.metric("🔥 Win streak", st.session_state.rps_streak)
        st.button("Reset score", on_click=rps_reset)

    # ---- Tic Tac Toe ----
    elif game == "⭕ Tic Tac Toe":
        st.subheader("You ❌ vs Computer ⭕")
        board = st.session_state.ttt_board
        for row in range(3):
            cols = st.columns([1, 1, 1, 4])
            for c in range(3):
                i = row * 3 + c
                cols[c].button(
                    board[i] or "⬜",
                    key=f"ttt_{i}",
                    on_click=ttt_click,
                    args=(i,),
                    use_container_width=True,
                )
        msg = st.session_state.ttt_msg
        if st.session_state.ttt_over:
            (st.success if "win!" in msg and "You" in msg else st.info)(msg)
        else:
            st.write(msg)
        st.button("🔄 New game", key="ttt_new", on_click=ttt_reset)

    # ---- Movie Quiz ----
    else:
        i = st.session_state.quiz_i
        total = len(QUIZ)
        if i >= total:
            st.subheader("🏁 Quiz finished!")
            st.metric("Your score", f"{st.session_state.quiz_score} / {total}")
            if st.session_state.quiz_score == total:
                st.balloons()
                st.success("Perfect score! You're a movie buff 🎬")
            elif st.session_state.quiz_score >= total / 2:
                st.info("Nice job! 👏")
            else:
                st.warning("Keep watching more movies 😄")
            st.button("🔄 Play again", on_click=quiz_reset)
        else:
            q, options, answer = QUIZ[st.session_state.quiz_order[i]]
            st.progress(i / total, text=f"Question {i + 1} of {total}")
            st.subheader(q)

            fb = st.session_state.quiz_feedback
            if fb is None:
                with st.form(f"quiz_form_{i}"):
                    pick = st.radio("Choose one", options, index=None)
                    sent = st.form_submit_button("Submit answer")
                if sent:
                    if pick is None:
                        st.warning("Pick an option first.")
                    else:
                        correct = pick == answer
                        if correct:
                            st.session_state.quiz_score += 1
                        st.session_state.quiz_feedback = (correct, answer)
                        st.rerun()
            else:
                correct, ans = fb
                if correct:
                    st.success("✅ Correct!")
                else:
                    st.error(f"❌ Wrong. The answer is **{ans}**.")
                if st.button("Next ➡️"):
                    st.session_state.quiz_i += 1
                    st.session_state.quiz_feedback = None
                    st.rerun()
            st.caption(f"Score: {st.session_state.quiz_score}")