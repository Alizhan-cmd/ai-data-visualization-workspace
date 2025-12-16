from typing import Any, Dict, List, Literal, Optional

from fastapi import FastAPI
from pydantic import BaseModel


Role = Literal["admin", "teacher", "student"]


class Lesson(BaseModel):
    Күні: str
    Оқу_тобы: str
    Уақыты: str
    Пәні: str
    Оқытушы: str
    Кабинет: str | int


class AnalyzeRequest(BaseModel):
    role: Role = "admin"
    user_id: Optional[str] = None
    teacher_name: Optional[str] = None
    group_name: Optional[str] = None
    query: Optional[str] = None
    lessons: List[Dict[str, Any]]


class CanvasResponse(BaseModel):
    canvas_action: Literal["render"]
    visualization: Dict[str, Any]
    insights: List[str]


app = FastAPI(title="AI Schedule Workspace Backend")


def _normalize_lessons(data: List[Dict[str, Any]]) -> List[Lesson]:
    """Простая нормализация ключей, чтобы backend не падал от формата."""
    normalized: List[Lesson] = []
    for row in data:
        # Допускаем как оригинальные ключи на казахском, так и подчеркивания
        lesson = Lesson(
            Күні=row.get("Күні") or row.get("day") or row.get("day_field") or "",
            Оқу_тобы=row.get("Оқу тобы") or row.get("Оқу_тобы") or row.get("group") or "",
            Уақыты=row.get("Уақыты") or row.get("time") or "",
            Пәні=row.get("Пәні") or row.get("subject") or "",
            Оқытушы=row.get("Оқытушы") or row.get("teacher") or "",
            Кабинет=row.get("Кабинет") or row.get("room") or "",
        )
        normalized.append(lesson)
    return normalized


def _base_data_mapping() -> Dict[str, Any]:
    return {
        "day_field": "Күні",
        "time_field": "Уақыты",
        "group_field": "Оқу тобы",
        "subject_field": "Пәні",
        "teacher_field": "Оқытушы",
        "room_field": "Кабинет",
        "time_format": "HH.mm-HH.mm",
        "day_order": ["ДҮЙСЕНБІ", "СЕЙСЕНБІ", "СӘРСЕНБІ", "БЕЙСЕНБІ", "ЖҰМА"],
        "conflict_rules": {
            "same_group_same_time": {
                "fields": ["Оқу тобы", "Күні", "Уақыты"],
                "description": "Бір топқа бір уақытта екі түрлі сабақ тұр",
            },
            "same_teacher_same_time": {
                "fields": ["Оқытушы", "Күні", "Уақыты"],
                "description": "Бір оқытушыға бір уақытта екі түрлі сабақ бекітілген",
            },
            "same_room_same_time": {
                "fields": ["Кабинет", "Күні", "Уақыты"],
                "description": "Бір кабинетте бір уақытта бірнеше сабақ бар",
            },
        },
    }


def _guess_view_by_query(query: Optional[str]) -> str:
    if not query:
        return "timeline_by_group"
    q = query.lower()
    if "кабинет" in q or "аудит" in q or "аудитория" in q:
        return "room_timeline"
    if "конфликт" in q or "қақтығыс" in q:
        return "conflict_overview"
    if "студент" in q or "группа" in q or "топ" in q:
        return "student_schedule_view"
    if "нагрузк" in q or "жүктеме" in q or "справедлив" in q:
        return "fairness_dashboard"
    return "timeline_by_group"


def _role_limited_view(role: Role, base_view: str) -> str:
    if role == "student":
        return "student_schedule_view"
    if role == "teacher" and base_view == "timeline_by_group":
        return "teacher_load"
    return base_view


def _build_visualization(view_id: str) -> Dict[str, Any]:
    """
    Минимальная реализация: мы не пересчитываем конкретные блоки,
    а только возвращаем конфигурацию Canvas, которую frontend поймёт.
    """
    data_mapping = _base_data_mapping()

    if view_id == "room_timeline":
        return {
            "type": "timeline",
            "title": "Кабинеттер бойынша уақыт сызығы",
            "data_mapping": data_mapping,
            "interactions": [
                "filter_by_room",
                "filter_by_day",
                "filter_by_group",
                "filter_by_teacher",
                "highlight_conflicts",
                "highlight_free_slots",
                "drag_lesson_to_change_room",
                "drag_lesson_to_change_time",
                "click_empty_slot_to_add_lesson",
            ],
            "editable": True,
        }

    if view_id == "conflict_overview":
        return {
            "type": "conflict_list",
            "title": "Барлық конфликтілер",
            "data_mapping": data_mapping,
            "interactions": [
                "filter_conflicts_by_type",
                "click_conflict_to_focus_on_timeline",
                "show_ai_suggestions_for_conflict",
            ],
            "editable": True,
        }

    if view_id == "student_schedule_view":
        return {
            "type": "student_schedule",
            "title": "Студенческий вид одной группы",
            "data_mapping": data_mapping,
            "views": [
                {
                    "id": "student_timeline",
                    "type": "timeline",
                    "title": "Уақыт сызығы – таңдалған топ",
                    "layout": {
                        "x_axis": "time_field",
                        "y_axis": "day_field",
                        "lane_by": "day_field",
                        "color_by": "subject_field",
                        "label_inside_block": "subject_field",
                    },
                    "interactions": [
                        "select_group",
                        "highlight_today",
                        "highlight_next_lesson",
                        "click_lesson_to_view_details",
                    ],
                }
            ],
            "interactions": ["select_group"],
            "editable": False,
        }

    if view_id == "fairness_dashboard":
        return {
            "type": "fairness_view",
            "title": "Анализ справедливости расписания",
            "data_mapping": data_mapping,
            "metrics": [
                "too_early_lessons_count",
                "too_late_lessons_count",
                "max_lessons_per_day_by_group",
                "gaps_per_day_by_group",
            ],
            "interactions": [
                "filter_by_group",
                "filter_by_teacher",
                "explain_fairness_issue",
            ],
            "editable": True,
        }

    # default
    return {
        "type": "timeline",
        "title": "Топтар бойынша уақыт сызығы",
        "data_mapping": data_mapping,
        "interactions": [
            "filter_by_group",
            "filter_by_teacher",
            "filter_by_room",
            "filter_by_day",
            "drag_lesson_to_change_time",
            "drag_lesson_to_change_day",
            "click_empty_slot_to_add_lesson",
            "delete_lesson",
        ],
        "editable": True,
    }


def _basic_insights(lessons: List[Lesson], view_id: str) -> List[str]:
    insights: List[str] = []
    if not lessons:
        return ["Деректер бос: кестеге бірде-бір сабақ жүктелмеген."]

    groups = {l.Оқу_тобы for l in lessons if l.Оқу_тобы}
    teachers = {l.Оқытушы for l in lessons if l.Оқытушы}
    rooms = {str(l.Кабинет) for l in lessons if l.Кабинет}

    insights.append(
        f"Кестеде шамамен {len(lessons)} сабақ, {len(groups)} топ, {len(teachers)} оқытушы және {len(rooms)} кабинет бар."
    )

    if view_id == "room_timeline":
        insights.append(
            "Бұл көріністе басты назар кабинеттерде: қай уақытта қай топ пен пән орналасқаны көрінеді."
        )
    elif view_id == "student_schedule_view":
        insights.append(
            "Студенттік режимде бір ғана топтың апталық кестесі көрсетіледі, артық ақпарат жасырылады."
        )
    elif view_id == "fairness_dashboard":
        insights.append(
            "Справедливілік талдауы тым ерте, тым кеш пары мен бос «терезелерді» табуға көмектеседі."
        )
    else:
        insights.append(
            "Уақыт сызығы топтар бойынша күн мен уақытқа бөлінген жүктемені көруге мүмкіндік береді."
        )

    return insights


@app.post("/analyze", response_model=CanvasResponse)
def analyze_schedule(request: AnalyzeRequest) -> CanvasResponse:
    """
    Базовый endpoint:
    - принимает занятия и текстовый запрос;
    - выбирает подходящий тип визуализации;
    - возвращает Canvas JSON конфигурацию + простые инсайты.
    """
    lessons = _normalize_lessons(request.lessons)
    guessed_view = _guess_view_by_query(request.query)
    final_view = _role_limited_view(request.role, guessed_view)

    visualization = _build_visualization(final_view)
    insights = _basic_insights(lessons, final_view)

    # Простое AI-объяснение по запросу
    if request.query:
        q = request.query
        explanation = f"Запрос интерпретирован как: «{q}». Показан вид «{visualization.get('title', '')}», чтобы наглядно ответить на вопрос."
        insights.insert(0, explanation)

    return CanvasResponse(
        canvas_action="render",
        visualization=visualization,
        insights=insights,
    )


@app.get("/health")
def health() -> Dict[str, str]:
    return {"status": "ok"}



