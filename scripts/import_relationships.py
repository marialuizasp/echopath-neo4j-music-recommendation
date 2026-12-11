"""EchoPath relationship importer. Dry run by default; --apply writes to Neo4j."""
import argparse
import os
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from neo4j import GraphDatabase

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"


def read(name, columns):
    df = pd.read_csv(DATA / name, dtype="string", keep_default_na=False)
    missing = set(columns) - set(df.columns)
    if missing:
        raise ValueError(f"{name}: missing columns {sorted(missing)}")
    if any(df[c].str.strip().eq("").any() for c in columns):
        raise ValueError(f"{name}: blank required value")
    for c in columns:
        df[c] = df[c].str.strip()
    return df


def prepare():
    users = read("users.csv", ["userId"])
    songs = read("songs.csv", ["songId", "artistId"])
    artists = read("artists.csv", ["artistId"])
    genres = read("genres.csv", ["genreId"])
    moods = read("moods.csv", ["moodId"])
    sg = read("song_genres.csv", ["songId", "genreId"])
    sm = read("song_moods.csv", ["songId", "moodId"])
    likes = read("likes.csv", ["userId", "songId"])
    listens = read("listens.csv", ["userId", "songId", "playCount"])

    def check(df, left, valid, name):
        if not df[left].isin(set(valid)).all():
            raise ValueError(f"{name}: unknown {left} reference")

    for df, cols, name in [(sg, ["songId", "genreId"], "song_genres.csv"),
                           (sm, ["songId", "moodId"], "song_moods.csv"),
                           (likes, ["userId", "songId"], "likes.csv"),
                           (listens, ["userId", "songId"], "listens.csv")]:
        if df.duplicated(subset=cols).any():
            raise ValueError(f"{name}: duplicated relationship")
    for df, col, valid, name in [
        (songs, "artistId", artists.artistId, "songs.csv"),
        (sg, "songId", songs.songId, "song_genres.csv"),
        (sg, "genreId", genres.genreId, "song_genres.csv"),
        (sm, "songId", songs.songId, "song_moods.csv"),
        (sm, "moodId", moods.moodId, "song_moods.csv"),
        (likes, "userId", users.userId, "likes.csv"),
        (likes, "songId", songs.songId, "likes.csv"),
        (listens, "userId", users.userId, "listens.csv"),
        (listens, "songId", songs.songId, "listens.csv"),
    ]:
        check(df, col, valid, name)
    try:
        counts = pd.to_numeric(listens.playCount, errors="raise")
    except (ValueError, TypeError) as exc:
        raise ValueError("listens.csv: invalid playCount") from exc
    if (counts <= 0).any() or (counts % 1 != 0).any():
        raise ValueError("listens.csv: playCount must be a positive integer")
    listens["playCount"] = counts.astype(int)
    return [
        ("PERFORMED_BY", songs[["songId", "artistId"]].to_dict("records"),
         "MATCH (s:Song {songId: row.songId}) MATCH (a:Artist {artistId: row.artistId}) MERGE (s)-[:PERFORMED_BY]->(a)"),
        ("HAS_GENRE", sg.to_dict("records"),
         "MATCH (s:Song {songId: row.songId}) MATCH (g:Genre {genreId: row.genreId}) MERGE (s)-[:HAS_GENRE]->(g)"),
        ("HAS_MOOD", sm.to_dict("records"),
         "MATCH (s:Song {songId: row.songId}) MATCH (m:Mood {moodId: row.moodId}) MERGE (s)-[:HAS_MOOD]->(m)"),
        ("LIKES", likes.to_dict("records"),
         "MATCH (u:User {userId: row.userId}) MATCH (s:Song {songId: row.songId}) MERGE (u)-[:LIKES]->(s)"),
        ("LISTENED_TO", listens.to_dict("records"),
         "MATCH (u:User {userId: row.userId}) MATCH (s:Song {songId: row.songId}) MERGE (u)-[r:LISTENED_TO]->(s) SET r.playCount = row.playCount"),
    ]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true", help="Write relationships to Neo4j")
    args = parser.parse_args()
    batches = prepare()
    for kind, rows, _ in batches:
        print(f"[OK] {kind}: {len(rows)} validated")
    print(f"[OK] Expected relationships: {sum(len(rows) for _, rows, _ in batches)}")
    if not args.apply:
        print("[DRY RUN] No database changes made.")
        return
    load_dotenv(ROOT / ".env", override=True)
    uri = os.getenv("NEO4J_URI", "").strip()
    user = os.getenv("NEO4J_USERNAME", "").strip()
    password = os.getenv("NEO4J_PASSWORD", "")
    if not uri.startswith("neo4j+s://") or not user or not password:
        raise ValueError("Missing secure Neo4j credentials in .env")
    with GraphDatabase.driver(uri, auth=(user, password)) as driver:
        driver.verify_connectivity()
        with driver.session() as session:
            node_count = session.execute_read(lambda tx: tx.run("MATCH (n) RETURN count(n) AS c").single()["c"])
            if node_count != 58:
                raise ValueError(f"Expected 58 nodes before import; found {node_count}")
            for kind, rows, query in batches:
                session.execute_write(lambda tx, q=query, r=rows: tx.run("UNWIND $rows AS row " + q, rows=r).consume())
                print(f"[IMPORTED] {kind}: {len(rows)} rows processed")
            result = session.execute_read(lambda tx: [(r["type"], r["total"]) for r in tx.run(
                "MATCH ()-[r]->() RETURN type(r) AS type, count(r) AS total ORDER BY type")])
            print("[DONE] Relationship counts:", dict(result))


if __name__ == "__main__":
    main()
