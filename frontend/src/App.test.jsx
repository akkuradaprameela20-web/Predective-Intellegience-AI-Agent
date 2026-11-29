
import { describe, it, expect, vi, beforeEach, afterEach } from "vitest";
import {
  render,
  screen,
  waitFor,
  within,
  cleanup,
  fireEvent
} from "@testing-library/react";
import App from "./App";

const mockDashboard = {
  total_equipment: 5,
  total_anomalies: 93,
  total_forecasts: 20,
  maintenance_proposals: 3,
  blocked_maintenance: 2,
  equipment: [
    {
      asset_id: "CNC-01",
      production_line: "Line-1",
      sensor_status: "WARNING",
      risk_level: "MEDIUM",
      risk_score: 54.59
    }
  ],
  schedule: [
    {
      asset_id: "CNC-01",
      risk_level: "MEDIUM",
      technician: "TECH-01",
      schedule_status: "PROPOSED"
    }
  ]
};

const mockRecommendations = {
  recommendations: [
    {
      asset_id: "CNC-01",
      risk_level: "MEDIUM",
      risk_score: 54.59,
      recommendation: "Inspect equipment",
      recommended_action: "SCHEDULE MAINTENANCE"
    }
  ]
};

const mockAlerts = {
  total_alerts: 7,
  critical_alerts: 3,
  warning_alerts: 4,
  alerts: [
    {
      asset_id: "CNC-01",
      production_line: "Line-1",
      alert_type: "HIGH TEMPERATURE",
      severity: "CRITICAL",
      temperature: 90.91,
      vibration: 6.25,
      alert_status: "ACTIVE"
    }
  ]
};

const mockAnomalies = [
  { asset_id: "CNC-01", anomaly_result: -1 },
  { asset_id: "CNC-01", anomaly_result: 1 }
];

const mockApprovals = {
  status: "success",
  summary: {
    total: 3,
    pending: 1,
    approved: 1,
    rejected: 1
  },
  approvals: [
    {
      id: 1,
      asset_id: "COMP-01",
      technician: "TECH-01",
      risk_level: "MEDIUM",
      risk_score: 65.09,
      spare_part: "Temperature Sensor",
      approval_status: "APPROVED",
      reviewer: "Admin",
      review_comment: "Approved for scheduled maintenance"
    },
    {
      id: 2,
      asset_id: "CONV-01",
      technician: "TECH-02",
      risk_level: "MEDIUM",
      risk_score: 60.59,
      spare_part: "Motor Belt",
      approval_status: "REJECTED",
      reviewer: "Admin",
      review_comment: "Rejected for testing"
    },
    {
      id: 3,
      asset_id: "CNC-01",
      technician: "TECH-04",
      risk_level: "MEDIUM",
      risk_score: 50.28,
      spare_part: "CNC Bearing",
      approval_status: "PENDING",
      reviewer: null,
      review_comment: null
    }
  ]
};

beforeEach(() => {
    vi.spyOn(window, "alert").mockImplementation(() => {});
  vi.stubGlobal(
    "fetch",
    vi.fn((url) => {
      if (url.endsWith("/dashboard")) {
        return Promise.resolve({
          ok: true,
          json: () => Promise.resolve(mockDashboard)
        });
      }

      if (url.endsWith("/recommendations")) {
        return Promise.resolve({
          ok: true,
          json: () => Promise.resolve(mockRecommendations)
        });
      }

      if (url.endsWith("/alerts")) {
        return Promise.resolve({
          ok: true,
          json: () => Promise.resolve(mockAlerts)
        });
      }

      if (url.endsWith("/anomalies")) {
        return Promise.resolve({
          ok: true,
          json: () => Promise.resolve(mockAnomalies)
        });
      }
      if (
  url.includes("/approvals/") &&
  url.endsWith("/review")
) {
  return Promise.resolve({
    ok: true,
    json: () =>
      Promise.resolve({
        status: "success",
        message: "Approval reviewed successfully"
      })
  });
}

      if (url.endsWith("/approvals")) {
        return Promise.resolve({
          ok: true,
          json: () => Promise.resolve(mockApprovals)
        });
      }

      return Promise.reject(new Error("Unknown API: " + url));
    })
  );
});

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

describe("FlowNex Dashboard", () => {
  it("renders FlowNex dashboard", async () => {
    render(<App />);

    expect(
      await screen.findByText("Industrial Operations Overview")
    ).toBeTruthy();
  });

  it("displays equipment data from backend", async () => {
    render(<App />);

    expect(
      (await screen.findAllByText("CNC-01")).length
    ).toBeGreaterThan(0);

    expect(
      (await screen.findAllByText("Line-1")).length
    ).toBeGreaterThan(0);

    expect(screen.getByText("WARNING")).toBeTruthy();
  });

    it("displays dashboard statistics", async () => {
    render(<App />);

    await waitFor(() => {
      const equipmentCard = screen
        .getByText("Total Equipment")
        .closest(".stat-card");

      expect(within(equipmentCard).getByText("5")).toBeTruthy();

      const anomalyCard = screen
        .getByText("Detected Anomalies")
        .closest(".stat-card");

      expect(within(anomalyCard).getByText("93")).toBeTruthy();

      const forecastCard = screen
        .getByText("Forecast Records")
        .closest(".stat-card");

      expect(within(forecastCard).getByText("20")).toBeTruthy();
    });
  });
});





describe("FlowNex Human Approval Panel", () => {
  const getApprovalSection = async () => {
    await screen.findByText("Human Maintenance Approval");

    const section = document.querySelector("#approvals");

    expect(section).not.toBeNull();

    return section;
  };

  it("displays human approval panel and summary", async () => {
    render(<App />);

    const section = await getApprovalSection();

    expect(within(section).getByText("Total Requests")).toBeTruthy();
    expect(within(section).getByText("Pending Approvals")).toBeTruthy();
    expect(within(section).getByText("Approved")).toBeTruthy();
    expect(within(section).getByText("Rejected")).toBeTruthy();
  });

  it("displays approved maintenance request", async () => {
    render(<App />);

    const section = await getApprovalSection();
    const asset = await within(section).findByText("COMP-01");
    const row = asset.closest("tr");

    expect(within(row).getByText("APPROVED")).toBeTruthy();
  });

  it("displays rejected maintenance request", async () => {
    render(<App />);

    const section = await getApprovalSection();
    const asset = await within(section).findByText("CONV-01");
    const row = asset.closest("tr");

    expect(within(row).getByText("REJECTED")).toBeTruthy();
  });

  it("displays pending maintenance request", async () => {
    render(<App />);

    const section = await getApprovalSection();
    const asset = await within(section).findByText("CNC-01");
    const row = asset.closest("tr");

    expect(within(row).getByText("PENDING")).toBeTruthy();

    expect(
      within(row).getByRole("button", { name: /approve/i })
    ).toBeTruthy();

    expect(
      within(row).getByRole("button", { name: /reject/i })
    ).toBeTruthy();
  });

  it("sends approval request when Approve button is clicked", async () => {
    vi.spyOn(window, "confirm").mockReturnValue(true);

    render(<App />);

    const section = await getApprovalSection();
    const asset = await within(section).findByText("CNC-01");
    const row = asset.closest("tr");

    fireEvent.click(
      within(row).getByRole("button", { name: /approve/i })
    );

    expect(window.confirm).toHaveBeenCalled();

    await waitFor(() => {
      expect(global.fetch).toHaveBeenCalledWith(
        expect.stringContaining("/approvals/3/review"),
        expect.objectContaining({
          method: "PUT"
        })
      );
    });
  });

  it("sends rejection request when Reject button is clicked", async () => {
    vi.spyOn(window, "confirm").mockReturnValue(true);

    render(<App />);

    const section = await getApprovalSection();
    const asset = await within(section).findByText("CNC-01");
    const row = asset.closest("tr");

    fireEvent.click(
      within(row).getByRole("button", { name: /reject/i })
    );

    expect(window.confirm).toHaveBeenCalled();

    await waitFor(() => {
      expect(global.fetch).toHaveBeenCalledWith(
        expect.stringContaining("/approvals/3/review"),
        expect.objectContaining({
          method: "PUT"
        })
      );
    });
  });
});
