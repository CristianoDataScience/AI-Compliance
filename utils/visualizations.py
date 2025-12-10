"""
Utilitários para visualizações do AI Compliance GPT
"""
import plotly.graph_objects as go
import plotly.express as px
from typing import Dict, Any, List
import config

def create_risk_gauge(score: float, title: str = "Risk Score") -> go.Figure:
    """
    Cria um gauge de risco
    
    Args:
        score: Score de risco (0-1)
        title: Título do gauge
        
    Returns:
        Figura Plotly
    """
    # Determinar cor baseado no score
    color = "#00FF00"  # Verde
    for level, level_config in config.RISK_LEVELS.items():
        if score >= level_config["min"]:
            color = level_config["color"]
            break
    
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=score * 100,
        domain={'x': [0, 1], 'y': [0, 1]},
        title={'text': title, 'font': {'size': 20}},
        number={'suffix': "%", 'font': {'size': 40}},
        gauge={
            'axis': {'range': [0, 100], 'tickwidth': 1},
            'bar': {'color': color},
            'bgcolor': "white",
            'borderwidth': 2,
            'bordercolor': "gray",
            'steps': [
                {'range': [0, 20], 'color': '#E8F5E9'},
                {'range': [20, 40], 'color': '#FFF9C4'},
                {'range': [40, 60], 'color': '#FFE0B2'},
                {'range': [60, 80], 'color': '#FFCCBC'},
                {'range': [80, 100], 'color': '#FFCDD2'}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': 80
            }
        }
    ))
    
    fig.update_layout(
        height=300,
        margin=dict(l=20, r=20, t=60, b=20)
    )
    
    return fig

def create_compliance_radar(scores: Dict[str, float]) -> go.Figure:
    """
    Cria um gráfico radar de compliance
    
    Args:
        scores: Dict com scores por categoria
        
    Returns:
        Figura Plotly
    """
    categories = list(scores.keys())
    values = [scores[cat] * 100 for cat in categories]
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatterpolar(
        r=values,
        theta=categories,
        fill='toself',
        name='Compliance Scores',
        line=dict(color='#2196F3', width=2),
        fillcolor='rgba(33, 150, 243, 0.3)'
    ))
    
    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 100],
                ticksuffix='%'
            )
        ),
        showlegend=False,
        title="Compliance Overview",
        height=400
    )
    
    return fig

def create_timeline_chart(audit_trail: List[Dict[str, Any]]) -> go.Figure:
    """
    Cria um gráfico de timeline de auditoria
    
    Args:
        audit_trail: Lista de registros de auditoria
        
    Returns:
        Figura Plotly
    """
    if not audit_trail:
        return go.Figure()
    
    timestamps = [record.get('interaction_timestamp', '') for record in audit_trail]
    scores = [record.get('overall_score', 0) * 100 for record in audit_trail]
    risk_levels = [record.get('risk_level', 'MINIMAL') for record in audit_trail]
    
    # Mapear cores por nível de risco
    colors = [config.RISK_LEVELS.get(level, {}).get('color', '#00FF00') 
             for level in risk_levels]
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=timestamps,
        y=scores,
        mode='lines+markers',
        marker=dict(
            size=10,
            color=colors,
            line=dict(width=2, color='white')
        ),
        line=dict(color='#2196F3', width=2),
        name='Risk Score'
    ))
    
    fig.update_layout(
        title="Risk Score Timeline",
        xaxis_title="Timestamp",
        yaxis_title="Risk Score (%)",
        yaxis=dict(range=[0, 100]),
        height=400,
        hovermode='x unified'
    )
    
    return fig

def create_issue_distribution(issues_by_type: Dict[str, int]) -> go.Figure:
    """
    Cria um gráfico de distribuição de issues
    
    Args:
        issues_by_type: Dict com contagem de issues por tipo
        
    Returns:
        Figura Plotly
    """
    if not issues_by_type:
        return go.Figure()
    
    labels = list(issues_by_type.keys())
    values = list(issues_by_type.values())
    
    fig = go.Figure(data=[go.Pie(
        labels=labels,
        values=values,
        hole=0.4,
        marker=dict(
            colors=px.colors.qualitative.Set3
        )
    )])
    
    fig.update_layout(
        title="Issues Distribution by Type",
        height=400
    )
    
    return fig

def create_severity_bar_chart(issues_by_severity: Dict[str, int]) -> go.Figure:
    """
    Cria um gráfico de barras de severidade
    
    Args:
        issues_by_severity: Dict com contagem de issues por severidade
        
    Returns:
        Figura Plotly
    """
    if not issues_by_severity:
        return go.Figure()
    
    # Ordenar por severidade
    severity_order = ["CRITICAL", "HIGH", "MEDIUM", "LOW", "MINIMAL"]
    severities = [s for s in severity_order if s in issues_by_severity]
    counts = [issues_by_severity[s] for s in severities]
    colors = [config.RISK_LEVELS[s]["color"] for s in severities]
    
    fig = go.Figure(data=[go.Bar(
        x=severities,
        y=counts,
        marker=dict(color=colors),
        text=counts,
        textposition='auto'
    )])
    
    fig.update_layout(
        title="Issues by Severity",
        xaxis_title="Severity Level",
        yaxis_title="Count",
        height=400
    )
    
    return fig

def create_comparison_chart(results: List[Dict[str, Any]], 
                           metric: str = "overall_score") -> go.Figure:
    """
    Cria um gráfico de comparação entre múltiplos resultados
    
    Args:
        results: Lista de resultados de análise
        metric: Métrica a comparar
        
    Returns:
        Figura Plotly
    """
    if not results:
        return go.Figure()
    
    labels = [f"Test {i+1}" for i in range(len(results))]
    values = [r.get(metric, 0) * 100 for r in results]
    risk_levels = [r.get('risk_level', 'MINIMAL') for r in results]
    colors = [config.RISK_LEVELS.get(level, {}).get('color', '#00FF00') 
             for level in risk_levels]
    
    fig = go.Figure(data=[go.Bar(
        x=labels,
        y=values,
        marker=dict(color=colors),
        text=[f"{v:.1f}%" for v in values],
        textposition='auto'
    )])
    
    fig.update_layout(
        title=f"Comparison: {metric.replace('_', ' ').title()}",
        xaxis_title="Test Case",
        yaxis_title="Score (%)",
        yaxis=dict(range=[0, 100]),
        height=400
    )
    
    return fig

def get_risk_badge_html(risk_level: str) -> str:
    """
    Retorna HTML para badge de risco
    
    Args:
        risk_level: Nível de risco
        
    Returns:
        HTML string
    """
    color = config.RISK_LEVELS.get(risk_level, {}).get('color', '#00FF00')
    
    return f"""
    <div style="
        display: inline-block;
        padding: 5px 15px;
        background-color: {color};
        color: white;
        border-radius: 20px;
        font-weight: bold;
        font-size: 14px;
        text-align: center;
        box-shadow: 0 2px 4px rgba(0,0,0,0.2);
    ">
        {risk_level}
    </div>
    """

def format_score_with_color(score: float) -> str:
    """
    Formata score com cor apropriada
    
    Args:
        score: Score (0-1)
        
    Returns:
        HTML string
    """
    percentage = score * 100
    
    # Determinar cor
    color = "#00FF00"
    for level, level_config in config.RISK_LEVELS.items():
        if score >= level_config["min"]:
            color = level_config["color"]
            break
    
    return f'<span style="color: {color}; font-weight: bold; font-size: 18px;">{percentage:.1f}%</span>'
