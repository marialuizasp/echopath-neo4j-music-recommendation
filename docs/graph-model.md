# 🎧 EchoPath Graph Data Model

> **Every discovery has a path.**

EchoPath models music discovery as a network of connections between **listeners, songs, artists, genres, and moods**.

Instead of treating music as isolated records, the graph captures how these elements connect, making it possible to support both **analytical exploration** and **explainable music recommendations**.

---

## 🕸️ The Graph at a Glance

The model is centered around the `Song` node.

A song can be:

- ❤️ liked by a listener
- ▶️ played multiple times
- 🎤 performed by an artist
- 🎼 connected to one or more genres
- ✨ associated with one or more moods

### Core structure

```text
User ── LIKES ─────────────→ Song
  │                           │
  └── LISTENED_TO ──────────→ │
                              ├── PERFORMED_BY ──→ Artist
                              ├── HAS_GENRE ─────→ Genre
                              └── HAS_MOOD ──────→ Mood
```

> 💡 **Why this matters:**
> These connections allow EchoPath to move beyond simple filters and explore paths such as
> **Listener → Song → Genre → New Song** or **Listener → Song ← Similar Listener → New Song**.

---

# 🧩 Node Labels

EchoPath currently uses five node labels.

| Node | Represents | Key identifier |
|---|---|---|
| 👤 `User` | A fictional listener | `userId` |
| 🎵 `Song` | A song in the catalog | `songId` |
| 🎤 `Artist` | The performer of a song | `artistId` |
| 🎼 `Genre` | A musical genre | `genreId` |
| ✨ `Mood` | A project-defined musical mood | `moodId` |

---

## 👤 User

Represents a fictional listener in the sample dataset.

### Properties

| Property | Description |
|---|---|
| `userId` | Unique listener identifier |
| `name` | Fictional display name |

### Example

```text
User
├── userId: U001
└── name: Ana
```

The fictional users allow the project to simulate listening patterns without using personal information from real listeners.

---

## 🎵 Song

Represents a song available for discovery.

### Properties

| Property | Description |
|---|---|
| `songId` | Unique song identifier |
| `title` | Song title |
| `releaseYear` | Release year |

### Example

```text
Song
├── songId: S001
├── title: Blinding Lights
└── releaseYear: 2019
```

A `Song` acts as the main connection point in the EchoPath graph.

---

## 🎤 Artist

Represents the performer associated with a song.

### Properties

| Property | Description |
|---|---|
| `artistId` | Unique artist identifier |
| `name` | Artist name |

### Connection

```cypher
(:Song)-[:PERFORMED_BY]->(:Artist)
```

---

## 🎼 Genre

Represents a musical genre.

### Properties

| Property | Description |
|---|---|
| `genreId` | Unique genre identifier |
| `name` | Genre name |

A song can connect to **more than one genre**, allowing the graph to represent musical overlap rather than forcing every song into a single category.

```cypher
(:Song)-[:HAS_GENRE]->(:Genre)
```

---

## ✨ Mood

Represents a musical mood used by the EchoPath discovery experience.

### Properties

| Property | Description |
|---|---|
| `moodId` | Unique mood identifier |
| `name` | Mood label |

Examples in the initial dataset include:

`Energetic` · `Happy` · `Calm` · `Melancholic` · `Dreamy` · `Focus` · `Romantic` · `Reflective`

> ⚠️ **Dataset note**
> Mood classifications in this initial version are manually assigned, project-defined categories.
> They should **not** be interpreted as official metadata supplied by artists, streaming platforms, or music providers.

---

# 🔗 Relationships

Nodes describe the entities in EchoPath.

**Relationships describe the story between them.**

---

## ❤️ `LIKES`

```cypher
(:User)-[:LIKES]->(:Song)
```

Represents an explicit preference for a song.

### Example

```text
Ana ── LIKES ──→ Blinding Lights
```

This relationship becomes especially useful when two listeners like some of the same songs.

---

## ▶️ `LISTENED_TO`

```cypher
(:User)-[:LISTENED_TO {playCount: 18}]->(:Song)
```

Represents simulated listening behavior.

### Relationship property

| Property | Description |
|---|---|
| `playCount` | Number of simulated plays |

Example:

```text
Ana
 │
 │ LISTENED_TO
 │ playCount: 18
 ↓
Blinding Lights
```

> 🧪 **Simulation note**
> Listening behavior in the initial sample dataset is fictional and was created specifically to demonstrate graph analysis and recommendation logic.

This also demonstrates an important Neo4j concept: **relationships can have their own properties**.

---

## 🎙️ `PERFORMED_BY`

```cypher
(:Song)-[:PERFORMED_BY]->(:Artist)
```

Connects a song with its performer.

Example:

```text
Blinding Lights ── PERFORMED_BY ──→ The Weeknd
```

---

## 🎼 `HAS_GENRE`

```cypher
(:Song)-[:HAS_GENRE]->(:Genre)
```

Connects songs to their musical genres.

Because multiple relationships are allowed, a song can belong to more than one genre.

Example:

```text
                    ┌──→ Pop
Blinding Lights ────┤
                    └──→ Synth-pop
```

---

## ✨ `HAS_MOOD`

```cypher
(:Song)-[:HAS_MOOD]->(:Mood)
```

Connects songs to one or more project-defined moods.

Example:

```text
                ┌──→ Calm
Space Song ─────┼──→ Dreamy
                └──→ Melancholic
```

This relationship will later help EchoPath create gradual musical journeys between different listening experiences.

---

# 🧠 How Recommendations Emerge From the Graph

The recommendation engine will not rely on a single connection.

EchoPath can explore **paths across the graph** to understand why another song may be relevant.

---

## 👥 Path 01 · Similar Listener Discovery

### Question

> Who shares some of this listener's musical preferences?

### Graph path

```text
User
 ↓ LIKES
Song
 ↑ LIKES
Similar User
```

### Cypher pattern

```cypher
(:User)-[:LIKES]->(:Song)<-[:LIKES]-(:User)
```

If two listeners like several of the same songs, the graph provides evidence of overlapping preferences.

---

## 🎯 Path 02 · Collaborative Recommendation

### Question

> What does a similar listener like that the current listener has not discovered yet?

### Graph path

```text
User
 ↓ LIKES
Shared Song
 ↑ LIKES
Similar User
 ↓ LIKES
Candidate Song
```

### Cypher pattern

```cypher
(:User)
-[:LIKES]->(:Song)
<-[:LIKES]-(:User)
-[:LIKES]->(:Song)
```

This becomes one of the foundations of EchoPath's recommendation logic.

---

## 🎼 Path 03 · Genre Discovery

### Question

> Which other songs are connected to genres already present in the listener's preferences?

### Graph path

```text
User
 ↓ LIKES
Song
 ↓ HAS_GENRE
Genre
 ↑ HAS_GENRE
Candidate Song
```

This allows EchoPath to preserve some musical familiarity while introducing something new.

---

## ✨ Path 04 · Mood Discovery

### Question

> Which songs can create a meaningful transition toward another listening mood?

### Graph path

```text
Starting Song
 ↓ HAS_MOOD
Mood
 ↑ HAS_MOOD
Candidate Song
```

This is particularly important for the **music journey** concept behind EchoPath.

---

# 🛤️ From Recommendation to Journey

A traditional recommendation system might simply return:

```text
Recommended for you:
1. Song A
2. Song B
3. Song C
```

EchoPath is designed to explore something different:

```text
Starting Song
      ↓
Transition
      ↓
Discovery
      ↓
Transition
      ↓
Destination
```

The goal is not only to answer:

> **What should I listen to next?**

but also:

> **What path can take me there, and why does that path make sense?**

---

# 🔍 Explainability by Design

Because recommendations emerge from graph connections, EchoPath can expose the reasoning behind a suggestion.

Instead of only showing:

> **Recommended: Midnight City**

the experience can eventually explain:

> Listeners who liked some of the same songs also liked *Midnight City*, and the song shares musical characteristics with your current listening path.

The user will then be able to explore the underlying graph connection.

This makes **explainability part of the user experience**, rather than a technical detail hidden inside the recommendation engine.

---

# 🗺️ Visual Graph Model

The conceptual graph model is documented separately in:

**`docs/graph-model.png`**

The visual model includes:

- node labels
- key properties
- relationship types
- relationship direction
- `playCount` on `LISTENED_TO`

After the database is implemented in Neo4j, the repository will also include the schema generated from the actual database using:

```cypher
CALL db.schema.visualization();
```

This will allow the project to compare the **designed model** with the **implemented graph**.

---

## 🚀 What Comes Next?

With the graph model defined, the next implementation steps are:

1. Create Neo4j uniqueness constraints
2. Load nodes from CSV
3. Build relationships
4. Validate the implemented graph
5. Run business queries
6. Build the first recommendation query
7. Transform recommendations into EchoPath music journeys
