import React from "react";
import type { Visualization } from "../types/canvas";

interface Props {
  visualization: Visualization;
}

export const CanvasRenderer: React.FC<Props> = ({ visualization }) => {
  const { type, title } = visualization;

  if (type === "schedule_workspace") {
    return (
      <div className="canvas">
        <h2>{title}</h2>
        <p className="canvas-subtitle">
          Это рабочее пространство управляется AI: визуализации и интеракции
          приходят из backend в виде Canvas JSON.
        </p>
        <div className="workspace-grid">
          <div className="workspace-column">
            <Section title="Вид по группам" badge="timeline">
              <Placeholder>Таймлайн топтар бойынша (drag &amp; drop занятий).</Placeholder>
            </Section>
            <Section title="Вид по кабинетам" badge="timeline">
              <Placeholder>Кабинеттер бойынша уақыт сызығы.</Placeholder>
            </Section>
            <Section title="Студенческий режим" badge="student">
              <Placeholder>Упрощённое расписание одной группы.</Placeholder>
            </Section>
          </div>
          <div className="workspace-column">
            <Section title="Конфликтілер" badge="conflicts">
              <Placeholder>Список конфликтов с AI‑объяснением и кнопкой «Применить».</Placeholder>
            </Section>
            <Section title="Heatmap кабинетов" badge="heatmap">
              <Placeholder>Жүктеме кабинеттер бойынша – бос/перегруженные слоты.</Placeholder>
            </Section>
            <Section title="Граф связей" badge="graph">
              <Placeholder>Группа – предмет – преподаватель – кабинет.</Placeholder>
            </Section>
          </div>
        </div>
      </div>
    );
  }

  // Упрощённый рендер других типов (для прототипа)
  return (
    <div className="canvas">
      <h2>{title}</h2>
      <p className="canvas-subtitle">
        Тип визуализации: <strong>{type}</strong>. Детальная отрисовка этого вида ещё не реализована в прототипе.
      </p>
    </div>
  );
};

interface SectionProps {
  title: string;
  badge?: string;
  children: React.ReactNode;
}

const Section: React.FC<SectionProps> = ({ title, badge, children }) => (
  <section className="canvas-section">
    <header className="canvas-section-header">
      <span className="canvas-section-title">{title}</span>
      {badge ? <span className="canvas-section-badge">{badge}</span> : null}
    </header>
    <div className="canvas-section-body">{children}</div>
  </section>
);

const Placeholder: React.FC<{ children: React.ReactNode }> = ({ children }) => (
  <div className="canvas-placeholder">{children}</div>
);



