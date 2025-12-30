import { useEffect, useState, useRef } from "react";
import DocumentDetail from "./DocumentDetail";

const API = "http://127.0.0.1:8000";

/* ---------- helpers ---------- */

function riskTextColor(risk) {
  if (risk === "high") return "#e53935";
  if (risk === "medium") return "#fb8c00";
  return "#4caf50";
}

function daysBetween(today, dueDate) {
  const t = new Date(today);
  const d = new Date(dueDate);
  t.setHours(0, 0, 0, 0);
  d.setHours(0, 0, 0, 0);
  return Math.round((d - t) / (1000 * 60 * 60 * 24));
}

function daysLeftLabel(dueDate) {
  const diff = daysBetween(new Date(), dueDate);
  if (diff < 0) return { text: "PLAZO VENCIDO", color: "#b71c1c" };
  if (diff === 0) return { text: "VENCE HOY", color: "#e53935" };
  if (diff === 1) return { text: "VENCE MAÑANA", color: "#fb8c00" };
  if (diff <= 7) return { text: `EN ${diff} DÍAS`, color: "#fdd835" };
  return { text: `EN ${diff} DÍAS`, color: "#4caf50" };
}

function bucketForDate(dueDate) {
  const diff = daysBetween(new Date(), dueDate);
  if (diff === 0) return "TODAY";
  if (diff === 1) return "TOMORROW";
  if (diff <= 7) return "WEEK";
  return null;
}


/* ---------- component ---------- */

export default function Timeline() {
  const [timeline, setTimeline] = useState([]);
  const [filter, setFilter] = useState(
    () => localStorage.getItem("timeline_filter") || "ALL"
  );
  const [open, setOpen] = useState(
    () =>
      JSON.parse(localStorage.getItem("timeline_open")) || {
        TODAY: true,
        TOMORROW: true,
        WEEK: true
      }
  );
  const fileInputRef = useRef(null);
  const [uploading, setUploading] = useState(false);
  // 👉 ÚNICO estado de selección
  const [selection, setSelection] = useState(null);
  // { documentId, findingId }

  useEffect(() => {
    localStorage.setItem("timeline_filter", filter);
  }, [filter]);

  useEffect(() => {
    localStorage.setItem("timeline_open", JSON.stringify(open));
  }, [open]);

  useEffect(() => {
    fetch(`${API}/timeline`)
      .then(res => res.json())
      .then(setTimeline);
  }, []);
  
  function uploadPdf(file) {
    if (!file) return;

    const formData = new FormData();
    formData.append("file", file);

    setUploading(true);

    fetch(`${API}/analyze-pdf`, {
      method: "POST",
      body: formData
    })
      .then(res => res.json())
      .then(() => {
        // recargar timeline tras subir
        return fetch(`${API}/timeline`);
      })
      .then(res => res.json())
      .then(setTimeline)
      .finally(() => setUploading(false));
  }







  /* ---------- navegación prev / next ---------- */

  function goToFinding(offset) {
    if (!selection) return;

    const sameDocFindings = timeline.filter(
      f => f.document_id === selection.documentId
    );

    const index = sameDocFindings.findIndex(
      f => f.id === selection.findingId
    );

    const next = sameDocFindings[index + offset];
    if (!next) return;

    setSelection({
      documentId: next.document_id,
      findingId: next.id
    });
  }

  /* ---------- agrupación ---------- */

  const buckets = { TODAY: [], TOMORROW: [], WEEK: [] };

  timeline.forEach(item => {
    if (!item.due_date) return;
    const bucket = bucketForDate(item.due_date);
    if (bucket) buckets[bucket].push(item);
  });

  function allow(item) {
    

    if (filter === "ALL") return true;
    if (filter === "PENDING") return !item.validated;
    if (filter === "URGENT") {
      const diff = daysBetween(new Date(), item.due_date);
      return diff >= 0 && diff <= 7;
    }
    return true;
  }

  const sections = [
    { key: "TODAY", title: "🔴 HOY" },
    { key: "TOMORROW", title: "🟠 MAÑANA" },
    { key: "WEEK", title: "🟡 ESTA SEMANA" }
  ];

  return (
    <div style={{ display: "flex", height: "100vh" }}>
      {/* ===== LEFT ===== */}
      <div style={{ flex: "0 0 45%", padding: 16, overflowY: "auto" }}>
        <h2>📅 Legal Deadlines</h2>

        <div style={{ marginBottom: 16 }}>
          <button
            onClick={() => fileInputRef.current.click()}
            disabled={uploading}
            style={{
              padding: "6px 12px",
              background: "#2e7d32",
              color: "#fff",
              border: "none",
              borderRadius: 4,
              cursor: "pointer",
              opacity: uploading ? 0.6 : 1
            }}
          >
            {uploading ? "Subiendo PDF..." : "📄 Subir PDF"}
          </button>

          <input
            type="file"
            accept="application/pdf"
            ref={fileInputRef}
            style={{ display: "none" }}
            onChange={e => uploadPdf(e.target.files[0])}
          />
        </div>






        <div style={{ marginBottom: 16, display: "flex", gap: 8 }}>
          {["ALL", "PENDING", "URGENT"].map(f => (
            <button
              key={f}
              onClick={() => setFilter(f)}
              style={{
                padding: "6px 10px",
                background: filter === f ? "#90caf9" : "#333",
                border: "none",
                borderRadius: 4
              }}
            >
              {f}
            </button>
          ))}
        </div>

        {sections.map(section => {
          const visibleItems = buckets[section.key].filter(allow);

          return (
            <div key={section.key} style={{ marginBottom: 24 }}>
              <h3
                onClick={() =>
                  setOpen(prev => ({
                    ...prev,
                    [section.key]: !prev[section.key]
                  }))
                }
                style={{ cursor: "pointer", color: "#90caf9" }}
              >
                ▶ {section.title} ({visibleItems.length})
              </h3>

              {open[section.key] &&
                visibleItems.map(item => {
                  const isActive =
                    selection &&
                    item.document_id === selection.document_id &&
                    item.id === selection.finding_id;

                  const dueInfo = daysLeftLabel(item.due_date);

                  return (
                    <div
                      key={item.id}
                      onClick={() =>
                        setSelection({
                          documentId: item.document_id,
                          findingId: item.id
                        })
                      }
                      style={{
                        borderLeft: `4px solid ${riskTextColor(item.risk)}`,
                        padding: 10,
                        marginBottom: 8,
                        background: isActive ? "#263238" : "#1e1e1e",
                        opacity: selection && !isActive ? 0.5 : 1,
                        cursor: "pointer"
                      }}
                    >
                      <strong>{item.action}</strong>
                      <div style={{ color: dueInfo.color }}>
                        ⏳ {dueInfo.text}
                      </div>
                    </div>
                  );
                })}
            </div>
          );
        })}
      </div>

      {/* ===== RIGHT ===== */}
      <div style={{ flex: 1, padding: 16 }}>
        {selection ? (
          <DocumentDetail
            documentId={selection.documentId}
            selectedFindingId={selection.findingId}
            onBack={() => setSelection(null)}
            onPrev={() => goToFinding(-1)}
            onNext={() => goToFinding(1)}
          />
        ) : (
          <p>Selecciona un finding</p>
        )}
      </div>
    </div>
  );
}
