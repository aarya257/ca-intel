"use client";

import {Suspense, useEffect, useState } from "react";
import Link from "next/link";
import { useParams } from "next/navigation";
import { approveCase, fetchCaseById } from "@/lib/api";
import { CaseItem, mockCases } from "@/lib/mock-data";
import { Badge } from "@/components/ui/badge";

import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

 function CaseDetailContent() {
  const params = useParams();
  const caseId = String(params.id);

  const [caseItem, setCaseItem] = useState<CaseItem | undefined>(
    mockCases.find((c) => c.id === caseId)
  );
  const [status, setStatus] = useState(
    caseItem?.status ?? "Pending Approval"
  );
  const [actionMessage, setActionMessage] = useState("");
  const [isSaving, setIsSaving] = useState(false);

  useEffect(() => {
    fetchCaseById(caseId).then((data) => {
      if (data) {
        setCaseItem(data);
        setStatus(data.status);
      }
    });
  }, [caseId]);

  if (!caseItem) {
    return (
      <main className="min-h-screen bg-slate-50 p-8">
        <div className="mx-auto max-w-4xl space-y-4">
          <h1 className="text-2xl font-bold">Case not found</h1>
          <Link href="/">
            <Button variant="outline">← Back to Case Queue</Button>
          </Link>
        </div>
      </main>
    );
  }

  async function handleApprove() {
    setIsSaving(true);
    await approveCase(caseId, "Approved");
    setStatus("Approved");
    setActionMessage(
      "Case approved. Audit log recorded and notifications queued."
    );
    setIsSaving(false);
  }

  async function handleRequestReview() {
    setIsSaving(true);
    await approveCase(caseId, "In Review");
    setStatus("In Review");
    setActionMessage("Flagged for additional CA review.");
    setIsSaving(false);
  }

  return (
    <main className="min-h-screen bg-slate-50 p-8">
      <div className="mx-auto max-w-5xl space-y-6">
        {/* Top Bar */}
        <div className="flex items-center justify-between">
          <div className="space-y-1">
            <Link
              href="/"
              className="text-sm text-slate-500 hover:text-slate-900"
            >
              ← Back to Case Queue
            </Link>
            <h1 className="text-3xl font-bold tracking-tight">
              {caseItem.id} — {caseItem.clientName}
            </h1>
            <p className="text-sm text-slate-500">{caseItem.queryType}</p>
          </div>
          <Badge variant="outline" className="text-sm px-3 py-1">
            {status}
          </Badge>
        </div>

        {/* Extracted Fields */}
        <Card>
          <CardHeader>
            <CardTitle>Extracted Details</CardTitle>
          </CardHeader>
          <CardContent className="grid gap-4 sm:grid-cols-2 md:grid-cols-5">
            <div>
              <p className="text-xs text-slate-500">Section</p>
              <p className="font-semibold">{caseItem.section}</p>
            </div>
            <div>
              <p className="text-xs text-slate-500">Tax Year</p>
              <p className="font-semibold">{caseItem.taxYear}</p>
            </div>
            <div>
              <p className="text-xs text-slate-500">Demand Amount</p>
              <p className="font-semibold">{caseItem.demandAmount}</p>
            </div>
            <div>
              <p className="text-xs text-slate-500">Deadline</p>
              <p className="font-semibold text-red-600">{caseItem.deadline}</p>
            </div>
            <div>
              <p className="text-xs text-slate-500">Assigned CA</p>
              <p className="font-semibold">{caseItem.assignedCA}</p>
            </div>
          </CardContent>
        </Card>

        {/* Risk & Legal Citations Grid */}
        <div className="grid gap-6 md:grid-cols-2">
          {/* Risk Explanation */}
          <Card>
            <CardHeader className="flex flex-row items-center justify-between">
              <CardTitle>Risk Assessment</CardTitle>
              <Badge
                variant={
                  caseItem.riskLevel === "High"
                    ? "destructive"
                    : caseItem.riskLevel === "Medium"
                    ? "default"
                    : "secondary"
                }
              >
                {caseItem.riskLevel} ({caseItem.riskScore}/100)
              </Badge>
            </CardHeader>
            <CardContent className="space-y-3">
              <p className="text-sm font-medium text-slate-600">
                Key Risk Factors:
              </p>
              <ul className="list-disc pl-5 space-y-1 text-sm text-slate-700">
                {caseItem.riskReasons.map((reason, index) => (
                  <li key={index}>{reason}</li>
                ))}
              </ul>
            </CardContent>
          </Card>

          {/* AI Summary & Citations */}
          <Card>
            <CardHeader>
              <CardTitle>AI Summary & Legal Citations</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <p className="text-sm text-slate-700">{caseItem.aiSummary}</p>
              <div className="space-y-2">
                {caseItem.citations.map((cite, index) => (
                  <div
                    key={index}
                    className="rounded-md border bg-slate-50 p-3 text-sm"
                  >
                    <p className="font-semibold">
                      {cite.act} — {cite.section}
                    </p>
                    <p className="text-slate-600">{cite.note}</p>
                  </div>
                ))}
              </div>
              <p className="text-xs text-slate-400">
                Disclaimer: AI-generated analysis assists Chartered Accountants
                and does not replace professional legal or tax judgment.
              </p>
            </CardContent>
          </Card>
        </div>

        {/* CA Human-in-the-Loop Approval */}
        <Card>
          <CardHeader>
            <CardTitle>CA Approval (Human-in-the-Loop)</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="flex flex-wrap gap-3">
              <Button onClick={handleApprove} disabled={isSaving}>
                {isSaving ? "Saving..." : "Approve & Finalize"}
              </Button>
              <Button
                variant="outline"
                onClick={handleRequestReview}
                disabled={isSaving}
              >
                Flag for Further Review
              </Button>
            </div>
            {actionMessage && (
              <p className="text-sm font-medium text-green-700">
                {actionMessage}
              </p>
            )}
          </CardContent>
        </Card>
      </div>
    </main>
  );
}
export default function CaseDetailPage() {
  return (
    <Suspense
      fallback={
        <div className="p-8 text-sm text-slate-500">Loading case...</div>
      }
    >
      <CaseDetailContent />
    </Suspense>
  );
}