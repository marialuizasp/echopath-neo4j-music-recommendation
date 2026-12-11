# 🎧 EchoPath

**Explainable music recommendations powered by graph relationships**

EchoPath is a portfolio prototype that uses **Neo4j Aura**, **Cypher**, **Python**, and **Streamlit** to recommend songs based on musical attributes, listening history, and overlapping preferences between listeners. It is built with a small, fictional dataset and emphasizes transparent, reproducible recommendations rather than claims of production-level accuracy.

## What it does

- Models listeners, songs, artists, genres, and moods as a graph.
- Suggests songs a listener has **neither liked nor listened to**.
- Combines three signals in **Hybrid Recommendation v3**.
- Explains recommendations using shared genres, shared moods, and similar listeners.
- Provides a Streamlit interface with a listener selector and ranked recommendation cards.

## Technology

| Component | Technology |
| --- | --- |
| Graph database | Neo4j AuraDB |
| Query language | Cypher |
| Application | Python, Neo4j Python driver, pandas, python-dotenv |
| UI | Streamlit |
| Tests | Python `unittest` |

## Graph data model

**Node labels and identifiers**

| Label | Unique identifier | Other properties |
| --- | --- | --- |
| `User` | `userId` | `name` |
| `Song` | `songId` | `title`, `releaseYear` |
| `Artist` | `artistId` | `name` |
| `Genre` | `genreId` | `name` |
| `Mood` | `moodId` | `name` |

**Directed relationships**

| Relationship | Pattern | Meaning |
| --- | --- | --- |
| `LIKES` | `(User)-[:LIKES]->(Song)` | Explicitly liked song |
| `LISTENED_TO` | `(User)-[:LISTENED_TO {playCount}]->(Song)` | Listening frequency |
| `PERFORMED_BY` | `(Song)-[:PERFORMED_BY]->(Artist)` | Performing artist |
| `HAS_GENRE` | `(Song)-[:HAS_GENRE]->(Genre)` | Musical genre |
| `HAS_MOOD` | `(Song)-[:HAS_MOOD]->(Mood)` | Musical mood |

The dataset contains **10 fictional users, 15 songs, 15 artists, 10 genres, and 8 moods**, yielding **58 nodes**. The imported graph has **152 relationships**: 41 likes, 41 listening records, 15 artist links, 26 genre links, and 29 mood links. These counts were verified in the development instance.

## Recommendation approach

Hybrid v3 scores each *unseen* candidate song using:

1. **Content similarity (40%)**: number of distinct genres and moods shared with songs the target user liked.
2. **Listening signal (30%)**: sum of `playCount` values attached to the target user's listened songs that share each candidate's genres and moods.
3. **Collaborative signal (30%)**: for each other listener who likes the candidate, count their songs liked in common with the target listener; sum across these listeners.

Each raw component is normalized **by the highest raw value among the current user's unseen candidate songs**. The experimental score is:

`hybridScore = 0.40 × normalizedContent + 0.30 × normalizedListening + 0.30 × normalizedCollaborative`

Scores are **relative ranking values, not probabilities** of liking a song. Weights are initial design choices, not optimized parameters. The algorithm excludes songs with an existing `LIKES` or `LISTENED_TO` edge from the target user.

### Explainability

A second read-only Cypher query retrieves the shared genre names, mood names, and similar listeners who liked a candidate. The Python recommender attaches these details to the **unchanged Hybrid v3 ranking**. If a signal is absent, the explanation omits it rather than inventing a reason.

## Project structure

```text
echopath-neo4j-music-recommendation/
├── app/
│   ├── recommender.py
│   └── streamlit_app.py
├── cypher/
│   ├── 01_constraints.cypher
│   ├── 02_load_nodes.cypher
│   ├── 04_hybrid_recommendation_v3.cypher
│   └── 05_recommendation_explanations.cypher
├── data/
│   ├── artists.csv
│   ├── genres.csv
│   ├── likes.csv
│   ├── listens.csv
│   ├── moods.csv
│   ├── song_genres.csv
│   ├── song_moods.csv
│   ├── songs.csv
│   └── users.csv
├── scripts/
│   ├── validate_data.py
│   ├── import_nodes.py
│   ├── import_relationships.py
│   └── test_connection.py
├── tests/
│   └── test_recommender.py
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Run locally

### 1. Prerequisites

- Python with a virtual environment (the project was developed on Windows).
- A running Neo4j AuraDB instance with a valid connection URI and credentials.
- The nine CSV files in `data/`.

### 2. Install dependencies

From the project root in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 3. Configure credentials securely

Copy the template:

```powershell
Copy-Item .env.example .env
```

Edit **only your local `.env`**:

```dotenv
NEO4J_URI=neo4j+s://YOUR_INSTANCE.databases.neo4j.io
NEO4J_USERNAME=neo4j
NEO4J_PASSWORD=YOUR_PRIVATE_PASSWORD
```

Never commit `.env`, share the password, or put credentials in Python/Cypher files. Verify `.env` is ignored by Git.

### 4. Validate and import the graph

```powershell
.\.venv\Scripts\python.exe scripts\validate_data.py
.\.venv\Scripts\python.exe scripts\test_connection.py
.\.venv\Scripts\python.exe scripts\import_nodes.py
.\.venv\Scripts\python.exe scripts\import_nodes.py --apply
.\.venv\Scripts\python.exe scripts\import_relationships.py
.\.venv\Scripts\python.exe scripts\import_relationships.py --apply
```

**Caution:** the commands with `--apply` **write to the database**. Review the dry-run output first. Create the five uniqueness constraints from `cypher/01_constraints.cypher` before importing nodes if setting up a fresh database. The legacy `02_load_nodes.cypher` contains a `CSV_URL` placeholder; the tested Python import scripts are the recommended import path.

### 5. Get recommendations in the terminal

```powershell
.\.venv\Scripts\python.exe app\recommender.py --user U003 --limit 10
```

### 6. Start the Streamlit interface

```powershell
.\.venv\Scripts\python.exe -m streamlit run app\streamlit_app.py
```

Open the **Local URL** printed by Streamlit (typically `http://localhost:8501`). Choose a listener, adjust the number of recommendations, and select **Find my music**.

## Testing

Offline unit tests:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Optional read-only live integration tests (PowerShell):

```powershell
$env:ECHOPATH_LIVE_TESTS="1"
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
Remove-Item Env:ECHOPATH_LIVE_TESTS
```

During development, **8 tests passed** with the live integration tests enabled. They cover basic explanations, input validation, known ranking behavior, unknown users, and limits. This is a small test suite, not comprehensive production coverage.

## Example results

The following examples were observed in the development dataset:

| Listener | Top recommendation | Hybrid v3 score |
| --- | --- | ---: |
| Ana (`U001`) | Get Lucky | 0.892 |
| Bruno (`U002`) | Dog Days Are Over | 1.000 |
| Clara (`U003`) | Do I Wanna Know? | 0.810 |

Example explanation for Clara's top result:

> **Do I Wanna Know?** shares Alternative and Rock genres, Melancholic and Reflective moods, and is liked by similar listeners Daniel and Hugo.

These are **dataset-specific outputs**, not generalizable performance claims. A score of 1.000 does not mean a 100% chance of liking the song.

## Limitations and future work

- **Small, fictional dataset**: not representative of real-world users or catalog diversity.
- **No offline relevance evaluation yet**: consider train/test splits and ranking metrics such as Precision@K, Recall@K, and NDCG@K when sufficient interactions exist.
- **Heuristic weighting**: the 40/30/30 combination and per-user max normalization should be evaluated and tuned; they are not learned parameters.
- **Popularity and sparse-history effects**: shared likes can favor active listeners; users with no listening or like history may receive no recommendations.
- **No real-time personalization pipeline**: this is a read-only prototype over imported CSV data.
- **UI and security**: the app is intended for local demonstration; any public deployment requires appropriate secrets management, access controls, and operational safeguards.

Potential next steps include a more comprehensive test suite, normalized user similarity (e.g. Jaccard), richer explanations, model evaluation, screenshots, and deployment documentation.

## Project status

- [x] Graph model and CSV validation
- [x] Neo4j Aura import: 58 nodes and 152 relationships
- [x] Hybrid v3 Cypher and Python recommender
- [x] Explanation query and user-facing explanations
- [x] Initial unit and integration tests
- [x] Local Streamlit UI
- [ ] Quantitative recommendation-quality evaluation
- [ ] Production deployment

---

**EchoPath** is an educational graph-based recommendation project intended for portfolio demonstration.
