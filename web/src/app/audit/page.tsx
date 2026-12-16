import Link from "next/link";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";

const mockAuditLogs = [
  {
    id: "LOG-001",
    timestamp: "2026-12-16 10:15 AM",
    caseId: "CASE-101",
    actor: "AI Pipeline",
    action: "PII Redacted & Extracted",
    details: "Masked PAN/Aadhaar, extracted Sec 148A notice, scored High Risk (88/100).",
  },
  {
    id: "LOG-002",
    timestamp: "2026-12-16 10:42 AM",
    caseId: "CASE-103",
    actor: "CA Amit Joshi",
    action: "Approved",
    details: "Reviewed ITR-3 checklist and approved client response.",
  },
  {
    id: "LOG-003",
    timestamp: "2026-12-16 11:05 AM",
    caseId: "CASE-102",
    actor: "CA Priya Desai",
    action: "Flagged for Review",
    details: "Requested contractor PAN verification before finalizing Sec 194C TDS rate.",
  },
  {
    id: "LOG-004",
    timestamp: "2026-12-16 11:30 AM",
    caseId: "CASE-104",
    actor: "AI Pipeline",
    action: "Legal Citations Attached",
    details: "Linked Income-tax Act Sec 143(2) and routed to CA Rahul Sharma.",
  },
];

export default function AuditTrailPage() {
  return (
    <main className="min-h-screen bg-slate-50 p-8">
      <div className="mx-auto max-w-6xl space-y-6">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Audit Trail</h1>
          <p className="text-sm text-slate-500">
            Compliance log of AI extractions, legal citations, and human-in-the-loop CA decisions
          </p>
        </div>

        <Card>
          <CardHeader>
            <CardTitle>Recent Activity</CardTitle>
          </CardHeader>
          <CardContent>
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Timestamp</TableHead>
                  <TableHead>Case ID</TableHead>
                  <TableHead>Actor</TableHead>
                  <TableHead>Action</TableHead>
                  <TableHead>Details</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {mockAuditLogs.map((log) => (
                  <TableRow key={log.id}>
                    <TableCell className="whitespace-nowrap text-slate-500">
                      {log.timestamp}
                    </TableCell>
                    <TableCell className="font-medium">
                      <Link
                        href={`/cases/${log.caseId}`}
                        className="text-blue-600 hover:underline"
                      >
                        {log.caseId}
                      </Link>
                    </TableCell>
                    <TableCell>{log.actor}</TableCell>
                    <TableCell>
                      <Badge
                        variant={
                          log.action === "Approved"
                            ? "default"
                            : log.action === "Flagged for Review"
                            ? "destructive"
                            : "secondary"
                        }
                      >
                        {log.action}
                      </Badge>
                    </TableCell>
                    <TableCell className="text-sm text-slate-700">
                      {log.details}
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </CardContent>
        </Card>
      </div>
    </main>
  );
}