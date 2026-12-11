"""EchoPath hybrid recommender with graph-grounded explanations.

Install at app/recommender.py. From the project root:
    python app/recommender.py --user U003 --limit 10
Read-only; preserves the validated Hybrid v3 ranking.
"""
import argparse
import os
from pathlib import Path

from dotenv import load_dotenv
from neo4j import GraphDatabase

ROOT = Path(__file__).resolve().parent.parent
RANKING_FILE = ROOT / "cypher" / "04_hybrid_recommendation_v3.cypher"
EXPLANATION_FILE = ROOT / "cypher" / "05_recommendation_explanations.cypher"


def load_query(path: Path, sample_id: str, user_id: str, limit: int) -> str:
    if not path.is_file():
        raise FileNotFoundError(f"Missing query: {path.name}")
    query = path.read_text(encoding="utf-8")
    marker = "{userId: '" + sample_id + "'}"
    if query.count(marker) != 1:
        raise ValueError(f"Unexpected user placeholder in {path.name}")
    query = query.replace(marker, "{userId: $user_id}")
    # Both maintained queries end in a fixed LIMIT clause.
    import re
    query, count = re.subn(r"LIMIT\s+\d+\s*;\s*$", "LIMIT $limit;", query)
    if count != 1:
        raise ValueError(f"Unexpected LIMIT clause in {path.name}")
    return query


def describe(row: dict) -> str:
    parts = []
    genres = row.get("sharedGenres") or []
    moods = row.get("sharedMoods") or []
    people = row.get("recommendedBy") or []
    if genres:
        parts.append("Shared genres: " + ", ".join(sorted(genres)))
    if moods:
        parts.append("Shared moods: " + ", ".join(sorted(moods)))
    if people:
        names = sorted({p["name"] for p in people if p.get("name")})
        if names:
            parts.append("Liked by similar listeners: " + ", ".join(names))
    return ". ".join(parts) + ("." if parts else "No matching explanation signals found.")


def get_recommendations(user_id: str, limit: int = 10) -> list[dict]:
    if not isinstance(user_id, str) or not user_id.strip():
        raise ValueError("User ID cannot be empty")
    if not isinstance(limit, int) or not 1 <= limit <= 100:
        raise ValueError("Limit must be between 1 and 100")
    user_id = user_id.strip()
    ranking_query = load_query(RANKING_FILE, "U001", user_id, limit)
    # Get explanations for every unseen candidate, not just the first 10.
    explanation_query = load_query(EXPLANATION_FILE, "U003", user_id, 100)
    load_dotenv(ROOT / ".env", override=True)
    uri = os.getenv("NEO4J_URI", "").strip()
    username = os.getenv("NEO4J_USERNAME", "").strip()
    password = os.getenv("NEO4J_PASSWORD", "")
    if not uri.startswith("neo4j+s://") or not username or not password:
        raise ValueError("Check Neo4j credentials in .env")

    with GraphDatabase.driver(uri, auth=(username, password)) as driver:
        driver.verify_connectivity()
        with driver.session() as session:
            def read_both(tx):
                ranking = [dict(r) for r in tx.run(ranking_query, user_id=user_id, limit=limit)]
                details = [dict(r) for r in tx.run(explanation_query, user_id=user_id, limit=100)]
                return ranking, details
            ranking, details = session.execute_read(read_both)

    by_title = {row["recommendedSong"]: row for row in details}
    for row in ranking:
        detail = by_title.get(row["recommendedSong"], {})
        row["sharedGenres"] = detail.get("sharedGenres", [])
        row["sharedMoods"] = detail.get("sharedMoods", [])
        row["recommendedBy"] = detail.get("recommendedBy", [])
        row["explanation"] = describe(detail)
    return ranking


def main():
    parser = argparse.ArgumentParser(description="EchoPath Hybrid v3 recommendations with explanations")
    parser.add_argument("--user", default="U003")
    parser.add_argument("--limit", type=int, default=10)
    args = parser.parse_args()
    try:
        results = get_recommendations(args.user, args.limit)
        if not results:
            print(f"No recommendations for {args.user}.")
        for index, row in enumerate(results, 1):
            print(f"{index:2}. {row['recommendedSong']} | hybridScore={row['hybridScore']:.3f}")
            print("    Why this song? " + row["explanation"])
    except Exception as exc:
        # Avoid exposing credentials or server details in terminal output.
        print(f"[ERROR] {type(exc).__name__}. Check local configuration and Cypher files.")
        raise SystemExit(1) from None


if __name__ == "__main__":
    main()
