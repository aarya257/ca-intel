"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { fetchCases } from "@/lib/api";
import { CaseItem, mockCases } from "@/lib/mock-data";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";

export default function Home() {
  const [cases, setCases] = useState<CaseItem[]>(mockCases);
  const [search, setSearch] = useState("");
  const [riskFilter, setRiskFilter] = useState<"All" | "High" | "Medium" | "Low">("All");

  useEffect(() => {
    fetchCases().then((data) => setCases(data));
  }, []);

  const highRiskCount = cases.filter((c) => c.riskLevel === "High").length;
  const pendingCount = cases.filter(
    (c) => c.status === "Pending Approval"
  ).length;

  const filteredCases = cases.filter((item) => {
    const matchesSearch =
      item.clientName.toLowerCase().includes(search.toLowerCase()) ||
      item.id.toLowerCase().includes(search.toLowerCase()) ||
      item.section.toLowerCase().includes(search.toLowerCase());

    const matchesRisk =
      riskFilter === "All" || item.riskLevel === riskFilter;

    return matchesSearch && matchesRisk;
  });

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
          <Link href="/upload">
            <Button>+ Upload Notice (PDF)</Button>
          </Link>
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
              <div className="text-2xl font-bold">{cases.length}</div>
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
          <CardHeader className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
            <CardTitle>Case Queue</CardTitle>
            <div className="flex flex-wrap items-center gap-2">
              <Input
                placeholder="Search client, ID, or section..."
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                className="w-60"
              />
              {(["All", "High", "Medium", "Low"] as const).map((level) => (
                <Button
                  key={level}
                  size="sm"
                  variant={riskFilter === level ? "default" : "outline"}
                  onClick={() => setRiskFilter(level)}
                >
                  {level}
                </Button>
              ))}
            </div>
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
                  <TableHead className="text-right">Action</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {filteredCases.length === 0 ? (
                  <TableRow>
                    <TableCell
                      colSpan={9}
                      className="text-center text-slate-500 py-8"
                    >
                      No cases match your search.
                    </TableCell>
                  </TableRow>
                ) : (
                  filteredCases.map((item) => (
                    <TableRow key={item.id}>
                      <TableCell className="font-medium">
                        <Link
                          href={`/cases/${item.id}`}
                          className="text-blue-600 hover:underline"
                        >
                          {item.id}
                        </Link>
                      </TableCell>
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
                      <TableCell className="text-right">
                        <Link href={`/cases/${item.id}`}>
                          <Button size="sm" variant="outline">
                            Review
                          </Button>
                        </Link>
                      </TableCell>
                    </TableRow>
                  ))
                )}
              </TableBody>
            </Table>
          </CardContent>
        </Card>
      </div>
    </main>
  );
}