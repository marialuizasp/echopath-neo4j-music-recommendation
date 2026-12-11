from pathlib import Path

import pandas as pd


# Project folders
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"


def load_csv(filename):
    """Load a CSV file from the data folder."""
    file_path = DATA_DIR / filename

    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {filename}")

    return pd.read_csv(file_path)


print("\n🎧 EchoPath - Dataset Validation")
print("=" * 40)


# --------------------------------------------------
# 1. Load datasets
# --------------------------------------------------

artists = load_csv("artists.csv")
genres = load_csv("genres.csv")
moods = load_csv("moods.csv")
songs = load_csv("songs.csv")
users = load_csv("users.csv")
song_genres = load_csv("song_genres.csv")
song_moods = load_csv("song_moods.csv")
likes = load_csv("likes.csv")
listens = load_csv("listens.csv")


print("\n[OK] All CSV files were loaded successfully.")


# --------------------------------------------------
# 2. Check unique IDs
# --------------------------------------------------

print("\nChecking unique IDs...")


def check_unique(df, column, dataset_name):
    duplicates = df[df[column].duplicated()]

    if duplicates.empty:
        print(f"[OK] {dataset_name}: {column} is unique.")
    else:
        print(f"[ERROR] {dataset_name}: duplicated {column} values found.")
        print(duplicates)


check_unique(users, "userId", "users.csv")
check_unique(songs, "songId", "songs.csv")
check_unique(artists, "artistId", "artists.csv")
check_unique(genres, "genreId", "genres.csv")
check_unique(moods, "moodId", "moods.csv")


# --------------------------------------------------
# 3. Validate song -> artist references
# --------------------------------------------------

invalid_artists = songs[
    ~songs["artistId"].isin(artists["artistId"])
]

if invalid_artists.empty:
    print("\n[OK] Every song references an existing artist.")
else:
    print("\n[ERROR] Songs referencing unknown artists:")
    print(invalid_artists)


# --------------------------------------------------
# 4. Validate song -> genre references
# --------------------------------------------------

invalid_song_genres = song_genres[
    ~song_genres["songId"].isin(songs["songId"])
    | ~song_genres["genreId"].isin(genres["genreId"])
]

if invalid_song_genres.empty:
    print("[OK] All song-genre relationships are valid.")
else:
    print("[ERROR] Invalid song-genre relationships:")
    print(invalid_song_genres)


# --------------------------------------------------
# 5. Validate song -> mood references
# --------------------------------------------------

invalid_song_moods = song_moods[
    ~song_moods["songId"].isin(songs["songId"])
    | ~song_moods["moodId"].isin(moods["moodId"])
]

if invalid_song_moods.empty:
    print("[OK] All song-mood relationships are valid.")
else:
    print("[ERROR] Invalid song-mood relationships:")
    print(invalid_song_moods)


# --------------------------------------------------
# 6. Validate likes
# --------------------------------------------------

invalid_likes = likes[
    ~likes["userId"].isin(users["userId"])
    | ~likes["songId"].isin(songs["songId"])
]

if invalid_likes.empty:
    print("[OK] All likes reference existing users and songs.")
else:
    print("[ERROR] Invalid likes:")
    print(invalid_likes)


duplicate_likes = likes[
    likes.duplicated(subset=["userId", "songId"], keep=False)
]

if duplicate_likes.empty:
    print("[OK] No duplicated likes found.")
else:
    print("[ERROR] Duplicated likes found:")
    print(duplicate_likes)


# --------------------------------------------------
# 7. Validate listening history
# --------------------------------------------------

invalid_listens = listens[
    ~listens["userId"].isin(users["userId"])
    | ~listens["songId"].isin(songs["songId"])
]

if invalid_listens.empty:
    print("[OK] All listening records reference existing users and songs.")
else:
    print("[ERROR] Invalid listening records:")
    print(invalid_listens)


duplicate_listens = listens[
    listens.duplicated(subset=["userId", "songId"], keep=False)
]

if duplicate_listens.empty:
    print("[OK] No duplicated listening records found.")
else:
    print("[ERROR] Duplicated listening records found:")
    print(duplicate_listens)


# --------------------------------------------------
# 8. Validate play counts
# --------------------------------------------------

invalid_play_counts = listens[
    listens["playCount"] <= 0
]

if invalid_play_counts.empty:
    print("[OK] All playCount values are greater than zero.")
else:
    print("[ERROR] Invalid playCount values:")
    print(invalid_play_counts)


# --------------------------------------------------
# 9. Check songs without genre
# --------------------------------------------------

songs_without_genre = songs[
    ~songs["songId"].isin(song_genres["songId"])
]

if songs_without_genre.empty:
    print("[OK] Every song has at least one genre.")
else:
    print("[WARNING] Songs without genre:")
    print(songs_without_genre)


# --------------------------------------------------
# 10. Check songs without mood
# --------------------------------------------------

songs_without_mood = songs[
    ~songs["songId"].isin(song_moods["songId"])
]

if songs_without_mood.empty:
    print("[OK] Every song has at least one mood.")
else:
    print("[WARNING] Songs without mood:")
    print(songs_without_mood)


# --------------------------------------------------
# Dataset summary
# --------------------------------------------------

print("\nDataset Summary")
print("=" * 40)

print(f"Users:          {len(users)}")
print(f"Songs:          {len(songs)}")
print(f"Artists:        {len(artists)}")
print(f"Genres:         {len(genres)}")
print(f"Moods:          {len(moods)}")
print(f"Likes:          {len(likes)}")
print(f"Listening rows: {len(listens)}")


print("\n✅ Validation finished.")