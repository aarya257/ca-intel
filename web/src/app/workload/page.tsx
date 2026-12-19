import { mockCases } from "@/lib/mock-data";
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

export default function WorkloadPage() {
  // Group cases by Assigned CA
  const caMap = new Map<
    string,
    { total: number; highRisk: number; pending: number }
  >();

  for (const item of mockCases) {
    const current = caMap.get(item.assignedCA) ?? {
      total: 0,
      highRisk: 0,
      pending: 0,
    };
    current.total += 1;
    if (item.riskLevel === "High") current.highRisk += 1;
    if (item.status === "Pending Approval") current.pending += 1;
    caMap.set(item.assignedCA, current);
  }

  const workloadList = Array.from(caMap.entries()).map(([name, stats]) => ({
    name,
    ...stats,
  }));

  return (
    <main className="min-h-screen bg-slate-50 p-8">
      <div className="mx-auto max-w-5xl space-y-6">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">CA Workload</h1>
          <p className="text-sm text-slate-500">
            Active case distribution and high-risk load across team members
          </p>
        </div>

        <Card>
          <CardHeader>
            <CardTitle>Team Capacity Overview</CardTitle>
          </CardHeader>
          <CardContent>
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Chartered Accountant</TableHead>
                  <TableHead>Total Cases</TableHead>
                  <TableHead>High Risk</TableHead>
                  <TableHead>Pending Approval</TableHead>
                  <TableHead>Load Status</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {workloadList.map((ca) => (
                  <TableRow key={ca.name}>
                    <TableCell className="font-medium">{ca.name}</TableCell>
                    <TableCell>{ca.total}</TableCell>
                    <TableCell className="font-semibold text-red-600">
                      {ca.highRisk}
                    </TableCell>
                    <TableCell>{ca.pending}</TableCell>
                    <TableCell>
                      <Badge
                        variant={
                          ca.highRisk >= 2
                            ? "destructive"
                            : ca.total >= 2
                            ? "default"
                            : "secondary"
                        }
                      >
                        {ca.highRisk >= 2
                          ? "Heavy"
                          : ca.total >= 2
                          ? "Moderate"
                          : "Light"}
                      </Badge>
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