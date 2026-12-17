import ast
import random
import pandas as pd
import streamlit as st
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics.pairwise import cosine_similarity

st.set_page_config(page_title="Movie Recommender", page_icon="🎬", layout="wide")

def names(text, limit=None):
    return [d["name"] for d in ast.literal_eval(text)][:limit]

def director(text):
    return [d["name"] for d in ast.literal_eval(text) if d["job"] == "Director"]

@st.cache_data
def load():
    movies = pd.read_csv("tmdb_5000_movies.csv")
    credits = pd.read_csv("tmdb_5000_credits.csv").drop(columns="title")
    df = movies.merge(credits, left_on="id", right_on="movie_id")

    df["genre_list"] = df["genres"].apply(names)
    df["cast_list"] = df["cast"].apply(names, limit=3)
    words = (df["genre_list"] + df["keywords"].apply(names)
             + df["cast_list"] + df["crew"].apply(director))
    df["tags"] = df["overview"].fillna("") + " " + words.apply(
        lambda w: " ".join(x.replace(" ", "") for x in w))

    vectors = CountVectorizer(max_features=5000, stop_words="english").fit_transform(df["tags"])
    return df, cosine_similarity(vectors)

df, similarity = load()

def choose(i):
    st.session_state.movie = i

def surprise():
    st.session_state.movie = random.randrange(len(df))

st.sidebar.header("Filters")
count = st.sidebar.slider("Number of movies", 4, 20, 10)
rating = st.sidebar.slider("Minimum rating", 0.0, 8.0, 0.0, 0.5)
genres = st.sidebar.multiselect("Genres", sorted({g for gs in df["genre_list"] for g in gs}))

st.title("🎬 Movie Recommender")
i = st.selectbox("Search a movie", df.index, key="movie",
                 format_func=lambda x: df.at[x, "title"])
st.button("🎲 Surprise me", on_click=surprise)

def details(m):
    st.write(f"⭐ {m['vote_average']} | 📅 {str(m['release_date'])[:4]}")
    st.caption(", ".join(m["genre_list"]))
    with st.expander("Story and cast"):
        st.write(m["overview"])
        st.write("**Cast:** " + ", ".join(m["cast_list"]))

st.subheader(df.at[i, "title"])
details(df.loc[i])
st.divider()
st.subheader("You may also like")

results = []
for j in similarity[i].argsort()[::-1]:
    m = df.loc[j]
    if j != i and m["vote_average"] >= rating and (not genres or set(genres) & set(m["genre_list"])):
        results.append((j, m, similarity[i][j]))
    if len(results) == count:
        break

if not results:
    st.warning("No movies match these filters.")

cols = st.columns(2)
for n, (j, m, score) in enumerate(results):
    with cols[n % 2].container(border=True):
        st.markdown(f"**{m['title']}**")
        st.progress(min(float(score), 1.0), text=f"Similarity: {score:.0%}")
        details(m)
        st.button("More like this", key=f"more{j}", on_click=choose, args=(int(j),))