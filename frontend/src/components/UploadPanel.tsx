import { useState } from "react";

type UploadPanelProps = {
  loading: boolean;
  onSubmit: (file: File, jobDescription: string) => Promise<void>;
};

export function UploadPanel({ loading, onSubmit }: UploadPanelProps) {
  const [file, setFile] = useState<File | null>(null);
  const [jobDescription, setJobDescription] = useState("");

  const handleSubmit = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (!file || jobDescription.trim().length < 20) {
      return;
    }
    await onSubmit(file, jobDescription.trim());
  };

  return (
    <section className="panel upload-panel">
      <div className="panel-header">
        <span className="eyebrow">Resume Intelligence Workspace</span>
        <h1>Analyze resume quality, role fit, and recruiter readiness in one flow.</h1>
        <p>
          Upload a PDF, DOC, or DOCX resume, add a target job description, and get structured parsing,
          semantic matching, scoring, gap analysis, and AI rewrite suggestions.
        </p>
      </div>

      <form className="upload-form" onSubmit={handleSubmit}>
        <label className="dropzone">
          <input
            type="file"
            accept=".pdf,.doc,.docx"
            onChange={(event) => setFile(event.target.files?.[0] ?? null)}
          />
          <span>{file ? file.name : "Choose resume file"}</span>
          <small>Secure validation enforces file type and size limits before upload.</small>
        </label>

        <label className="field">
          <span>Target job description</span>
          <textarea
            rows={8}
            placeholder="Paste the role requirements, responsibilities, tools, and desired skills..."
            value={jobDescription}
            onChange={(event) => setJobDescription(event.target.value)}
          />
        </label>

        <button className="primary-button" type="submit" disabled={loading || !file || jobDescription.length < 20}>
          {loading ? "Running analysis..." : "Analyze Resume"}
        </button>
      </form>
    </section>
  );
}
