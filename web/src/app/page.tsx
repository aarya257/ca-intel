import { mockCases } from "@/lib/mock-data";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";

export default function Home() {
  const highRiskCount = mockCases.filter((c) => c.riskLevel === "High").length;
  const pendingCount = mockCases.filter(
    (c) => c.status === "Pending Approval"
  ).length;

  return (
    <main className="min-h-screen bg-slate-50 p-8">
      <div className="mx-auto max-w-6xl space-y-6">
        {/* Top Header */}
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold tracking-tight">
              CA Query Intelligence
            </h1>
            <p className="text-sm text-slate-500">
              AI-assisted tax notice triage, legal citations, and CA approval queue
            </p>
          </div>
          <Button>+ Upload Notice (PDF)</Button>
        </div>

        {/* Summary Cards */}
        <div className="grid gap-4 md:grid-cols-3">
          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm font-medium text-slate-500">
                Total Active Cases
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{mockCases.length}</div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm font-medium text-slate-500">
                High Risk Cases
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold text-red-600">
                {highRiskCount}
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm font-medium text-slate-500">
                Pending CA Approval
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold text-amber-600">
                {pendingCount}
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Case Queue Table */}
        <Card>
          <CardHeader>
            <CardTitle>Case Queue</CardTitle>
          </CardHeader>
          <CardContent>
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Case ID</TableHead>
                  <TableHead>Client</TableHead>
                  <TableHead>Type</TableHead>
                  <TableHead>Section</TableHead>
                  <TableHead>Deadline</TableHead>
                  <TableHead>Risk</TableHead>
                  <TableHead>Assigned CA</TableHead>
                  <TableHead>Status</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {mockCases.map((item) => (
                  <TableRow key={item.id}>
                    <TableCell className="font-medium">{item.id}</TableCell>
                    <TableCell>{item.clientName}</TableCell>
                    <TableCell>{item.queryType}</TableCell>
                    <TableCell>{item.section}</TableCell>
                    <TableCell>{item.deadline}</TableCell>
                    <TableCell>
                      <Badge
                        variant={
                          item.riskLevel === "High"
                            ? "destructive"
                            : item.riskLevel === "Medium"
                            ? "default"
                            : "secondary"
                        }
                      >
                        {item.riskLevel}
                      </Badge>
                    </TableCell>
                    <TableCell>{item.assignedCA}</TableCell>
                    <TableCell>
                      <Badge variant="outline">{item.status}</Badge>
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