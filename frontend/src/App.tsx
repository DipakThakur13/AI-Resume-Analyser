import { useState } from "react";
import { analyzeResume, parseResume, uploadResume } from "./api/client";
import { AnalysisDashboard } from "./components/AnalysisDashboard";
import { UploadPanel } from "./components/UploadPanel";
import type { Analysis } from "./types";

function App() {
  const [analysis, setAnalysis] = useState<Analysis | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleAnalyze = async (file: File, jobDescription: string) => {
    setLoading(true);
    setError(null);
    try {
      const upload = await uploadResume(file);
      await parseResume(upload.id);
      const result = await analyzeResume(upload.id, jobDescription);
      setAnalysis(result);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to analyze this resume.");
      setAnalysis(null);
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="app-shell">
      <div className="hero-glow hero-glow-left" />
      <div className="hero-glow hero-glow-right" />
      <UploadPanel loading={loading} onSubmit={handleAnalyze} />

      {loading ? (
        <section className="state-card">
          <h2>Running the analysis pipeline</h2>
          <p>We’re parsing the document, extracting structured data, comparing it with the target role, and generating recruiter-friendly recommendations.</p>
        </section>
      ) : null}

      {error ? (
        <section className="state-card error-state">
          <h2>Analysis failed</h2>
          <p>{error}</p>
        </section>
      ) : null}

      {!loading && !analysis && !error ? (
        <section className="state-card empty-state">
          <h2>Ready for the first analysis</h2>
          <p>The dashboard will light up with parsed candidate details, skill gaps, scores, charts, and rewritten resume bullets once a resume is analyzed.</p>
        </section>
      ) : null}

      {analysis ? <AnalysisDashboard analysis={analysis} /> : null}
    </main>
  );
}

export default App;
