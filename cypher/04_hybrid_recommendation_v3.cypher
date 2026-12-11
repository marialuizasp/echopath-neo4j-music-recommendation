// EchoPath | Hybrid Recommendation v3 (corrected)
// Read-only. Experimental weights: content 40%, listening 30%, collaborative 30%.
// Each component is normalized by its maximum across unseen songs.

MATCH (target:User {userId: 'U001'})
MATCH (candidate:Song)
WHERE NOT EXISTS {
  MATCH (target)-[:LIKES|LISTENED_TO]->(candidate)
}

// Content: distinct genres and moods shared with liked songs.
CALL (target, candidate) {
  OPTIONAL MATCH (target)-[:LIKES]->(:Song)-[:HAS_GENRE]->(g:Genre)<-[:HAS_GENRE]-(candidate)
  WITH target, candidate, count(DISTINCT g) AS genreScore
  OPTIONAL MATCH (target)-[:LIKES]->(:Song)-[:HAS_MOOD]->(m:Mood)<-[:HAS_MOOD]-(candidate)
  RETURN genreScore, count(DISTINCT m) AS moodScore
}

// Listening: sum of play counts per matching genre or mood.
CALL (target, candidate) {
  OPTIONAL MATCH (target)-[r:LISTENED_TO]->(:Song)-[:HAS_GENRE]->(g:Genre)<-[:HAS_GENRE]-(candidate)
  WITH target, candidate, coalesce(sum(r.playCount), 0) AS weightedGenreScore
  OPTIONAL MATCH (target)-[r:LISTENED_TO]->(:Song)-[:HAS_MOOD]->(m:Mood)<-[:HAS_MOOD]-(candidate)
  RETURN weightedGenreScore, coalesce(sum(r.playCount), 0) AS weightedMoodScore
}

// Collaborative: each other user contributes their number of shared likes
// only when that user also likes the candidate.
CALL (target, candidate) {
  OPTIONAL MATCH (target)-[:LIKES]->(shared:Song)<-[:LIKES]-(other:User)-[:LIKES]->(candidate)
  WHERE other <> target
  WITH other, count(DISTINCT shared) AS commonLikes
  RETURN coalesce(sum(commonLikes), 0) AS collaborativeScore
}

WITH candidate, genreScore, moodScore, weightedGenreScore, weightedMoodScore,
     collaborativeScore,
     genreScore + moodScore AS contentRaw,
     weightedGenreScore + weightedMoodScore AS listeningRaw
WITH collect({song: candidate, genre: genreScore, mood: moodScore,
              weightedGenre: weightedGenreScore, weightedMood: weightedMoodScore,
              collaborative: collaborativeScore, content: contentRaw,
              listening: listeningRaw}) AS candidates
UNWIND candidates AS c
WITH c,
     reduce(mx = 0, x IN candidates | CASE WHEN x.content > mx THEN x.content ELSE mx END) AS maxContent,
     reduce(mx = 0, x IN candidates | CASE WHEN x.listening > mx THEN x.listening ELSE mx END) AS maxListening,
     reduce(mx = 0, x IN candidates | CASE WHEN x.collaborative > mx THEN x.collaborative ELSE mx END) AS maxCollaborative
WITH c,
     CASE WHEN maxContent = 0 THEN 0.0 ELSE toFloat(c.content) / maxContent END AS contentNormalized,
     CASE WHEN maxListening = 0 THEN 0.0 ELSE toFloat(c.listening) / maxListening END AS listeningNormalized,
     CASE WHEN maxCollaborative = 0 THEN 0.0 ELSE toFloat(c.collaborative) / maxCollaborative END AS collaborativeNormalized
WITH c, contentNormalized, listeningNormalized, collaborativeNormalized,
     0.40 * contentNormalized + 0.30 * listeningNormalized + 0.30 * collaborativeNormalized AS hybridScore
WHERE hybridScore > 0
RETURN c.song.title AS recommendedSong,
       c.genre AS genreScore,
       c.mood AS moodScore,
       c.weightedGenre AS weightedGenreScore,
       c.weightedMood AS weightedMoodScore,
       c.collaborative AS collaborativeScore,
       round(contentNormalized, 3) AS contentNormalized,
       round(listeningNormalized, 3) AS listeningNormalized,
       round(collaborativeNormalized, 3) AS collaborativeNormalized,
       round(hybridScore, 3) AS hybridScore
ORDER BY hybridScore DESC, recommendedSong ASC
LIMIT 10;
