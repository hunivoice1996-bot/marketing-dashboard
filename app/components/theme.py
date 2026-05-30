"""공통 색상/포맷 유틸."""
import plotly.io as pio
import plotly.graph_objects as go

# 채널 ↔ 앱스플라이어 미디어소스 매핑
MEDIA_TO_CHANNEL = {
    "googleadwords_int": "구글",
    "Facebook Ads": "메타",
    "naver_search": "네이버",
}

CHANNEL_COLORS = {
    "구글": "#4285F4",
    "메타": "#0866FF",
    "네이버": "#03C75A",
}

BRAZE_CHANNEL_COLORS = {
    "push": "#F97316",
    "email": "#6366F1",
    "in_app": "#14B8A6",
}

SEGMENT_ORDER = ["Champion", "Loyal", "Potential", "New", "At-Risk", "Hibernating", "Lost"]
SEGMENT_COLORS = {
    "Champion": "#16A34A",
    "Loyal": "#65A30D",
    "Potential": "#0891B2",
    "New": "#2563EB",
    "At-Risk": "#F59E0B",
    "Hibernating": "#EA580C",
    "Lost": "#DC2626",
}

# Plotly 기본 템플릿
_template = pio.templates["plotly_white"]
_template.layout.font.family = "Pretendard, Malgun Gothic, sans-serif"
_template.layout.colorway = ["#4285F4", "#0866FF", "#03C75A", "#F59E0B", "#A855F7"]
pio.templates["mkt"] = _template
pio.templates.default = "mkt"


def won(x) -> str:
    """원화 축약 포맷."""
    x = float(x)
    if abs(x) >= 1e8:
        return f"₩{x/1e8:.1f}억"
    if abs(x) >= 1e4:
        return f"₩{x/1e4:.0f}만"
    return f"₩{x:,.0f}"


def num(x) -> str:
    return f"{x:,.0f}"


def pct(x) -> str:
    return f"{x:.1f}%"


def style_fig(fig: go.Figure, height: int = 360) -> go.Figure:
    fig.update_layout(
        height=height,
        margin=dict(l=10, r=10, t=40, b=10),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        hovermode="x unified",
    )
    return fig
