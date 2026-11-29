
import { useEffect, useState } from "react";
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  PieChart,
  Pie,
  Cell,
  Legend
} from "recharts";
import "./App.css";

const API_URL = "https://predective-intellegience-ai-agent-1.onrender.com";

function App() {
  const [dashboard, setDashboard] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const [recommendations, setRecommendations] = useState([]);
  const [alerts, setAlerts] = useState([]);
  const [alertSummary, setAlertSummary] = useState({
    total_alerts: 0,
    critical_alerts: 0,
    warning_alerts: 0
  });
  const [anomalyRows, setAnomalyRows] = useState([]);

  // Human approval states
  const [approvals, setApprovals] = useState([]);
  const [approvalSummary, setApprovalSummary] = useState({
    total: 0,
    pending: 0,
    approved: 0,
    rejected: 0
  });
  const [approvalError, setApprovalError] = useState("");
  const [approvalComments, setApprovalComments] = useState({});
  const [reviewingId, setReviewingId] = useState(null);

  // Load approval records
  const loadApprovals = async () => {
    try {
      const response = await fetch(`${API_URL}/approvals`);

      if (!response.ok) {
        throw new Error("Unable to load approval records");
      }

      const data = await response.json();

      setApprovals(data.approvals || []);
      setApprovalSummary(
        data.summary || {
          total: 0,
          pending: 0,
          approved: 0,
          rejected: 0
        }
      );

      setApprovalError("");
    } catch (err) {
      console.error("Approval loading error:", err);
      setApprovalError(
        "Unable to load approval records. Check the backend."
      );
    }
  };

  // Load dashboard data
  useEffect(() => {
    let isMounted = true;

    const loadDashboard = async () => {
      try {
        const [
          dashboardResponse,
          recommendationResponse,
          alertResponse,
          anomalyResponse,
          approvalResponse
        ] = await Promise.all([
          fetch(`${API_URL}/dashboard`),
          fetch(`${API_URL}/recommendations`),
          fetch(`${API_URL}/alerts`),
          fetch(`${API_URL}/anomalies`),
          fetch(`${API_URL}/approvals`)
        ]);

        if (
          !dashboardResponse.ok ||
          !recommendationResponse.ok ||
          !alertResponse.ok ||
          !anomalyResponse.ok ||
          !approvalResponse.ok
        ) {
          throw new Error("One or more dashboard APIs failed");
        }

        const [
          dashboardData,
          recommendationData,
          alertData,
          anomalyData,
          approvalData
        ] = await Promise.all([
          dashboardResponse.json(),
          recommendationResponse.json(),
          alertResponse.json(),
          anomalyResponse.json(),
          approvalResponse.json()
        ]);

        if (!isMounted) return;

        setDashboard(dashboardData);

        setRecommendations(
          recommendationData.recommendations || []
        );

        setAlerts(alertData.alerts || []);

        setAlertSummary({
          total_alerts: alertData.total_alerts || 0,
          critical_alerts: alertData.critical_alerts || 0,
          warning_alerts: alertData.warning_alerts || 0
        });

        const rows = Array.isArray(anomalyData)
          ? anomalyData
          : anomalyData.anomalies || anomalyData.data || [];

        setAnomalyRows(rows);

        setApprovals(approvalData.approvals || []);

        setApprovalSummary(
          approvalData.summary || {
            total: 0,
            pending: 0,
            approved: 0,
            rejected: 0
          }
        );

        setError("");
        setApprovalError("");
      } catch (err) {
        console.error("Dashboard loading error:", err);

        if (isMounted) {
          setError(
            "Unable to connect to backend. Please check whether the backend is running and all API endpoints are available."
          );
        }
      } finally {
        if (isMounted) {
          setLoading(false);
        }
      }
    };

    loadDashboard();

    const refreshInterval = setInterval(loadDashboard, 30000);

    return () => {
      isMounted = false;
      clearInterval(refreshInterval);
    };
  }, []);

  // Approve or reject a maintenance proposal
  const handleReview = async (approvalId, approvalStatus) => {
    const comment = approvalComments[approvalId] || "";

    const actionText =
      approvalStatus === "APPROVED" ? "approve" : "reject";

    const confirmed = window.confirm(
      `Are you sure you want to ${actionText} this maintenance proposal?`
    );

    if (!confirmed) return;

    setReviewingId(approvalId);
    setApprovalError("");

    try {
      const response = await fetch(
        `${API_URL}/approvals/${approvalId}/review`,
        {
          method: "PUT",
          headers: {
            "Content-Type": "application/json"
          },
          body: JSON.stringify({
            approval_status: approvalStatus,
            reviewer: "Admin",
            review_comment: comment
          })
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail || data.message || "Review operation failed"
        );
      }

      alert(data.message || "Review completed successfully");

      await loadApprovals();

      setApprovalComments((previous) => {
        const updated = { ...previous };
        delete updated[approvalId];
        return updated;
      });
    } catch (err) {
      console.error("Approval review error:", err);
      setApprovalError(err.message);
    } finally {
      setReviewingId(null);
    }
  };

  const equipment = dashboard?.equipment || [];
  const schedule = dashboard?.schedule || [];

  const productionOrders = [
    {
      id: "ORD-001",
      line: "Line-1",
      quantity: 500,
      priority: "HIGH",
      equipment: 3,
      impact: "MEDIUM"
    },
    {
      id: "ORD-002",
      line: "Line-2",
      quantity: 300,
      priority: "MEDIUM",
      equipment: 2,
      impact: "MEDIUM"
    },
    {
      id: "ORD-003",
      line: "Line-1",
      quantity: 200,
      priority: "LOW",
      equipment: 3,
      impact: "MEDIUM"
    }
  ];

  const technicians = [
    { id: "TECH-01", skill: "CNC", status: "AVAILABLE" },
    { id: "TECH-02", skill: "Electrical", status: "AVAILABLE" },
    { id: "TECH-03", skill: "Mechanical", status: "UNAVAILABLE" },
    { id: "TECH-04", skill: "General", status: "AVAILABLE" }
  ];

  const spareParts = [
    { name: "CNC Bearing", stock: 5, required: 2 },
    { name: "Motor Belt", stock: 3, required: 2 },
    { name: "Pump Seal", stock: 1, required: 2 },
    { name: "Temperature Sensor", stock: 4, required: 1 }
  ];

  const riskChartData = equipment.map((item) => ({
    name: item.asset_id || item.id,
    risk: Number(item.risk_score || 0)
  }));

  const detectedAnomalies = anomalyRows.filter(
    (item) => Number(item.anomaly_result) === -1
  ).length;

  const normalRecords = Math.max(
    anomalyRows.length - detectedAnomalies,
    0
  );

  const anomalyChartData = [
    { name: "Normal Records", value: normalRecords },
    { name: "Anomalies", value: detectedAnomalies }
  ];

  const anomalyColors = ["#22c58b", "#f59e0b"];

  const stats = [
    {
      label: "Total Equipment",
      value: dashboard?.total_equipment ?? 0,
      icon: "⚙️"
    },
    {
      label: "Detected Anomalies",
      value: dashboard?.total_anomalies ?? 0,
      icon: "⚠️"
    },
    {
      label: "Forecast Records",
      value: dashboard?.total_forecasts ?? 0,
      icon: "📈"
    },
    {
      label: "Maintenance Proposals",
      value: dashboard?.maintenance_proposals ?? 0,
      icon: "🛠️"
    },
    {
      label: "Blocked Maintenance",
      value: dashboard?.blocked_maintenance ?? 0,
      icon: "🚫"
    }
  ];

  const getApprovalClass = (status) => {
    if (status === "APPROVED") return "available";
    if (status === "REJECTED") return "unavailable";
    return "";
  };

  return (
    <div className="app">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">F</div>
          <div>
            <h2>FlowNex</h2>
            <span>INDUSTRIAL AI</span>
          </div>
        </div>

        <div className="menu-label">MAIN MENU</div>

        <nav>
          <a className="active" href="#dashboard">▦ Dashboard</a>
          <a href="#equipment">⚙ Equipment</a>
          <a href="#alerts">⚠ Alert Center</a>
          <a href="#analytics">📈 Analytics</a>
          <a href="#schedule">🛠 Maintenance</a>
          <a href="#approvals">✓ Human Approvals</a>
          <a href="#recommendations">✨ AI Recommendations</a>
        </nav>

        <div className="sidebar-bottom">
          <div className="status-dot"></div>
          <span>System Dashboard</span>
          <small>v1.1.0</small>
        </div>
      </aside>

      <main className="main-content" id="dashboard">
        <header className="topbar">
          <div>
            <p className="eyebrow">
              INDUSTRIAL INTELLIGENCE PLATFORM
            </p>
            <h1>Predictive Maintenance Dashboard</h1>
          </div>

          <div className="topbar-right">
            <span className="live-indicator"></span>
            <span>System Overview</span>
          </div>
        </header>

        {error && (
          <div className="error-message">
            {error}
          </div>
        )}

        {loading ? (
          <div className="loading">
            Loading FlowNex dashboard...
          </div>
        ) : (
          <>
            <section className="welcome">
              <div>
                <p className="eyebrow">WELCOME TO FLOWNEX</p>
                <h2>Industrial Operations Overview</h2>
                <p>
                  Monitor equipment, analyze anomalies and review
                  maintenance proposals.
                </p>
              </div>

              <div className="welcome-icon">⌂</div>
            </section>

            {/* DASHBOARD STATISTICS */}

            <section className="stats-grid" id="analytics">
              {stats.map((stat) => (
                <div className="stat-card" key={stat.label}>
                  <div className="stat-top">
                    <span>{stat.label}</span>
                    <span className="stat-icon">{stat.icon}</span>
                  </div>

                  <h2>{stat.value}</h2>
                  <p>Current project data</p>
                </div>
              ))}
            </section>

            {/* CHARTS */}

            <section className="charts-grid">
              <div className="panel">
                <div className="panel-heading">
                  <div>
                    <h2>Equipment Risk Analysis</h2>
                    <p>Risk score by equipment</p>
                  </div>
                </div>

                <ResponsiveContainer width="100%" height={260}>
                  <BarChart data={riskChartData}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="name" />
                    <YAxis />
                    <Tooltip />
                    <Bar
                      dataKey="risk"
                      fill="#6558f5"
                      radius={[6, 6, 0, 0]}
                    />
                  </BarChart>
                </ResponsiveContainer>
              </div>

              <div className="panel">
                <div className="panel-heading">
                  <div>
                    <h2>Anomaly Detection Overview</h2>
                    <p>Normal records vs detected anomalies</p>
                  </div>
                </div>

                {anomalyRows.length > 0 ? (
                  <ResponsiveContainer width="100%" height={260}>
                    <PieChart>
                      <Pie
                        data={anomalyChartData}
                        dataKey="value"
                        nameKey="name"
                        cx="50%"
                        cy="50%"
                        outerRadius={85}
                        label
                      >
                        {anomalyChartData.map((entry, index) => (
                          <Cell
                            key={entry.name}
                            fill={anomalyColors[index]}
                          />
                        ))}
                      </Pie>

                      <Tooltip />
                      <Legend />
                    </PieChart>
                  </ResponsiveContainer>
                ) : (
                  <p>No anomaly data available.</p>
                )}
              </div>
            </section>

            {/* EQUIPMENT ALERT CENTER */}

            <section className="panel" id="alerts">
              <div className="panel-heading">
                <div>
                  <h2>Equipment Alert Center</h2>
                  <p>
                    Equipment-wise temperature and vibration alerts
                  </p>
                </div>

                <span className="section-tag">ALERT MONITORING</span>
              </div>

              <div className="resource-grid">
                <div className="resource-card">
                  <h3>{alertSummary.total_alerts}</h3>
                  <p>Total Active Alerts</p>
                </div>

                <div className="resource-card">
                  <h3>{alertSummary.critical_alerts}</h3>
                  <p>Critical Alerts</p>
                </div>

                <div className="resource-card">
                  <h3>{alertSummary.warning_alerts}</h3>
                  <p>Warning Alerts</p>
                </div>
              </div>

              <div className="table-wrap">
                <table>
                  <thead>
                    <tr>
                      <th>Equipment</th>
                      <th>Production Line</th>
                      <th>Alert Type</th>
                      <th>Severity</th>
                      <th>Temperature</th>
                      <th>Vibration</th>
                      <th>Status</th>
                    </tr>
                  </thead>

                  <tbody>
                    {alerts.length > 0 ? (
                      alerts.map((alert, index) => (
                        <tr
                          key={`${alert.asset_id}-${alert.alert_type}-${index}`}
                        >
                          <td>{alert.asset_id || "—"}</td>
                          <td>{alert.production_line || "—"}</td>
                          <td>{alert.alert_type || "—"}</td>
                          <td>
                            <span className="status-badge">
                              {alert.severity || "—"}
                            </span>
                          </td>
                          <td>{alert.temperature ?? "—"}</td>
                          <td>{alert.vibration ?? "—"}</td>
                          <td>{alert.alert_status || "—"}</td>
                        </tr>
                      ))
                    ) : (
                      <tr>
                        <td colSpan="7">
                          No active equipment alerts.
                        </td>
                      </tr>
                    )}
                  </tbody>
                </table>
              </div>
            </section>

            {/* PRODUCTION IMPACT */}

            <section className="panel">
              <div className="panel-heading">
                <div>
                  <h2>Production Impact Analysis</h2>
                  <p>
                    Production orders and equipment impact
                  </p>
                </div>

                <span className="section-tag">3 ACTIVE ORDERS</span>
              </div>

              <div className="table-wrap">
                <table>
                  <thead>
                    <tr>
                      <th>Order ID</th>
                      <th>Production Line</th>
                      <th>Quantity</th>
                      <th>Priority</th>
                      <th>Equipment</th>
                      <th>Impact</th>
                    </tr>
                  </thead>

                  <tbody>
                    {productionOrders.map((order) => (
                      <tr key={order.id}>
                        <td>{order.id}</td>
                        <td>{order.line}</td>
                        <td>{order.quantity}</td>
                        <td>
                          <span className="status-badge">
                            {order.priority}
                          </span>
                        </td>
                        <td>{order.equipment}</td>
                        <td>{order.impact}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </section>

            {/* TECHNICIAN AVAILABILITY */}

            <section className="panel">
              <div className="panel-heading">
                <div>
                  <h2>Technician Availability</h2>
                  <p>Maintenance workforce status</p>
                </div>

                <span className="section-tag">4 TECHNICIANS</span>
              </div>

              <div className="resource-grid">
                {technicians.map((tech) => (
                  <div className="resource-card" key={tech.id}>
                    <h3>{tech.id}</h3>
                    <p>{tech.skill}</p>

                    <span
                      className={`resource-status ${
                        tech.status === "AVAILABLE"
                          ? "available"
                          : "unavailable"
                      }`}
                    >
                      {tech.status}
                    </span>
                  </div>
                ))}
              </div>
            </section>

            {/* SPARE PARTS INVENTORY */}

            <section className="panel">
              <div className="panel-heading">
                <div>
                  <h2>Spare Parts Inventory</h2>
                  <p>
                    Stock availability for maintenance operations
                  </p>
                </div>

                <span className="section-tag">INVENTORY</span>
              </div>

              <div className="table-wrap">
                <table>
                  <thead>
                    <tr>
                      <th>Part Name</th>
                      <th>Available Stock</th>
                      <th>Required</th>
                      <th>Availability</th>
                    </tr>
                  </thead>

                  <tbody>
                    {spareParts.map((part) => (
                      <tr key={part.name}>
                        <td>{part.name}</td>
                        <td>{part.stock}</td>
                        <td>{part.required}</td>
                        <td>
                          <span
                            className={`resource-status ${
                              part.stock >= part.required
                                ? "available"
                                : "unavailable"
                            }`}
                          >
                            {part.stock >= part.required
                              ? "AVAILABLE"
                              : "INSUFFICIENT"}
                          </span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </section>

            {/* HUMAN APPROVAL WORKFLOW */}

            <section className="panel" id="approvals">
              <div className="panel-heading">
                <div>
                  <h2>Human Maintenance Approval</h2>
                  <p>
                    Review AI-generated maintenance proposals before
                    maintenance execution
                  </p>
                </div>

                <span className="section-tag">
                  HUMAN REVIEW
                </span>
              </div>

              {approvalError && (
                <div className="error-message">
                  {approvalError}
                </div>
              )}

              <div className="resource-grid">
                <div className="resource-card">
                  <h3>{approvalSummary.total}</h3>
                  <p>Total Requests</p>
                </div>

                <div className="resource-card">
                  <h3>{approvalSummary.pending}</h3>
                  <p>Pending Approvals</p>
                </div>

                <div className="resource-card">
                  <h3>{approvalSummary.approved}</h3>
                  <p>Approved</p>
                </div>

                <div className="resource-card">
                  <h3>{approvalSummary.rejected}</h3>
                  <p>Rejected</p>
                </div>
              </div>

              <div className="table-wrap">
                <table>
                  <thead>
                    <tr>
                      <th>Equipment</th>
                      <th>Technician</th>
                      <th>Risk Level</th>
                      <th>Risk Score</th>
                      <th>Spare Part</th>
                      <th>Approval Status</th>
                      <th>Reviewer</th>
                      <th>Review Comment</th>
                      <th>Action</th>
                    </tr>
                  </thead>

                  <tbody>
                    {approvals.length > 0 ? (
                      approvals.map((item) => (
                        <tr key={item.id}>
                          <td>{item.asset_id}</td>
                          <td>{item.technician || "—"}</td>
                          <td>{item.risk_level || "—"}</td>
                          <td>{item.risk_score ?? "—"}</td>
                          <td>{item.spare_part || "—"}</td>

                          <td>
                            <span
                              className={`resource-status ${getApprovalClass(
                                item.approval_status
                              )}`}
                            >
                              {item.approval_status}
                            </span>
                          </td>

                          <td>{item.reviewer || "—"}</td>

                          <td>
                            {item.approval_status === "PENDING" ? (
                              <textarea
                                rows="2"
                                placeholder="Optional review comment"
                                value={approvalComments[item.id] || ""}
                                onChange={(event) =>
                                  setApprovalComments((previous) => ({
                                    ...previous,
                                    [item.id]: event.target.value
                                  }))
                                }
                                style={{
                                  minWidth: "160px",
                                  padding: "8px",
                                  border: "1px solid #d1d5db",
                                  borderRadius: "6px",
                                  resize: "vertical"
                                }}
                              />
                            ) : (
                              item.review_comment || "—"
                            )}
                          </td>

                          <td>
                            {item.approval_status === "PENDING" ? (
                              <div
                                style={{
                                  display: "flex",
                                  flexDirection: "column",
                                  gap: "8px",
                                  minWidth: "100px"
                                }}
                              >
                                <button
                                  type="button"
                                  disabled={reviewingId === item.id}
                                  onClick={() =>
                                    handleReview(item.id, "APPROVED")
                                  }
                                  style={{
                                    padding: "8px 12px",
                                    background: "#16a34a",
                                    color: "#ffffff",
                                    border: "none",
                                    borderRadius: "6px",
                                    cursor: "pointer",
                                    opacity:
                                      reviewingId === item.id ? 0.6 : 1
                                  }}
                                >
                                  {reviewingId === item.id
                                    ? "Please wait..."
                                    : "Approve"}
                                </button>

                                <button
                                  type="button"
                                  disabled={reviewingId === item.id}
                                  onClick={() =>
                                    handleReview(item.id, "REJECTED")
                                  }
                                  style={{
                                    padding: "8px 12px",
                                    background: "#dc2626",
                                    color: "#ffffff",
                                    border: "none",
                                    borderRadius: "6px",
                                    cursor: "pointer",
                                    opacity:
                                      reviewingId === item.id ? 0.6 : 1
                                  }}
                                >
                                  Reject
                                </button>
                              </div>
                            ) : (
                              <span>Reviewed</span>
                            )}
                          </td>
                        </tr>
                      ))
                    ) : (
                      <tr>
                        <td colSpan="9">
                          No maintenance approval requests available.
                        </td>
                      </tr>
                    )}
                  </tbody>
                </table>
              </div>

              <p
                style={{
                  marginTop: "15px",
                  fontSize: "13px",
                  color: "#64748b"
                }}
              >
                Approval records track human review decisions.
                Approval does not automatically execute physical
                maintenance.
              </p>
            </section>

            {/* AI RECOMMENDATIONS */}

            <section className="panel" id="recommendations">
              <div className="panel-heading">
                <div>
                  <h2>AI Maintenance Recommendations</h2>
                  <p>
                    Equipment-wise recommendations generated by FlowNex
                  </p>
                </div>

                <span className="section-tag">
                  {recommendations.length} RECOMMENDATIONS
                </span>
              </div>

              <div className="table-wrap">
                <table>
                  <thead>
                    <tr>
                      <th>Equipment</th>
                      <th>Risk Level</th>
                      <th>Risk Score</th>
                      <th>Recommendation</th>
                      <th>Recommended Action</th>
                    </tr>
                  </thead>

                  <tbody>
                    {recommendations.length > 0 ? (
                      recommendations.map((item, index) => (
                        <tr key={item.asset_id || index}>
                          <td>{item.asset_id || "—"}</td>
                          <td>{item.risk_level || "—"}</td>
                          <td>{item.risk_score ?? "—"}</td>
                          <td>{item.recommendation || "—"}</td>
                          <td>
                            <span className="status-badge">
                              {item.recommended_action || "—"}
                            </span>
                          </td>
                        </tr>
                      ))
                    ) : (
                      <tr>
                        <td colSpan="5">
                          No recommendations available.
                        </td>
                      </tr>
                    )}
                  </tbody>
                </table>
              </div>
            </section>

            {/* EQUIPMENT MONITORING */}

            <section className="panel" id="equipment">
              <div className="panel-heading">
                <div>
                  <h2>Equipment Monitoring</h2>
                  <p>Equipment information from the backend</p>
                </div>

                <span className="section-tag">LIVE DATA</span>
              </div>

              <div className="table-wrap">
                <table>
                  <thead>
                    <tr>
                      <th>Equipment ID</th>
                      <th>Production Line</th>
                      <th>Sensor Status</th>
                      <th>Risk Level</th>
                      <th>Risk Score</th>
                    </tr>
                  </thead>

                  <tbody>
                    {equipment.length > 0 ? (
                      equipment.map((item, index) => (
                        <tr
                          key={item.asset_id || item.id || index}
                        >
                          <td>
                            {item.asset_id || item.id || "—"}
                          </td>
                          <td>{item.production_line || "—"}</td>
                          <td>
                            <span className="status-badge">
                              {item.sensor_status || "UNKNOWN"}
                            </span>
                          </td>
                          <td>
                            <span className="status-badge">
                              {item.risk_level || "UNKNOWN"}
                            </span>
                          </td>
                          <td>{item.risk_score ?? "—"}</td>
                        </tr>
                      ))
                    ) : (
                      <tr>
                        <td colSpan="5">
                          No equipment data available.
                        </td>
                      </tr>
                    )}
                  </tbody>
                </table>
              </div>
            </section>

            {/* MAINTENANCE SCHEDULE */}

            <section className="panel" id="schedule">
              <div className="panel-heading">
                <div>
                  <h2>Maintenance Schedule</h2>
                  <p>Proposed maintenance allocation</p>
                </div>

                <span className="section-tag">PROPOSALS</span>
              </div>

              <div className="table-wrap">
                <table>
                  <thead>
                    <tr>
                      <th>Equipment</th>
                      <th>Risk Level</th>
                      <th>Technician</th>
                      <th>Schedule Status</th>
                    </tr>
                  </thead>

                  <tbody>
                    {schedule.length > 0 ? (
                      schedule.map((item, index) => (
                        <tr
                          key={
                            item.asset_id ||
                            item.equipment_id ||
                            index
                          }
                        >
                          <td>
                            {item.asset_id ||
                              item.equipment_id ||
                              "—"}
                          </td>
                          <td>{item.risk_level || "—"}</td>
                          <td>
                            {item.technician ||
                              item.technician_id ||
                              "—"}
                          </td>
                          <td>
                            <span className="status-badge">
                              {item.schedule_status ||
                                item.status ||
                                "Proposed"}
                            </span>
                          </td>
                        </tr>
                      ))
                    ) : (
                      <tr>
                        <td colSpan="4">
                          No maintenance schedule available.
                        </td>
                      </tr>
                    )}
                  </tbody>
                </table>
              </div>
            </section>

            <footer>
              FlowNex Industrial AI
              <span> • </span>
              Predictive Maintenance & Production Scheduling
            </footer>
          </>
        )}
      </main>
    </div>
  );
}

export default App;
