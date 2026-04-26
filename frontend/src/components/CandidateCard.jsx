function getScoreColor(score) {
  if (score >= 70) {
    return "#22c55e";
  }
  if (score >= 40) {
    return "#eab308";
  }
  return "#ef4444";
}

function ScoreCircle({ score, label }) {
  const borderColor = getScoreColor(score);
  return (
    <div className="score-circle-group">
      <div className="score-circle" style={{ borderColor }}>
        <span>{score}</span>
      </div>
      <p>{label}</p>
    </div>
  );
}

function CandidateCard({ candidate, rank, onViewConversation }) {
  const skills = Array.isArray(candidate.skills) ? candidate.skills : [];
  const matchScore = Number(candidate.match_score ?? 0);
  const interestScore = Number(candidate.interest_score ?? 0);
  const combinedScore = Number(candidate.combined_score ?? 0);

  return (
    <article className="candidate-card">
      <div className="candidate-main">
        <div className="candidate-left">
          <div className="candidate-heading">
            <div className="rank-badge">#{rank}</div>
            <div>
              <h3>{candidate.name || "Unknown Candidate"}</h3>
              <p className="candidate-role">
                {candidate.current_role || "N/A"} @{" "}
                {candidate.current_company || "N/A"}
              </p>
            </div>
          </div>

          <div className="candidate-info">
            <p>
              <span aria-hidden="true">📍</span> {candidate.location || "N/A"}
            </p>
            <p>Experience: {candidate.experience_years ?? 0} years</p>
          </div>

          <div className="skills-row">
            {skills.map((skill) => (
              <span key={skill} className="skill-pill">
                {skill}
              </span>
            ))}
          </div>
        </div>

        <div className="candidate-right">
          <ScoreCircle score={matchScore} label="Match" />
          <ScoreCircle score={interestScore} label="Interest" />
          <ScoreCircle score={combinedScore} label="Combined" />
        </div>
      </div>

      <p className="match-reason">
        {candidate.match_reasons || "No match explanation available."}
      </p>
      <div className="candidate-footer">
        <button
          type="button"
          className="conversation-button"
          onClick={() => onViewConversation(candidate)}
        >
          View Conversation \u2192
        </button>
        <p className="interest-reason">
          {candidate.interest_reason || "No interest explanation available."}
        </p>
      </div>
    </article>
  );
}

export default CandidateCard;
