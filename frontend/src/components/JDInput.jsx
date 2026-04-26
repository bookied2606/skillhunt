import { useState } from "react";

function JDInput({ onSubmit, isLoading }) {
  const [jdText, setJdText] = useState("");

  const handleSubmit = (event) => {
    event.preventDefault();
    if (!jdText.trim() || isLoading) {
      return;
    }
    onSubmit(jdText.trim());
  };

  return (
    <section className="jd-input-section">
      <form onSubmit={handleSubmit} className="jd-form">
        <label className="jd-label" htmlFor="jd-textarea">
          Job Description
        </label>
        <textarea
          id="jd-textarea"
          value={jdText}
          onChange={(event) => setJdText(event.target.value)}
          placeholder={
            "Paste your Job Description here...\n\nExample: We are hiring a Data Analyst with 3+ years experience in Python, SQL, and Power BI. Location: Hyderabad. Salary: 10-15 LPA."
          }
          disabled={isLoading}
        />

        <p className="char-count">{jdText.length} characters</p>

        <div className="jd-action-row">
          <div className="jd-action-box">
            <button type="submit" disabled={isLoading || !jdText.trim()}>
              {isLoading ? "Finding Candidates..." : "Find Best Candidates \u2192"}
            </button>
            <p className="jd-helper-text">Typically takes 30-60 seconds</p>
          </div>
        </div>
      </form>
    </section>
  );
}

export default JDInput;
