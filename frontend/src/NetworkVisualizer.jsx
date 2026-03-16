import React, { useState } from "react";
import { Graph } from "react-d3-graph";

export default function NetworkVisualizer() {
  const [grafikData, setGrafikData] = useState({ nodes: [], links: [] });
  const [teksInput, setTeksInput] = useState("");
  const [fileInput, setFileInput] = useState(null);
  const [loading, setLoading] = useState(false);

  // Konfigurasi Graf yang lebih estetik (Warna Neon)
  // Konfigurasi Graf yang lebih estetik dan terkendali
  const config = {
    automaticRearrangeAfterDropNode: true,
    panAndZoom: true, // 🌟 KUNCI PENTING: Kanvas sekarang bisa digeser & di-zoom!
    width: 800, // Disesuaikan agar pas di dalam kotak
    height: 500,
    nodeHighlightBehavior: true,
    node: {
      color: "#00f2fe",
      size: 500,
      highlightStrokeColor: "#4facfe",
      fontSize: 14,
      fontColor: "#ffffff",
      fontWeight: "bold",
    },
    link: {
      highlightColor: "#ffffff",
      color: "rgba(255, 255, 255, 0.3)",
      strokeWidth: 1.5,
    },
    d3: {
      gravity: -150, // Gaya tolak dikurangi agar tidak terlempar ke ujung
      linkLength: 120,
    },
  };

  const handleAnalisisTeks = () => {
    if (!teksInput.trim()) return alert("Teks tidak boleh kosong!");
    setLoading(true);
    setGrafikData({ nodes: [], links: [] });

    fetch("http://localhost:8000/analisis-cerita", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ teks: teksInput }),
    })
      .then((res) => res.json())
      .then((data) => {
        setGrafikData(data);
        setLoading(false);
      })
      .catch((err) => {
        console.error(err);
        setLoading(false);
      });
  };

  const handleUploadFile = () => {
    if (!fileInput) return alert("Pilih file dokumen terlebih dahulu!");
    setLoading(true);
    setGrafikData({ nodes: [], links: [] });

    const formData = new FormData();
    formData.append("file", fileInput);

    fetch("http://localhost:8000/upload-cerita", {
      method: "POST",
      body: formData,
    })
      .then((res) => res.json())
      .then((data) => {
        if (data.error) alert(data.error);
        else setGrafikData(data);
        setLoading(false);
      })
      .catch((err) => {
        console.error(err);
        setLoading(false);
      });
  };

  return (
    <>
      {/* CSS Injection untuk Hover & Animasi (Glassmorphism) */}
      <style>{`
        body {
          margin: 0;
          background: linear-gradient(135deg, #0f2027 0%, #203a43 50%, #2c5364 100%);
          background-attachment: fixed;
          color: white;
          font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        }
        .glass-card {
          background: rgba(255, 255, 255, 0.05);
          backdrop-filter: blur(12px);
          -webkit-backdrop-filter: blur(12px);
          border: 1px solid rgba(255, 255, 255, 0.1);
          border-radius: 16px;
          box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.3);
          padding: 24px;
        }
        .btn {
          padding: 12px 24px;
          border-radius: 8px;
          border: none;
          font-weight: bold;
          font-size: 14px;
          cursor: pointer;
          transition: all 0.3s ease;
          display: flex;
          align-items: center;
          justify-content: center;
          gap: 8px;
        }
        .btn-blue {
          background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
          color: #000;
        }
        .btn-blue:hover {
          transform: translateY(-2px);
          box-shadow: 0 5px 15px rgba(0, 242, 254, 0.4);
        }
        .btn-orange {
          background: linear-gradient(135deg, #f6d365 0%, #fda085 100%);
          color: #000;
        }
        .btn-orange:hover {
          transform: translateY(-2px);
          box-shadow: 0 5px 15px rgba(253, 160, 133, 0.4);
        }
        .custom-textarea {
          width: 100%;
          box-sizing: border-box;
          background: rgba(0, 0, 0, 0.2);
          border: 1px solid rgba(255, 255, 255, 0.2);
          color: white;
          border-radius: 8px;
          padding: 12px;
          font-size: 14px;
          resize: vertical;
          outline: none;
          transition: border 0.3s;
        }
        .custom-textarea:focus {
          border-color: #00f2fe;
        }
        .custom-file-input::file-selector-button {
          background: rgba(255, 255, 255, 0.1);
          border: 1px solid rgba(255, 255, 255, 0.2);
          color: white;
          padding: 8px 16px;
          border-radius: 6px;
          cursor: pointer;
          transition: all 0.3s;
          margin-right: 15px;
        }
        .custom-file-input::file-selector-button:hover {
          background: rgba(255, 255, 255, 0.2);
        }
        .pulse-text {
          animation: pulse 1.5s infinite;
        }
        @keyframes pulse {
          0% { opacity: 0.6; }
          50% { opacity: 1; text-shadow: 0 0 10px #00f2fe; }
          100% { opacity: 0.6; }
        }
      `}</style>

      <div
        style={{
          minHeight: "100vh",
          padding: "40px 20px",
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
        }}
      >
        {/* Header */}
        <div style={{ textAlign: "center", marginBottom: "30px" }}>
          <h1
            style={{
              fontSize: "2.5rem",
              margin: "0 0 10px 0",
              letterSpacing: "1px",
              textShadow: "0 2px 10px rgba(0,0,0,0.5)",
            }}
          >
            ✨ NLP Character Network
          </h1>
          <p style={{ color: "#a0aec0", margin: 0, fontSize: "16px" }}>
            Ekstraksi Otomatis Jejaring Tokoh menggunakan AI BERT
          </p>
        </div>

        {/* Kontainer Utama: Split 2 Kolom atau Tumpuk */}
        <div
          style={{
            display: "flex",
            flexWrap: "wrap",
            gap: "24px",
            justifyContent: "center",
            width: "100%",
            maxWidth: "1200px",
          }}
        >
          {/* Panel Kiri: Kontrol & Input */}
          <div
            className="glass-card"
            style={{
              flex: "1 1 350px",
              maxWidth: "400px",
              display: "flex",
              flexDirection: "column",
              gap: "24px",
            }}
          >
            {/* Opsi 1 */}
            <div>
              <h3
                style={{
                  marginTop: 0,
                  color: "#e2e8f0",
                  fontSize: "16px",
                  display: "flex",
                  alignItems: "center",
                  gap: "8px",
                }}
              >
                📝 Opsi 1: Teks Manual
              </h3>
              <textarea
                className="custom-textarea"
                rows="5"
                placeholder="Paste paragraf cerita di sini..."
                value={teksInput}
                onChange={(e) => setTeksInput(e.target.value)}
              />
              <button
                className="btn btn-blue"
                onClick={handleAnalisisTeks}
                style={{ width: "100%", marginTop: "12px" }}
              >
                Analisis Teks
              </button>
            </div>

            <div
              style={{
                height: "1px",
                background: "rgba(255,255,255,0.1)",
                width: "100%",
              }}
            ></div>

            {/* Opsi 2 */}
            <div>
              <h3
                style={{
                  marginTop: 0,
                  color: "#e2e8f0",
                  fontSize: "16px",
                  display: "flex",
                  alignItems: "center",
                  gap: "8px",
                }}
              >
                📄 Opsi 2: Upload Dokumen
              </h3>
              <p
                style={{
                  fontSize: "12px",
                  color: "#a0aec0",
                  marginTop: "-5px",
                  marginBottom: "12px",
                }}
              >
                Support: .docx, .pdf
              </p>
              <input
                type="file"
                accept=".pdf,.docx"
                className="custom-file-input"
                onChange={(e) => setFileInput(e.target.files[0])}
              />
              <button
                className="btn btn-orange"
                onClick={handleUploadFile}
                style={{ width: "100%", marginTop: "16px" }}
              >
                🚀 Ekstrak & Analisis File
              </button>
            </div>
          </div>

          {/* Panel Kanan: Layar Visualisasi */}
          <div
            className="glass-card"
            style={{
              flex: "2 1 700px",
              minHeight: "500px",
              display: "flex",
              justifyContent: "center",
              alignItems: "center",
              position: "relative",
              overflow: "hidden",
            }}
          >
            {loading ? (
              <div style={{ textAlign: "center" }}>
                <h2
                  className="pulse-text"
                  style={{ color: "#00f2fe", margin: 0 }}
                >
                  🧠 AI Sedang Membaca...
                </h2>
                <p style={{ color: "#a0aec0", marginTop: "10px" }}>
                  Mengekstrak entitas dan menghitung matriks interaksi.
                </p>
              </div>
            ) : grafikData.nodes && grafikData.nodes.length > 0 ? (
              <div
                style={{
                  width: "100%",
                  height: "100%",
                  background: "rgba(0,0,0,0.2)",
                  borderRadius: "8px",
                }}
              >
                <Graph
                  id="grafik-novel-premium"
                  data={grafikData}
                  config={config}
                />
              </div>
            ) : (
              <div style={{ textAlign: "center", opacity: 0.5 }}>
                <div style={{ fontSize: "50px", marginBottom: "10px" }}>🕸️</div>
                <p>Belum ada data jaringan yang terbentuk.</p>
                <p style={{ fontSize: "12px" }}>
                  Pilih opsi di panel kiri untuk memulai.
                </p>
              </div>
            )}
          </div>
        </div>
      </div>
    </>
  );
}
