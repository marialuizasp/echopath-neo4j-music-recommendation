// ==========================================================
// EchoPath
// 01 - Database Constraints
// ==========================================================
//
// Creates uniqueness constraints for the main node labels.
//
// These constraints prevent duplicate identifiers from being
// created during data loading.
// ==========================================================


// User
CREATE CONSTRAINT user_id_unique IF NOT EXISTS
FOR (u:User)
REQUIRE u.userId IS UNIQUE;


// Song
CREATE CONSTRAINT song_id_unique IF NOT EXISTS
FOR (s:Song)
REQUIRE s.songId IS UNIQUE;


// Artist
CREATE CONSTRAINT artist_id_unique IF NOT EXISTS
FOR (a:Artist)
REQUIRE a.artistId IS UNIQUE;


// Genre
CREATE CONSTRAINT genre_id_unique IF NOT EXISTS
FOR (g:Genre)
REQUIRE g.genreId IS UNIQUE;


// Mood
CREATE CONSTRAINT mood_id_unique IF NOT EXISTS
FOR (m:Mood)
REQUIRE m.moodId IS UNIQUE;