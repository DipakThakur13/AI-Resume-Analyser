import { Bar, BarChart, CartesianGrid, Cell, PolarAngleAxis, PolarGrid, Radar, RadarChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import type { Analysis } from "../types";
import { MetricCard } from "./MetricCard";

type AnalysisDashboardProps = {
  analysis: Analysis;
};

const COLORS = ["#f97316", "#0f766e", "#164e63", "#0ea5e9", "#84cc16", "#f59e0b"];

export function AnalysisDashboard({ analysis }: AnalysisDashboardProps) {
  const scoreBreakdown = Object.entries(analysis.score_breakdown ?? {}).map(([name, value]) => ({
    name: name.charAt(0).toUpperCase() + name.slice(1),
    value,
  }));

  const skillGraph = [
    { label: "Matched Skills", value: analysis.matched_skills.length || 0 },
    { label: "Missing Skills", value: analysis.missing_skills.length || 0 },
    { label: "Projects", value: analysis.projects.length || 0 },
    { label: "Certifications", value: analysis.certifications.length || 0 },
  ];

  return (
    <section className="dashboard">
      <div className="metric-grid">
        <MetricCard label="Match Score" value={`${analysis.match_score ?? 0}%`} accent="#f97316" hint="Semantic fit against the job description." />
        <MetricCard label="Resume Score" value={`${analysis.resume_score ?? 0}/100`} accent="#0f766e" hint="Composite score across relevance, depth, and structure." />
        <MetricCard label="Best Role" value={analysis.predicted_role ?? "Pending"} accent="#164e63" hint={`Confidence ${analysis.role_confidence ?? 0}%`} />
        <MetricCard label="Skills Found" value={String(analysis.skills.length)} accent="#0ea5e9" hint="Detected from the parsed resume content." />
      </div>

      <div className="dashboard-grid">
        <article className="panel">
          <div className="panel-title-row">
            <h2>Resume Summary</h2>
            <span className="badge">{analysis.original_filename}</span>
          </div>
          <div className="summary-grid">
            <div>
              <span className="label">Candidate</span>
              <strong>{analysis.name ?? "Name not confidently extracted"}</strong>
            </div>
            <div>
              <span className="label">Email</span>
              <strong>{analysis.email ?? "Not found"}</strong>
            </div>
            <div>
              <span className="label">Phone</span>
              <strong>{analysis.phone ?? "Not found"}</strong>
            </div>
            <div>
              <span className="label">Education Entries</span>
              <strong>{analysis.education.length}</strong>
            </div>
          </div>
          <div className="token-list">
            {analysis.skills.map((skill) => (
              <span className="token" key={skill}>
                {skill}
              </span>
            ))}
          </div>
        </article>

        <article className="panel chart-panel">
          <div className="panel-title-row">
            <h2>Score Breakdown</h2>
            <span className="badge subtle">0-100 rubric</span>
          </div>
          <ResponsiveContainer width="100%" height={280}>
            <BarChart data={scoreBreakdown}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} />
              <XAxis dataKey="name" tickLine={false} axisLine={false} />
              <YAxis tickLine={false} axisLine={false} />
              <Tooltip cursor={{ fill: "rgba(15, 23, 42, 0.04)" }} />
              <Bar dataKey="value" radius={[12, 12, 0, 0]}>
                {scoreBreakdown.map((entry, index) => (
                  <Cell key={entry.name} fill={COLORS[index % COLORS.length]} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </article>

        <article className="panel chart-panel">
          <div className="panel-title-row">
            <h2>Role Fit Snapshot</h2>
            <span className="badge subtle">{analysis.predicted_role ?? "No role yet"}</span>
          </div>
          <ResponsiveContainer width="100%" height={280}>
            <RadarChart data={skillGraph}>
              <PolarGrid />
              <PolarAngleAxis dataKey="label" />
              <Radar dataKey="value" stroke="#f97316" fill="#fb923c" fillOpacity={0.45} />
            </RadarChart>
          </ResponsiveContainer>
        </article>

        <article className="panel">
          <div className="panel-title-row">
            <h2>Skill Gap Analysis</h2>
            <span className="badge alert">{analysis.missing_skills.length} gaps</span>
          </div>
          <div className="stack">
            <div>
              <span className="label">Matched Skills</span>
              <div className="token-list">
                {analysis.matched_skills.length ? (
                  analysis.matched_skills.map((skill) => (
                    <span className="token positive" key={skill}>
                      {skill}
                    </span>
                  ))
                ) : (
                  <span className="empty-inline">No direct overlap found yet.</span>
                )}
              </div>
            </div>
            <div>
              <span className="label">Missing Skills</span>
              <div className="token-list">
                {analysis.missing_skills.length ? (
                  analysis.missing_skills.map((skill) => (
                    <span className="token warning" key={skill}>
                      {skill}
                    </span>
                  ))
                ) : (
                  <span className="empty-inline">Great alignment across required skills.</span>
                )}
              </div>
            </div>
          </div>
        </article>

        <article className="panel">
          <div className="panel-title-row">
            <h2>Recommendations</h2>
            <span className="badge subtle">Recruiter-oriented</span>
          </div>
          <div className="stack">
            <div>
              <span className="label">Professional Summary Upgrade</span>
              <p>{analysis.recommendations.professional_summary ?? "No summary generated yet."}</p>
            </div>
            <div>
              <span className="label">Resume Improvements</span>
              <ul className="clean-list">
                {(analysis.recommendations.resume_improvements ?? []).map((item) => (
                  <li key={item}>{item}</li>
                ))}
              </ul>
            </div>
            <div>
              <span className="label">Course Suggestions</span>
              <ul className="clean-list">
                {(analysis.recommendations.course_suggestions ?? []).map((item) => (
                  <li key={item}>{item}</li>
                ))}
              </ul>
            </div>
          </div>
        </article>

        <article className="panel full-width">
          <div className="panel-title-row">
            <h2>Improved Bullet Suggestions</h2>
            <span className="badge subtle">AI rewrite support</span>
          </div>
          <div className="rewrites">
            {analysis.improved_bullets.map((bullet, index) => (
              <div className="rewrite-card" key={`${bullet.original}-${index}`}>
                <div>
                  <span className="label">Original</span>
                  <p>{bullet.original}</p>
                </div>
                <div>
                  <span className="label">Improved</span>
                  <p>{bullet.improved}</p>
                </div>
              </div>
            ))}
          </div>
        </article>
      </div>
    </section>
  );
}
