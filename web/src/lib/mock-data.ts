export interface CaseItem {
  id: string;
  clientName: string;
  queryType: "Income Tax Notice" | "ITR Filing" | "TDS Query";
  section: string;
  taxYear: string;
  demandAmount: string;
  deadline: string;
  riskScore: number;
  riskLevel: "High" | "Medium" | "Low";
  riskReasons: string[];
  assignedCA: string;
  status: "Pending Approval" | "In Review" | "Approved";
  aiSummary: string;
  citations: {
    act: string;
    section: string;
    note: string;
  }[];
}

export const mockCases: CaseItem[] = [
  {
    id: "CASE-101",
    clientName: "Apex Manufacturing Pvt Ltd",
    queryType: "Income Tax Notice",
    section: "Sec 148A",
    taxYear: "AY 2024-25",
    demandAmount: "₹14,50,000",
    deadline: "2026-12-22",
    riskScore: 88,
    riskLevel: "High",
    riskReasons: [
      "Response deadline is less than 7 days away",
      "High demand exposure above ₹10L",
      "Section 148A reassessment notice carries penalty risk",
    ],
    assignedCA: "CA Rahul Sharma",
    status: "Pending Approval",
    aiSummary:
      "Show-cause notice under Section 148A(b) alleging escaped income from unmatched high-value vendor transactions. Recommend preparing ledger reconciliation and filing reply before deadline.",
    citations: [
      {
        act: "Income-tax Act, 1961",
        section: "Section 148A(b)",
        note: "Assessee must be given an opportunity of being heard (7 to 30 days) before issuing a reassessment notice.",
      },
      {
        act: "CBDT Circular",
        section: "Instruction No. 01/2022",
        note: "Guidelines for conducting inquiry and supplying relied-upon material to the taxpayer.",
      },
    ],
  },
  {
    id: "CASE-102",
    clientName: "Mehta Textiles",
    queryType: "TDS Query",
    section: "Sec 194C",
    taxYear: "FY 2025-26 (Q3)",
    demandAmount: "₹2,10,000",
    deadline: "2026-12-28",
    riskScore: 54,
    riskLevel: "Medium",
    riskReasons: [
      "Potential short deduction on contractor payments",
      "Late interest exposure under Section 201(1A)",
    ],
    assignedCA: "CA Priya Desai",
    status: "In Review",
    aiSummary:
      "Client asked whether 1% or 2% TDS applies to a transport contractor operating as a partnership firm. Recommend verifying PAN and deducting at 2% under Sec 194C.",
    citations: [
      {
        act: "Income-tax Act, 1961",
        section: "Section 194C",
        note: "TDS rate is 1% for individuals/HUF and 2% for others (firms/companies) on contractor payments.",
      },
    ],
  },
  {
    id: "CASE-103",
    clientName: "Rohan Kulkarni",
    queryType: "ITR Filing",
    section: "ITR-3",
    taxYear: "AY 2026-27",
    demandAmount: "₹0",
    deadline: "2027-01-05",
    riskScore: 18,
    riskLevel: "Low",
    riskReasons: ["Routine filing with sufficient buffer before deadline"],
    assignedCA: "CA Amit Joshi",
    status: "Approved",
    aiSummary:
      "Client has F&O trading income and salary. Missing broker P&L statement and Form 16 Part B before final computation.",
    citations: [
      {
        act: "Income-tax Rules",
        section: "Rule 12 (ITR-3)",
        note: "Individuals with business or profession income (including F&O) must file ITR-3.",
      },
    ],
  },
  {
    id: "CASE-104",
    clientName: "Zenith Logistics LLP",
    queryType: "Income Tax Notice",
    section: "Sec 143(2)",
    taxYear: "AY 2025-26",
    demandAmount: "₹8,75,000",
    deadline: "2026-12-19",
    riskScore: 91,
    riskLevel: "High",
    riskReasons: [
      "Deadline is in 3 days",
      "Scrutiny assessment notice requires full supporting schedules",
    ],
    assignedCA: "CA Rahul Sharma",
    status: "Pending Approval",
    aiSummary:
      "Scrutiny notice under Section 143(2) selected for verification of depreciation claims and GST turnover mismatch.",
    citations: [
      {
        act: "Income-tax Act, 1961",
        section: "Section 143(2)",
        note: "Notice for scrutiny assessment to verify accuracy of claims and deductions.",
      },
    ],
  },
];