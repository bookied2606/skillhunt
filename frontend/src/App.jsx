import { useState } from "react";
import Header from "./components/Header";
import JDInput from "./components/JDInput";
import LoadingState from "./components/LoadingState";
import ResultsTable from "./components/ResultsTable";
import "./App.css";

const emptyStateFeatures = [
  {
    icon: "🔍",
    title: "Smart Matching",
    description:
      "AI parses your JD and scores candidates on skills, experience and location"
  },
  {
    icon: "💬",
    title: "Natural Outreach",
    description: "Simulates realistic recruiter conversations with each candidate"
  },
  {
    icon: "📊",
    title: "Ranked Shortlist",
    description: "Returns top 5 candidates scored on Match and Interest"
  }
];

function App() {
  const [candidates, setCandidates] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleSubmit = async (jdText) => {
    setIsLoading(true);
    setError(null);
    setCandidates([]);

    try {
      const response = await fetch("http://localhost:8000/analyze", {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({ job_description: jdText })
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Failed to analyze the job description.");
      }

      if (!Array.isArray(data.candidates)) {
        throw new Error("Invalid response from backend.");
      }

      setCandidates(data.candidates);
    } catch (err) {
      setError(err.message || "Unexpected error occurred.");
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="page-shell">
      <Header />
      <main className="app-container">
        <section className="hero-section">
          <h2>Find Your Perfect Candidates</h2>
          <p>
            Paste a job description and let AI scout, match, and engage top
            talent automatically
          </p>
        </section>

        <JDInput onSubmit={handleSubmit} isLoading={isLoading} />

        {isLoading ? <LoadingState /> : null}

        {error ? <div className="error-message">{error}</div> : null}

        {candidates.length > 0 ? <ResultsTable candidates={candidates} /> : null}

        {!isLoading && !error && candidates.length === 0 ? (
          <section className="empty-state">
            <div className="feature-grid">
              {emptyStateFeatures.map((feature) => (
                <article key={feature.title} className="feature-card">
                  <p className="feature-icon">{feature.icon}</p>
                  <h3>{feature.title}</h3>
                  <p>{feature.description}</p>
                </article>
              ))}
            </div>
          </section>
        ) : null}
      </main>
    </div>
  );
}

export default App;
