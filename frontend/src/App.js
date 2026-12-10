
import React, { useState, useEffect } from "react";
import {
  FaDna, FaHome, FaFlask, FaHistory,
  FaFileAlt, FaUser, FaSignOutAlt,
  FaBell, FaUpload, FaDownload, FaTrash,
  FaBars, FaTimes
} from "react-icons/fa";

import {
  BarChart, Bar, XAxis, YAxis,
  CartesianGrid, Tooltip, ResponsiveContainer
} from "recharts";

import Auth from "./Auth";
import API from "./api";
import "./App.css";

const metrics = [
  ["reads", "Total Reads", ""],
  ["total_bases", "Total Bases", ""],
  ["gc_content", "GC Content", "%"],
  ["quality_score", "Mean Phred Score", ""],
  ["ambiguous_bases", "Ambiguous Bases", ""],
  ["average_read_length", "Average Read Length", " bp"],
  ["q20", "Q20 Bases", "%"],
  ["q30", "Q30 Bases", "%"]
];

function App() {
  const [user, setUser] = useState(null);
  const [checking, setChecking] = useState(true);
  const [page, setPage] = useState("Dashboard");
  const [file, setFile] = useState(null);
  const [results, setResults] = useState(null);
  const [history, setHistory] = useState([]);
  const [search, setSearch] = useState("");
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState("");
  const [notifications, setNotifications] = useState([]);
  const [showNotifications, setShowNotifications] = useState(false);
  const [menuOpen, setMenuOpen] = useState(false);
  const [name, setName] = useState("");

  useEffect(() => {
    if (!localStorage.getItem("token")) {
      setChecking(false);
      return;
    }

    API.get("/profile")
      .then((res) => {
        setUser(res.data);
        setName(res.data.name);
      })
      .catch((error) => {
        if ([401, 422].includes(error.response?.status)) {
          localStorage.removeItem("token");
        }
      })
      .finally(() => setChecking(false));
  }, []);

  useEffect(() => {
    if (!user) return;

    let active = true;

    API.get("/history")
      .then((res) => {
        if (active) setHistory(res.data);
      })
      .catch(() => {
        if (active) setMessage("Unable to load analysis history.");
      });

    return () => { active = false; };
  }, [user]);

  const handleLogin = (data) => {
    setUser(data);
    setName(data.name);
    setPage("Dashboard");
    setMessage("");
  };

  const logout = () => {
    localStorage.removeItem("token");
    setUser(null);
    setResults(null);
    setHistory([]);
    setFile(null);
    setNotifications([]);
    setShowNotifications(false);
    setMenuOpen(false);
    setSearch("");
    setMessage("");
    setPage("Dashboard");
  };

  const navigate = (destination) => {
    setPage(destination);
    setMenuOpen(false);
    setMessage("");
  };

  const notify = (text) => {
    setNotifications((previous) => [
      { text, time: new Date().toLocaleString() },
      ...previous
    ]);
  };

  const analyze = async () => {
    if (!file) {
      setMessage("Please select a FASTQ file.");
      return;
    }

    if (!/\.(fastq|fq)(\.gz)?$/i.test(file.name)) {
      setMessage("Please upload a valid FASTQ file.");
      return;
    }

    setLoading(true);
    setMessage("");
    setResults(null);

    const formData = new FormData();
    formData.append("file", file);

    try {
      const res = await API.post("/upload", formData);
      setResults(res.data);
      setMessage("Analysis completed successfully!");
      notify(`Analysis completed: ${file.name}`);

      try {
        const records = await API.get("/history");
        setHistory(records.data);
      } catch {
        setMessage("Analysis saved, but history could not refresh.");
      }
    } catch (error) {
      setMessage(
        error.response?.data?.message ||
        "Analysis failed. Please try again."
      );
    } finally {
      setLoading(false);
    }
  };

  const deleteRecord = async (id) => {
    if (!window.confirm("Delete this analysis?")) return;

    try {
      await API.delete(`/history/${id}`);
      setHistory((previous) =>
        previous.filter((record) => record.id !== id)
      );

      if (results?.analysis_id === id || results?.id === id) {
        setResults(null);
      }

      notify("Analysis record deleted.");
      setMessage("Analysis deleted successfully.");
    } catch {
      setMessage("Unable to delete analysis.");
    }
  };

  const downloadReport = (record) => {
    const content = [
      "GENESCOPE PIPELINE - ANALYSIS REPORT",
      "===================================",
      `Filename: ${record.filename}`,
      `Report generated: ${new Date().toLocaleString()}`,
      "",
      ...metrics.map(([key, label, unit]) =>
        `${label}: ${record[key] ?? 0}${unit}`
      ),
      "",
      "Note: Ambiguous bases are not confirmed genetic variants."
    ].join("\n");

    const blob = new Blob([content], {
      type: "text/plain;charset=utf-8"
    });

    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `${record.filename}_report.txt`;
    link.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);

    notify("Analysis report generated.");
  };

  const updateProfile = async (e) => {
    e.preventDefault();

    try {
      const res = await API.put("/profile", { name });
      setUser((previous) => ({
        ...previous,
        name: res.data.name
      }));
      setMessage("Profile updated successfully.");
      notify("Profile updated.");
    } catch (error) {
      setMessage(
        error.response?.data?.message ||
        "Unable to update profile."
      );
    }
  };

  const filteredHistory = history.filter((record) =>
    record.filename.toLowerCase().includes(search.toLowerCase())
  );

  const navigation = [
    ["Dashboard", FaHome],
    ["Analysis", FaFlask],
    ["History", FaHistory],
    ["Reports", FaFileAlt],
    ["Profile", FaUser]
  ];

  const renderResults = (record) => (
    <>
      <h2>Analysis Results</h2>
      <p>{record.filename}</p>

      <div className="gs-metrics">
        {metrics.map(([key, label, unit]) => (
          <div className="gs-metric" key={key}>
            <span>{label}</span>
            <h2>{record[key] ?? 0}{unit}</h2>
          </div>
        ))}
      </div>

      <div className="gs-panel">
        <h3>Sequence Quality Overview (%)</h3>

        <ResponsiveContainer width="100%" height={260}>
          <BarChart data={[
            { name: "GC", value: record.gc_content },
            { name: "Q20", value: record.q20 },
            { name: "Q30", value: record.q30 }
          ]}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="name" />
            <YAxis domain={[0, 100]} />
            <Tooltip />
            <Bar dataKey="value" fill="#6366f1"
              radius={[8, 8, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>

        <button className="gs-primary"
          onClick={() => downloadReport(record)}>
          <FaDownload /> Download Report
        </button>
      </div>
    </>
  );

  if (checking) {
    return <div className="gs-loading">Loading GeneScope...</div>;
  }

  if (!user) {
    return <Auth onLogin={handleLogin} />;
  }

  return (
    <div className="gs-app">
      <aside className={`gs-sidebar ${menuOpen ? "open" : ""}`}>
        <div className="gs-brand">
          <FaDna /> GeneScope
        </div>

        <p className="gs-version">PIPELINE 2.0</p>

        <nav>
          {navigation.map(([label, Icon]) => (
            <button
              key={label}
              className={page === label ? "active" : ""}
              onClick={() => navigate(label)}
            >
              <Icon /> {label}
            </button>
          ))}
        </nav>

        <button className="gs-logout"
          onClick={logout} disabled={loading}>
          <FaSignOutAlt /> Logout
        </button>
      </aside>

      <main className="gs-main">
        <header className="gs-header">
          <button className="gs-menu"
            onClick={() => setMenuOpen(!menuOpen)}>
            {menuOpen ? <FaTimes /> : <FaBars />}
          </button>

          <h2>{page}</h2>

          <div className="gs-header-right">
            <button className="gs-bell"
              onClick={() =>
                setShowNotifications(!showNotifications)
              }>
              <FaBell /> {notifications.length}
            </button>

            <span>{user.name}</span>
          </div>
        </header>

        {showNotifications && (
          <div className="gs-panel">
            <h3>Notifications</h3>

            {notifications.length === 0 &&
              <p>No notifications yet.</p>}

            {notifications.map((item, index) => (
              <div className="gs-notification" key={index}>
                <strong>{item.text}</strong>
                <p>{item.time}</p>
              </div>
            ))}

            <button className="gs-secondary"
              onClick={() => setNotifications([])}>
              Clear Notifications
            </button>
          </div>
        )}

        {message && (
          <div className="gs-message" role="status">
            {message}
          </div>
        )}

        {page === "Dashboard" && (
          <>
            <section className="gs-hero">
              <h1>Welcome, {user.name}!</h1>
              <p>Explore your genomic data with GeneScope.</p>

              <button className="gs-primary"
                onClick={() => navigate("Analysis")}>
                <FaFlask /> Start New Analysis
              </button>
            </section>

            <div className="gs-metrics">
              <div className="gs-metric">
                <span>Total Analyses</span>
                <h2>{history.length}</h2>
              </div>

              <div className="gs-metric">
                <span>Total Reads Processed</span>
                <h2>{history.reduce(
                  (sum, record) => sum + record.reads, 0
                )}</h2>
              </div>

              <div className="gs-metric">
                <span>Total Bases Processed</span>
                <h2>{history.reduce(
                  (sum, record) => sum + record.total_bases, 0
                )}</h2>
              </div>
            </div>

            <div className="gs-panel">
              <h3>Recent Analyses</h3>

              {history.length === 0 &&
                <p>No analyses yet. Upload your first FASTQ file!</p>}

              {history.slice(0, 5).map((record) => (
                <div className="gs-record" key={record.id}>
                  <strong>{record.filename}</strong>
                  <span>{record.reads} reads</span>
                  <button className="gs-secondary"
                    onClick={() => {
                      setResults(record);
                      navigate("Analysis");
                    }}>
                    View
                  </button>
                </div>
              ))}
            </div>
          </>
        )}

        {page === "Analysis" && (
          <>
            <div className="gs-panel gs-upload">
              <FaUpload className="gs-upload-icon" />
              <h2>Upload Genomic Sequence</h2>
              <p>Supported formats: FASTQ, FQ and GZIP</p>

              <input
                type="file"
                accept=".fastq,.fq,.gz"
                disabled={loading}
                onChange={(e) =>
                  setFile(e.target.files[0] || null)
                }
              />

              {file && <p>{file.name}</p>}

              <button className="gs-primary"
                onClick={analyze} disabled={loading}>
                {loading ? "Analyzing..." : "Run Analysis"}
              </button>
            </div>

            {results && renderResults(results)}
          </>
        )}

        {["History", "Reports"].includes(page) && (
          <div className="gs-panel">
            <h2>{page === "History"
              ? "Analysis History"
              : "Analysis Reports"}</h2>

            <input className="gs-input"
              placeholder="Search by filename..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />

            {filteredHistory.length === 0 &&
              <p>No matching records found.</p>}

            {filteredHistory.map((record) => (
              <div className="gs-record" key={record.id}>
                <div>
                  <strong>{record.filename}</strong>
                  <p>{record.reads} reads | GC: {record.gc_content}%</p>
                  <small>{record.created_at}</small>
                </div>

                <div className="gs-actions">
                  <button className="gs-secondary"
                    onClick={() => {
                      setResults(record);
                      navigate("Analysis");
                    }}>
                    View
                  </button>

                  <button className="gs-secondary"
                    onClick={() => downloadReport(record)}>
                    <FaDownload /> Report
                  </button>

                  {page === "History" && (
                    <button className="gs-danger"
                      onClick={() => deleteRecord(record.id)}>
                      <FaTrash />
                    </button>
                  )}
                </div>
              </div>
            ))}
          </div>
        )}

        {page === "Profile" && (
          <div className="gs-panel">
            <h2>My Profile</h2>

            <form className="gs-profile"
              onSubmit={updateProfile}>

              <label>Full Name</label>
              <input className="gs-input"
                value={name}
                maxLength={100}
                onChange={(e) => setName(e.target.value)}
                required
              />

              <label>Email Address</label>
              <input className="gs-input"
                value={user.email} disabled />

              <button className="gs-primary" type="submit">
                Save Changes
              </button>
            </form>
          </div>
        )}

        <footer className="gs-footer">
          GeneScope Pipeline 2.0 | Genomic Intelligence
        </footer>
      </main>
    </div>
  );
}

export default App;
