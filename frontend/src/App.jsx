import { useEffect, useState } from "react";
import Timeline from "./Timeline";

const API = "http://127.0.0.1:8000";

function riskColor(level) {
  if (level === "high") return "red";
  if (level === "medium") return "orange";
  return "green";
}

export default function App() {
  const [findings, setFindings] = useState([]);

  const loadFindings = () => {
    fetch(`${API}/findings`)
      .then(res => res.json())
      .then(setFindings)
      .catch(err => console.error(err));
  };

  const validate = (id) => {
    fetch(`${API}/findings/${id}/validate`, { method: "POST" })
      .then(loadFindings);
  };

  useEffect(() => {
    loadFindings();
  }, []);

  return (
    <div style={{ padding: 20, fontFamily: "Arial" }}>
      <h1>LDI – Human Validation</h1>

      <p><strong>Findings loaded:</strong> {findings.length}</p>

      {findings.length === 0 && (
        <p style={{ color: "red" }}>
          No findings received from backend
        </p>
      )}

      {findings.map(f => (
        <div
          key={f.id}
          style={{
            border: "1px solid #ccc",
            padding: 12,
            marginBottom: 10
          }}
        >
          <strong>{f.action_type}</strong><br />
          Deadline: {f.deadline_type} ({f.deadline_value})<br />

          LLM risk: <span style={{ color: riskColor(f.llm_risk) }}>{f.llm_risk}</span><br />
          Rule risk: <span style={{ color: riskColor(f.rule_risk) }}>{f.rule_risk}</span><br />
          <strong>
            Final risk: <span style={{ color: riskColor(f.final_risk) }}>{f.final_risk}</span>
          </strong><br />

          Status: {f.validated ? "✅ Validated" : "❌ Not validated"}<br />

          {!f.validated && (
            <button onClick={() => validate(f.id)}>
              Validate
            </button>
          )}
        </div>
      ))}

      <hr />

      {/* 👇 AQUÍ ESTÁ LA AGENDA */}
      <Timeline />
    </div>
  );
}
