export type CanvasAction = "render";

export type VisualizationType =
  | "timeline"
  | "table"
  | "heatmap"
  | "graph"
  | "student_schedule"
  | "fairness_view"
  | "conflict_list"
  | "schedule_workspace";

export interface VisualizationBase {
  type: VisualizationType;
  title: string;
  data_mapping?: Record<string, unknown>;
  interactions?: string[];
  editable: boolean;
  // Доп. поля для составных видов
  views?: Visualization[];
  [key: string]: unknown;
}

export type Visualization = VisualizationBase;

export interface CanvasJSON {
  canvas_action: CanvasAction;
  visualization: Visualization;
  insights: string[];
}



