"""EchoPath: validate and optionally import the five node CSV files into Neo4j Aura.

Run without arguments for a safe dry run. Use --apply to write to the database.
"""

import argparse
import os
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from neo4j import GraphDatabase

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
SPECS = [
    ("users.csv", "User", "userId", {"name": "name"}),
    ("artists.csv", "Artist", "artistId", {"name": "name"}),
    ("genres.csv", "Genre", "genreId", {"name": "name"}),
    ("moods.csv", "Mood", "moodId", {"name": "name"}),
    ("songs.csv", "Song", "songId", {"title": "title", "releaseYear": "releaseYear"}),
]


def prepare():
    datasets = []
    for filename, label, key, fields in SPECS:
        path = DATA / filename
        if not path.is_file():
            raise ValueError(f"Missing file: {path}")
        frame = pd.read_csv(path, dtype="string", keep_default_na=False)
        required = [key, *fields.values()]
        missing = set(required) - set(frame.columns)
        if missing:
            raise ValueError(f"{filename}: missing columns {sorted(missing)}")
        if any(frame[col].str.strip().eq("").any() for col in required):
            raise ValueError(f"{filename}: empty required value")
        if frame[key].duplicated().any():
            raise ValueError(f"{filename}: duplicate {key}")
        rows = []
        for record in frame.to_dict("records"):
            props = {key: str(record[key]).strip()}
            for prop, column in fields.items():
                value = str(record[column]).strip()
                if prop == "releaseYear":
                    try:
                        value = int(value)
                    except ValueError as exc:
                        raise ValueError(f"{filename}: invalid releaseYear {value!r}") from exc
                props[prop] = value
            rows.append(props)
        datasets.append((filename, label, key, rows))
    return datasets


def main():
    parser = argparse.ArgumentParser(description="EchoPath node import (dry-run by default)")
    parser.add_argument("--apply", action="store_true", help="Write nodes to Neo4j Aura")
    args = parser.parse_args()
    datasets = prepare()
    for filename, label, _, rows in datasets:
        print(f"[OK] {filename}: {len(rows)} {label} rows validated")
    print(f"[OK] Total expected nodes: {sum(len(rows) for *_, rows in datasets)}")
    if not args.apply:
        print("[DRY RUN] No database connection or changes. Use --apply only when ready.")
        return

    load_dotenv(ROOT / ".env", override=True)
    uri = os.getenv("NEO4J_URI", "").strip()
    username = os.getenv("NEO4J_USERNAME", "").strip()
    password = os.getenv("NEO4J_PASSWORD", "")
    if not uri.startswith("neo4j+s://") or not username or not password:
        raise ValueError("Missing secure Neo4j connection configuration in .env")
    with GraphDatabase.driver(uri, auth=(username, password)) as driver:
        driver.verify_connectivity()
        with driver.session() as session:
            for _, label, key, rows in datasets:
                # Labels and property names come only from the fixed SPECS above.
                query = (f"UNWIND $rows AS row MERGE (n:{label} {{{key}: row.{key}}}) "
                         "SET n += row")
                session.execute_write(lambda tx, q=query, r=rows: tx.run(q, rows=r).consume())
                print(f"[IMPORTED] {label}: {len(rows)} records processed")
            counts = session.execute_read(lambda tx: {
                record["label"]: record["total"]
                for record in tx.run("MATCH (n) UNWIND labels(n) AS label RETURN label, count(*) AS total")
            })
    print("[DONE] Database node counts:", counts)


if __name__ == "__main__":
    main()
