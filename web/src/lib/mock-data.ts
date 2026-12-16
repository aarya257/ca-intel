export interface CaseItem {
  id: string;
  clientName: string;
  queryType: "Income Tax Notice" | "ITR Filing" | "TDS Query";
  section: string;
  deadline: string;
  riskLevel: "High" | "Medium" | "Low";
  assignedCA: string;
  status: "Pending Approval" | "In Review" | "Approved";
}

export const mockCases: CaseItem[] = [
  {
    id: "CASE-101",
    clientName: "Apex Manufacturing Pvt Ltd",
    queryType: "Income Tax Notice",
    section: "Sec 148A",
    deadline: "2026-12-22",
    riskLevel: "High",
    assignedCA: "CA Rahul Sharma",
    status: "Pending Approval",
  },
  {
    id: "CASE-102",
    clientName: "Mehta Textiles",
    queryType: "TDS Query",
    section: "Sec 194C",
    deadline: "2026-12-28",
    riskLevel: "Medium",
    assignedCA: "CA Priya Desai",
    status: "In Review",
  },
  {
    id: "CASE-103",
    clientName: "Rohan Kulkarni",
    queryType: "ITR Filing",
    section: "ITR-3",
    deadline: "2027-01-05",
    riskLevel: "Low",
    assignedCA: "CA Amit Joshi",
    status: "Approved",
  },
  {
    id: "CASE-104",
    clientName: "Zenith Logistics LLP",
    queryType: "Income Tax Notice",
    section: "Sec 143(2)",
    deadline: "2026-12-19",
    riskLevel: "High",
    assignedCA: "CA Rahul Sharma",
    status: "Pending Approval",
  },
];