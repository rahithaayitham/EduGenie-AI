"""
EduGenie AI - Visualization & Plotly Charts
Generates rich, modern Plotly charts tailored with custom gradients and dark/modern aesthetics.
"""

from typing import List, Dict, Any, Optional
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd

THEME_COLORS = {
    "primary": "#6366F1",     # Indigo
    "secondary": "#8B5CF6",   # Purple
    "accent": "#06B6D4",      # Cyan
    "success": "#10B981",     # Emerald
    "warning": "#F59E0B",     # Amber
    "danger": "#EF4444",      # Rose
    "bg": "#0F172A",          # Slate dark
    "card_bg": "#1E293B",     # Slate card
    "text": "#F8FAFC",        # Light text
    "grid": "#334155"         # Slate border
}

def create_roadmap_progress_donut(completed: int, total: int) -> go.Figure:
    """Generates a modern donut chart for roadmap completion progress."""
    remaining = max(0, total - completed)
    pct = round((completed / total * 100) if total > 0 else 0, 1)

    labels = ["Completed Topics", "Remaining Topics"]
    values = [completed if total > 0 else 0, remaining if total > 0 else 1]
    colors = [THEME_COLORS["accent"], "#334155"]

    fig = go.Figure(data=[go.Pie(
        labels=labels,
        values=values,
        hole=0.72,
        marker=dict(colors=colors, line=dict(color="#0F172A", width=2)),
        textinfo="none",
        hoverinfo="label+value"
    )])

    fig.update_layout(
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5, font=dict(color="#94A3B8")),
        margin=dict(t=10, b=10, l=10, r=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        annotations=[
            dict(
                text=f"<b style='font-size:26px;color:#F8FAFC;'>{pct}%</b><br><span style='font-size:12px;color:#94A3B8;'>Progress</span>",
                x=0.5, y=0.5,
                showarrow=False,
                font=dict(size=14, color=THEME_COLORS["text"])
            )
        ],
        height=220
    )
    return fig

def create_quiz_performance_trend_chart(quiz_results: List[Dict[str, Any]]) -> go.Figure:
    """Generates a line and bar combination chart of quiz history."""
    if not quiz_results:
        fig = go.Figure()
        fig.add_annotation(
            text="No quiz attempts recorded yet.<br>Take your first AI Quiz to see analytics!",
            xref="paper", yref="paper", x=0.5, y=0.5, showarrow=False,
            font=dict(size=14, color="#94A3B8")
        )
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            height=260,
            margin=dict(t=20, b=20, l=20, r=20)
        )
        return fig

    # Reverse to chronological order
    data = list(reversed(quiz_results))
    indices = [f"Qz #{i+1}" for i in range(len(data))]
    percentages = [q["percentage"] for q in data]
    topics = [q.get("topic", "Topic") for q in data]

    fig = go.Figure()

    # Bar chart for scores
    fig.add_trace(go.Bar(
        x=indices,
        y=percentages,
        name="Score (%)",
        marker=dict(
            color=percentages,
            colorscale=[[0, "#EF4444"], [0.6, "#F59E0B"], [0.8, "#10B981"], [1.0, "#06B6D4"]],
            showscale=False,
            opacity=0.85
        ),
        hovertext=[f"Topic: {t}<br>Score: {p}%" for t, p in zip(topics, percentages)],
        hoverinfo="text"
    ))

    # Trend line
    fig.add_trace(go.Scatter(
        x=indices,
        y=percentages,
        name="Trend",
        mode="lines+markers",
        line=dict(color="#A855F7", width=3),
        marker=dict(size=8, color="#FFFFFF", line=dict(color="#A855F7", width=2))
    ))

    # Average score line
    avg_score = sum(percentages) / len(percentages)
    fig.add_hline(
        y=avg_score,
        line_dash="dot",
        line_color="#6366F1",
        annotation_text=f"Avg: {avg_score:.1f}%",
        annotation_position="bottom right",
        annotation_font_color="#A5B4FC"
    )

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(t=25, b=25, l=25, r=25),
        height=260,
        yaxis=dict(
            range=[0, 105],
            title=dict(text="Score %", font=dict(color="#94A3B8")),
            gridcolor="#334155",
            tickfont=dict(color="#94A3B8"),
        ),
        xaxis=dict(gridcolor="#334155", tickfont=dict(color="#94A3B8")),
        showlegend=False
    )
    return fig

def create_activity_breakdown_chart(metrics: Dict[str, Any]) -> go.Figure:
    """Generates an activity distribution bar chart."""
    categories = ["Tasks Done", "Quizzes", "Summaries", "Flashcards"]
    counts = [
        metrics.get("completed_tasks", 0),
        metrics.get("total_quizzes", 0),
        metrics.get("total_summaries", 0),
        metrics.get("total_flashcards", 0)
    ]
    colors = [THEME_COLORS["success"], THEME_COLORS["primary"], THEME_COLORS["accent"], THEME_COLORS["secondary"]]

    fig = go.Figure(go.Bar(
        x=categories,
        y=counts,
        marker_color=colors,
        text=counts,
        textposition="auto",
        textfont=dict(color="#FFFFFF", size=13)
    ))

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(t=20, b=20, l=20, r=20),
        height=220,
        yaxis=dict(gridcolor="#334155", tickfont=dict(color="#94A3B8")),
        xaxis=dict(tickfont=dict(color="#94A3B8"))
    )
    return fig
