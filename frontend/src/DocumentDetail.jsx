import { useEffect, useRef, useState } from "react";

const API = "http://127.0.0.1:8000";

export default function DocumentDetail({
  documentId,
  selectedFindingId,
  onBack,
  onPrev,
  onNext
}) {
  const [doc, setDoc] = useState(null);
  const refs = useRef({});

  // 1️⃣ Cargar documento
  useEffect(() => {
    fetch(`${API}/documents/${documentId}`)
      .then(res => res.json())
      .then(setDoc);
  }, [documentId]);

  // 2️⃣ Scroll automático al finding seleccionado
  useEffect(() => {
    if (selectedFindingId && refs.current[selectedFindingId]) {
      refs.current[selectedFindingId].scrollIntoView({
        behavior: "smooth",
        block: "center"
      });
    }
  }, [doc, selectedFindingId]);

  if (!doc) {
    return <p style={{ padding: 20 }}>Loading document…</p>;
  }

  return (
    <div style={{ padding: 20 }}>
      {/* 🔙 navegación */}
      <button
        onClick={onBack}
        style={{
          marginBottom: 12,
          background: "#333",
          color: "#fff",
          border: "none",
          padding: "6px 10px",
          borderRadius: 4,
          cursor: "pointer"
        }}
      >
        ⬅ Volver al timeline
      </button>

      <div style={{ display: "flex", gap: 8, marginBottom: 12 }}>
        <button
          onClick={onPrev}
          style={{
            background: "#333",
            color: "#fff",
            border: "none",
            padding: "6px 10px",
            borderRadius: 4,
            cursor: "pointer"
          }}
        >
          ⬅ Anterior
        </button>

        <button
          onClick={onNext}
          style={{
            background: "#333",
            color: "#fff",
            border: "none",
            padding: "6px 10px",
            borderRadius: 4,
            cursor: "pointer"
          }}
        >
          Siguiente ➡
        </button>
      </div>

      {/* 📄 metadata */}
      <h2>📄 Documento #{doc.id}</h2>

      <div style={{ fontSize: 13, opacity: 0.75, marginBottom: 16 }}>
        Source: <strong>{doc.source}</strong><br />
        Filename: {doc.filename || "—"}
      </div>

      {/* 🧾 findings */}
      <h3>Findings</h3>

      {doc.findings.length === 0 && (
        <p>No findings for this document</p>
      )}

      {doc.findings.map(f => {
        const isActive = f.id === selectedFindingId;

        return (
          <div
            key={f.id}
            ref={el => (refs.current[f.id] = el)}
            style={{
              borderLeft: `4px solid ${isActive ? "#90caf9" : "#555"}`,
              padding: 10,
              marginBottom: 8,
              background: isActive ? "#263238" : "#1e1e1e",
              color: "#fff",
              borderRadius: 4,
              boxShadow: isActive ? "0 0 0 1px #90caf9 inset" : "none"
            }}
          >
            <strong>{f.action}</strong><br />
            Due date: {f.due_date || "—"}<br />
            Risk: <strong>{f.final_risk}</strong><br />
            Status: {f.validated ? "✅ Validated" : "⏳ Pending"}{" "}
            {f.notified && "📧"}
          </div>
        );
      })}

      {/* 📎 VISOR PDF (DENTRO del componente) */}
      {doc.source === "pdf" && (
        <div style={{ marginTop: 16 }}>
          <iframe
            src={`${API}/documents/${doc.id}/file`}
            title="PDF Viewer"
            style={{
              width: "100%",
              height: "70vh",
              border: "1px solid #333",
              borderRadius: "4px"
            }}
          />
        </div>
      )}
    </div>
  );
}
