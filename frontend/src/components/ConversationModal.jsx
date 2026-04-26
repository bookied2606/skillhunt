function ConversationModal({ candidate, onClose }) {
  const conversation = Array.isArray(candidate?.conversation)
    ? candidate.conversation
    : [];

  const handleOverlayClick = (event) => {
    if (event.target.classList.contains("modal-overlay")) {
      onClose();
    }
  };

  return (
    <div className="modal-overlay" onClick={handleOverlayClick}>
      <div className="conversation-modal">
        <button type="button" className="modal-close" onClick={onClose}>
          X
        </button>

        <div className="modal-header">
          <h3>{candidate?.name || "Candidate"}</h3>
          <p>
            {(candidate?.current_role || "N/A") +
              " - Simulated Outreach Conversation"}
          </p>
        </div>

        <div className="conversation-list">
          {conversation.map((message, index) => {
            const sender = message?.sender || "Unknown";
            const text = message?.message || "";
            const isRecruiter = sender.toLowerCase().includes("recruiter");
            return (
              <div
                key={`${sender}-${index}`}
                className={`message-row ${isRecruiter ? "left" : "right"}`}
              >
                <p className="message-sender">{sender}</p>
                <div className={`message-bubble ${isRecruiter ? "recruiter" : "candidate"}`}>
                  {text}
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}

export default ConversationModal;
