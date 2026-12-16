"use client";

import { useState } from "react";
import Link from "next/link";
import { uploadNotice } from "@/lib/api";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";

export default function UploadPage() {
  const [clientName, setClientName] = useState("");
  const [queryType, setQueryType] = useState("Income Tax Notice");
  const [file, setFile] = useState<File | null>(null);
  const [isUploading, setIsUploading] = useState(false);
  const [uploadedCaseId, setUploadedCaseId] = useState<string | null>(null);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!file || !clientName) return;

    setIsUploading(true);

    const formData = new FormData();
    formData.append("client_name", clientName);
    formData.append("query_type", queryType);
    formData.append("file", file);

    const result = await uploadNotice(formData);
    setIsUploading(false);
    setUploadedCaseId(result.id ?? "CASE-101");
  }

  return (
    <main className="min-h-screen bg-slate-50 p-8">
      <div className="mx-auto max-w-2xl space-y-6">
        <div className="space-y-1">
          <Link
            href="/"
            className="text-sm text-slate-500 hover:text-slate-900"
          >
            ← Back to Case Queue
          </Link>
          <h1 className="text-3xl font-bold tracking-tight">
            Upload Notice or Query
          </h1>
          <p className="text-sm text-slate-500">
            Upload a client PDF. Sensitive info (PAN, Aadhaar, TAN) will be
            redacted before AI analysis.
          </p>
        </div>

        <Card>
          <CardHeader>
            <CardTitle>New Case Details</CardTitle>
          </CardHeader>
          <CardContent>
            {uploadedCaseId ? (
              <div className="space-y-4 rounded-md border border-green-200 bg-green-50 p-4">
                <p className="font-semibold text-green-800">
                  File uploaded and analyzed!
                </p>
                <p className="text-sm text-green-700">
                  File <strong>{file?.name}</strong> for{" "}
                  <strong>{clientName}</strong> has been processed.
                </p>
                <div className="flex gap-3">
                  <Link href={`/cases/${uploadedCaseId}`}>
                    <Button>View Case Analysis</Button>
                  </Link>
                  <Button
                    variant="outline"
                    onClick={() => {
                      setUploadedCaseId(null);
                      setClientName("");
                      setFile(null);
                    }}
                  >
                    Upload Another
                  </Button>
                </div>
              </div>
            ) : (
              <form onSubmit={handleSubmit} className="space-y-5">
                <div className="space-y-2">
                  <label className="text-sm font-medium">Client Name</label>
                  <Input
                    placeholder="e.g., Apex Manufacturing Pvt Ltd"
                    value={clientName}
                    onChange={(e) => setClientName(e.target.value)}
                    required
                  />
                </div>

                <div className="space-y-2">
                  <label className="text-sm font-medium">Query Type</label>
                  <select
                    value={queryType}
                    onChange={(e) => setQueryType(e.target.value)}
                    className="flex h-10 w-full rounded-md border border-input bg-background px-3 py-2 text-sm"
                  >
                    <option value="Income Tax Notice">Income Tax Notice</option>
                    <option value="ITR Filing">ITR Filing Query</option>
                    <option value="TDS Query">TDS Query</option>
                  </select>
                </div>

                <div className="space-y-2">
                  <label className="text-sm font-medium">
                    Upload Notice (PDF)
                  </label>
                  <Input
                    type="file"
                    accept=".pdf"
                    onChange={(e) => setFile(e.target.files?.[0] ?? null)}
                    required
                  />
                  {file && (
                    <p className="text-xs text-slate-500">
                      Selected: {file.name} ({Math.round(file.size / 1024)} KB)
                    </p>
                  )}
                </div>

                <Button type="submit" disabled={isUploading} className="w-full">
                  {isUploading ? "Analyzing PDF..." : "Upload & Run AI Analysis"}
                </Button>
              </form>
            )}
          </CardContent>
        </Card>
      </div>
    </main>
  );
}