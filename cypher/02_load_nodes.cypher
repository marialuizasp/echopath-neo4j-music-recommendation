// ==========================================================
// EchoPath
// 02 - Load Nodes
// ==========================================================
//
// Creates the main nodes used by the EchoPath graph.
//
// Node labels:
// - User
// - Song
// - Artist
// - Genre
// - Mood
//
// MERGE is used with each unique identifier to avoid
// creating duplicate nodes if the script is executed again.
// ==========================================================


// ----------------------------------------------------------
// Users
// ----------------------------------------------------------

LOAD CSV WITH HEADERS FROM 'CSV_URL/users.csv' AS row

MERGE (u:User {userId: row.userId})

SET
    u.name = row.name;


// ----------------------------------------------------------
// Artists
// ----------------------------------------------------------

LOAD CSV WITH HEADERS FROM 'CSV_URL/artists.csv' AS row

MERGE (a:Artist {artistId: row.artistId})

SET
    a.name = row.name;


// ----------------------------------------------------------
// Genres
// ----------------------------------------------------------

LOAD CSV WITH HEADERS FROM 'CSV_URL/genres.csv' AS row

MERGE (g:Genre {genreId: row.genreId})

SET
    g.name = row.name;


// ----------------------------------------------------------
// Moods
// ----------------------------------------------------------

LOAD CSV WITH HEADERS FROM 'CSV_URL/moods.csv' AS row

MERGE (m:Mood {moodId: row.moodId})

SET
    m.name = row.name;


// ----------------------------------------------------------
// Songs
// ----------------------------------------------------------

LOAD CSV WITH HEADERS FROM 'CSV_URL/songs.csv' AS row

MERGE (s:Song {songId: row.songId})

SET
    s.title = row.title,
    s.releaseYear = toInteger(row.releaseYear);