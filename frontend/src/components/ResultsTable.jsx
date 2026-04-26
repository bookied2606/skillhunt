import { useState } from "react";
import CandidateCard from "./CandidateCard";
import ConversationModal from "./ConversationModal";

function ResultsTable({ candidates }) {
  const [selectedCandidate, setSelectedCandidate] = useState(null);

  return (
    <section className="results-section">
      <h2 className="section-title">Top Candidates Found ({candidates.length} found)</h2>
      <div className="candidate-list">
        {candidates.map((candidate, index) => (
          <CandidateCard
            key={candidate.id || candidate.name || index}
            candidate={candidate}
            rank={index + 1}
            onViewConversation={setSelectedCandidate}
          />
        ))}
      </div>

      {selectedCandidate ? (
        <ConversationModal
          candidate={selectedCandidate}
          onClose={() => setSelectedCandidate(null)}
        />
      ) : null}
    </section>
  );
}

export default ResultsTable;
