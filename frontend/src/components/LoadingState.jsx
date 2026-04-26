import { useEffect, useMemo, useState } from "react";

function LoadingState() {
  const messages = useMemo(
    () => [
      "Parsing job description...",
      "Searching candidate database...",
      "Matching top candidates...",
      "Simulating conversations...",
      "Scoring candidate interest...",
      "Ranking final shortlist..."
    ],
    []
  );

  const [stepIndex, setStepIndex] = useState(0);

  useEffect(() => {
    const timer = setInterval(() => {
      setStepIndex((current) => (current + 1) % messages.length);
    }, 2000);
    return () => clearInterval(timer);
  }, [messages]);

  return (
    <section className="loading-state" aria-live="polite">
      <div className="spinner" />
      <p className="loading-text">{messages[stepIndex]}</p>
    </section>
  );
}

export default LoadingState;
