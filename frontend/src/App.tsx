import React, { useEffect, useState } from "react";
import type { CanvasJSON, Visualization } from "./types/canvas";
import { CanvasRenderer } from "./components/CanvasRenderer";
import sampleLessons from "./data/sampleLessons.json";

type Role = "admin" | "teacher" | "student";

export const App: React.FC<{ initialRole?: Role }> = ({ initialRole = "admin" }) => {
  const [role, setRole] = useState<Role>(initialRole);
  const [query, setQuery] = useState<string>("");
  const [canvas, setCanvas] = useState<CanvasJSON | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    // Первый рендер – просто показать базовый workspace без запроса
    void runAnalyze("");
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [role]);

  const runAnalyze = async (q: string) => {
    setLoading(true);
    setError(null);
    try {
      const res = await fetch("http://localhost:8000/analyze", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          role,
          query: q || null,
          lessons: sampleLessons
        })
      });

      if (!res.ok) {
        throw new Error(`Backend error: ${res.status}`);
      }

      const data = (await res.json()) as CanvasJSON;
      setCanvas(data);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Unknown error");
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    void runAnalyze(query);
  };

  const currentVisualization: Visualization | null = canvas?.visualization ?? null;

  return (
    <div className="layout">
      <aside className="sidebar">
        <h1>AI Schedule Workspace</h1>

        <div className="sidebar-block">
          <label className="label">Роль</label>
          <div className="role-switcher">
            {(["admin", "teacher", "student"] as Role[]).map((r) => (
              <button
                key={r}
                type="button"
                className={r === role ? "role-btn active" : "role-btn"}
                onClick={() => setRole(r)}
              >
                {r === "admin" && "Администратор"}
                {r === "teacher" && "Преподаватель"}
                {r === "student" && "Студент"}
              </button>
            ))}
          </div>
        </div>

        <div className="sidebar-block">
          <label className="label">Смысловой запрос</label>
          <form onSubmit={handleSubmit} className="query-form">
            <textarea
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Например: «Где у Смахановой самый загруженный день?»"
              rows={4}
            />
            <button type="submit" className="primary-btn" disabled={loading}>
              {loading ? "Анализирую..." : "Построить визуализацию"}
            </button>
          </form>
          <p className="hint">
            Попробуйте также: «Какие кабинеты простаивают после обеда?» или
            «Какие предметы чаще всего вызывают конфликты?».
          </p>
        </div>

        {canvas && canvas.insights.length > 0 && (
          <div className="sidebar-block">
            <label className="label">AI‑выводы</label>
            <ul className="insights-list">
              {canvas.insights.map((text, idx) => (
                <li key={idx}>{text}</li>
              ))}
            </ul>
          </div>
        )}

        {error && (
          <div className="sidebar-block error-block">
            <strong>Ошибка:</strong> {error}
          </div>
        )}
      </aside>

      <main className="main">
        {currentVisualization ? (
          <CanvasRenderer visualization={currentVisualization} />
        ) : (
          <div className="canvas-empty">Нет данных для отображения. Сделайте запрос.</div>
        )}
      </main>
    </div>
  );
};



