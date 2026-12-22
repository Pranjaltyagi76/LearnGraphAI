"use client";

import type { AnalysisBundle, SeedResponse } from "@/lib/protocol";
import { downloadPlan } from "@/lib/plan-export";

export function PlanExportButton({ seed, bundle, source, disabled = false }: {
  seed: SeedResponse; bundle: AnalysisBundle; source: "live" | "recorded"; disabled?: boolean;
}) {
  return <button className="export-plan" disabled={disabled} onClick={() => downloadPlan(seed, bundle, source)}>
    Download learning plan (.md)
  </button>;
}
