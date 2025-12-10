"""
Página de Dashboard de Compliance
"""
import streamlit as st
import sys
from pathlib import Path
from datetime import datetime, timedelta

sys.path.insert(0, str(Path(__file__).parent.parent))

import config
from modules import TraceabilityManager
from utils import (
    create_timeline_chart,
    create_issue_distribution,
    create_severity_bar_chart,
    create_compliance_radar
)

st.set_page_config(
    page_title="Compliance Dashboard - AI Compliance GPT",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Compliance Dashboard")
st.markdown("Visualize métricas agregadas e tendências de compliance")

# Inicializar traceability manager
if 'traceability_manager' not in st.session_state:
    st.session_state.traceability_manager = TraceabilityManager()

# Sidebar - Filtros
with st.sidebar:
    st.header("🔍 Filtros")
    
    # Período
    period = st.selectbox(
        "Período",
        options=["Últimas 24h", "Última semana", "Último mês", "Todos"],
        index=3
    )
    
    # Calcular datas
    end_date = datetime.now().isoformat()
    if period == "Últimas 24h":
        start_date = (datetime.now() - timedelta(days=1)).isoformat()
    elif period == "Última semana":
        start_date = (datetime.now() - timedelta(weeks=1)).isoformat()
    elif period == "Último mês":
        start_date = (datetime.now() - timedelta(days=30)).isoformat()
    else:
        start_date = None
    
    # Provedor
    provider_filter = st.selectbox(
        "Provedor",
        options=["Todos", "openai", "anthropic", "google", "manual"]
    )
    
    # Tipo de análise
    analysis_filter = st.selectbox(
        "Tipo de Análise",
        options=["Todos", "hallucination", "bias", "data_leakage", "ethical"]
    )
    
    # Nível mínimo de risco
    min_risk = st.selectbox(
        "Nível Mínimo de Risco",
        options=["Todos", "LOW", "MEDIUM", "HIGH", "CRITICAL"]
    )

# Obter dados
summary = st.session_state.traceability_manager.get_compliance_summary(
    start_date=start_date,
    end_date=end_date
)

audit_trail = st.session_state.traceability_manager.get_audit_trail(
    start_date=start_date,
    end_date=end_date,
    provider=None if provider_filter == "Todos" else provider_filter,
    analysis_type=None if analysis_filter == "Todos" else analysis_filter,
    min_risk_level=None if min_risk == "Todos" else min_risk
)

# Métricas principais
st.header("📈 Métricas Principais")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Total de Interações",
        summary.get('total_interactions', 0),
        help="Número total de interações analisadas"
    )

with col2:
    total_analyses = sum(
        data['count'] 
        for data in summary.get('analyses_by_type', {}).values()
    )
    st.metric(
        "Total de Análises",
        total_analyses,
        help="Número total de análises de compliance realizadas"
    )

with col3:
    total_issues = sum(summary.get('issues_by_severity', {}).values())
    st.metric(
        "Issues Detectados",
        total_issues,
        help="Número total de issues detectados"
    )

with col4:
    critical_issues = summary.get('issues_by_severity', {}).get('CRITICAL', 0)
    st.metric(
        "Issues Críticos",
        critical_issues,
        delta=f"{critical_issues} críticos",
        delta_color="inverse",
        help="Número de issues críticos que requerem atenção imediata"
    )

st.markdown("---")

# Gráficos
col1, col2 = st.columns(2)

with col1:
    st.subheader("📊 Análises por Tipo")
    if summary.get('analyses_by_type'):
        analyses_data = summary['analyses_by_type']
        issue_dist = {
            analysis_type: data['count']
            for analysis_type, data in analyses_data.items()
        }
        fig = create_issue_distribution(issue_dist)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Nenhuma análise encontrada para o período selecionado")

with col2:
    st.subheader("⚠️ Issues por Severidade")
    if summary.get('issues_by_severity'):
        fig = create_severity_bar_chart(summary['issues_by_severity'])
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Nenhum issue encontrado para o período selecionado")

# Timeline
st.subheader("📈 Timeline de Riscos")
if audit_trail:
    fig = create_timeline_chart(audit_trail)
    st.plotly_chart(fig, use_container_width=True)
else:
    st.info("Nenhum dado disponível para o período selecionado")

# Scores médios por tipo
st.subheader("📊 Scores Médios por Tipo de Análise")
if summary.get('analyses_by_type'):
    scores = {
        analysis_type: data['avg_score']
        for analysis_type, data in summary['analyses_by_type'].items()
        if data['avg_score'] is not None
    }
    
    if scores:
        fig = create_compliance_radar(scores)
        st.plotly_chart(fig, use_container_width=True)
        
        # Tabela de scores
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**Scores Detalhados:**")
            for analysis_type, score in scores.items():
                risk_level = "MINIMAL"
                for level, level_config in config.RISK_LEVELS.items():
                    if score >= level_config["min"]:
                        risk_level = level
                        break
                
                color = config.RISK_LEVELS[risk_level]["color"]
                st.markdown(
                    f"- **{analysis_type.replace('_', ' ').title()}:** "
                    f"<span style='color: {color}; font-weight: bold;'>{score*100:.1f}%</span> "
                    f"({risk_level})",
                    unsafe_allow_html=True
                )
    else:
        st.info("Nenhum score disponível")
else:
    st.info("Nenhuma análise encontrada")

# Tabela de registros recentes
st.markdown("---")
st.subheader("📋 Registros Recentes")

if audit_trail:
    # Limitar a 20 registros mais recentes
    recent_records = audit_trail[:20]
    
    # Preparar dados para tabela
    table_data = []
    for record in recent_records:
        table_data.append({
            "Timestamp": record.get('interaction_timestamp', 'N/A')[:19],
            "Provedor": record.get('provider', 'N/A'),
            "Modelo": record.get('model', 'N/A'),
            "Análise": record.get('analysis_type', 'N/A').replace('_', ' ').title(),
            "Score": f"{record.get('overall_score', 0)*100:.1f}%",
            "Risco": record.get('risk_level', 'N/A')
        })
    
    st.dataframe(
        table_data,
        use_container_width=True,
        hide_index=True
    )
    
    # Botão de exportação
    if st.button("📥 Exportar Dados Completos"):
        export_path = config.REPORTS_DIR / f"audit_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        st.session_state.traceability_manager.export_audit_trail(
            filepath=str(export_path),
            format="json"
        )
        st.success(f"✅ Dados exportados para: {export_path}")
else:
    st.info("Nenhum registro encontrado para os filtros selecionados")

# Relatório de Compliance
st.markdown("---")
st.subheader("📄 Gerar Relatório de Compliance")

col1, col2 = st.columns([3, 1])

with col1:
    st.write("Gere um relatório completo de compliance para o período selecionado")

with col2:
    if st.button("📄 Gerar Relatório", type="primary", use_container_width=True):
        with st.spinner("Gerando relatório..."):
            report = st.session_state.traceability_manager.generate_compliance_report(
                report_type="compliance_summary",
                start_date=start_date,
                end_date=end_date
            )
            
            st.success("✅ Relatório gerado com sucesso!")
            
            with st.expander("📊 Ver Relatório"):
                st.json(report)
