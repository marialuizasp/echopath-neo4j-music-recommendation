// EchoPath | Recommendation explanations (read-only)
// For U003 (Clara). Returns the evidence behind candidate songs.
// This query does not change the Hybrid v3 ranking or weights.
MATCH (target:User {userId: 'U003'})
MATCH (candidate:Song)
WHERE NOT EXISTS {
  MATCH (target)-[:LIKES|LISTENED_TO]->(candidate)
}
CALL (target, candidate) {
  OPTIONAL MATCH (target)-[:LIKES]->(:Song)-[:HAS_GENRE]->(g:Genre)<-[:HAS_GENRE]-(candidate)
  RETURN [name IN collect(DISTINCT g.name) WHERE name IS NOT NULL] AS sharedGenres
}
CALL (target, candidate) {
  OPTIONAL MATCH (target)-[:LIKES]->(:Song)-[:HAS_MOOD]->(m:Mood)<-[:HAS_MOOD]-(candidate)
  RETURN [name IN collect(DISTINCT m.name) WHERE name IS NOT NULL] AS sharedMoods
}
CALL (target, candidate) {
  OPTIONAL MATCH (target)-[:LIKES]->(shared:Song)<-[:LIKES]-(other:User)-[:LIKES]->(candidate)
  WHERE other <> target
  WITH other, count(DISTINCT shared) AS commonLikes
  WHERE other IS NOT NULL AND commonLikes > 0
  RETURN collect({name: other.name, sharedLikes: commonLikes}) AS recommendedBy
}
RETURN candidate.title AS recommendedSong,
       sharedGenres,
       sharedMoods,
       recommendedBy,
       size(sharedGenres) AS genreScore,
       size(sharedMoods) AS moodScore,
       reduce(total = 0, person IN recommendedBy | total + person.sharedLikes) AS collaborativeScore
ORDER BY genreScore + moodScore + collaborativeScore DESC, recommendedSong ASC
LIMIT 15;
