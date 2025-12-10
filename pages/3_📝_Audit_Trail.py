"""
Página de Trilha de Auditoria
"""
import streamlit as st
import sys
from pathlib import Path
from datetime import datetime, timedelta
import json

sys.path.insert(0, str(Path(__file__).parent.parent))

import config
from modules import TraceabilityManager

st.set_page_config(
    page_title="Audit Trail - AI Compliance GPT",
    page_icon="📝",
    layout="wide"
)

st.title("📝 Audit Trail")
st.markdown("Histórico completo de interações e análises de compliance")

# Inicializar traceability manager
if 'traceability_manager' not in st.session_state:
    st.session_state.traceability_manager = TraceabilityManager()

# Sidebar - Filtros
with st.sidebar:
    st.header("🔍 Filtros de Busca")
    
    # Período
    date_range = st.date_input(
        "Período",
        value=(datetime.now() - timedelta(days=7), datetime.now()),
        help="Selecione o período de busca"
    )
    
    if len(date_range) == 2:
        start_date = datetime.combine(date_range[0], datetime.min.time()).isoformat()
        end_date = datetime.combine(date_range[1], datetime.max.time()).isoformat()
    else:
        start_date = None
        end_date = None
    
    # Provedor
    provider = st.selectbox(
        "Provedor",
        options=["Todos", "openai", "anthropic", "google", "manual"]
    )
    
    # Tipo de análise
    analysis_type = st.selectbox(
        "Tipo de Análise",
        options=["Todos", "hallucination", "bias", "data_leakage", "ethical"]
    )
    
    # Nível de risco
    risk_level = st.selectbox(
        "Nível de Risco",
        options=["Todos", "MINIMAL", "LOW", "MEDIUM", "HIGH", "CRITICAL"]
    )
    
    st.markdown("---")
    
    # Opções de exportação
    st.subheader("📥 Exportação")
    export_format = st.radio("Formato", options=["JSON", "CSV"])

# Buscar dados
audit_trail = st.session_state.traceability_manager.get_audit_trail(
    start_date=start_date,
    end_date=end_date,
    provider=None if provider == "Todos" else provider,
    analysis_type=None if analysis_type == "Todos" else analysis_type,
    min_risk_level=None if risk_level == "Todos" else risk_level
)

# Estatísticas
st.header("📊 Estatísticas")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Total de Registros", len(audit_trail))

with col2:
    unique_interactions = len(set(r['interaction_id'] for r in audit_trail if r.get('interaction_id')))
    st.metric("Interações Únicas", unique_interactions)

with col3:
    if audit_trail:
        avg_score = sum(r.get('overall_score', 0) for r in audit_trail) / len(audit_trail)
        st.metric("Score Médio", f"{avg_score*100:.1f}%")
    else:
        st.metric("Score Médio", "N/A")

with col4:
    critical_count = sum(1 for r in audit_trail if r.get('risk_level') == 'CRITICAL')
    st.metric("Registros Críticos", critical_count)

st.markdown("---")

# Lista de registros
st.header("📋 Registros de Auditoria")

if audit_trail:
    # Paginação
    items_per_page = 10
    total_pages = (len(audit_trail) - 1) // items_per_page + 1
    
    page = st.number_input(
        "Página",
        min_value=1,
        max_value=total_pages,
        value=1,
        help=f"Total de {total_pages} página(s)"
    )
    
    start_idx = (page - 1) * items_per_page
    end_idx = start_idx + items_per_page
    page_records = audit_trail[start_idx:end_idx]
    
    # Exibir registros
    for i, record in enumerate(page_records):
        with st.expander(
            f"🔍 Registro #{start_idx + i + 1} - "
            f"{record.get('interaction_timestamp', 'N/A')[:19]} - "
            f"{record.get('analysis_type', 'N/A').replace('_', ' ').title()} - "
            f"Risco: {record.get('risk_level', 'N/A')}"
        ):
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.markdown("**📝 Informações da Interação**")
                st.write(f"**ID:** {record.get('interaction_id', 'N/A')}")
                st.write(f"**Timestamp:** {record.get('interaction_timestamp', 'N/A')}")
                st.write(f"**Provedor:** {record.get('provider', 'N/A')}")
                st.write(f"**Modelo:** {record.get('model', 'N/A')}")
                
                st.markdown("**💬 Prompt:**")
                st.info(record.get('prompt', 'N/A'))
                
                st.markdown("**🤖 Resposta:**")
                st.success(record.get('response', 'N/A'))
            
            with col2:
                st.markdown("**📊 Análise de Compliance**")
                if record.get('analysis_id'):
                    st.write(f"**Tipo:** {record.get('analysis_type', 'N/A').replace('_', ' ').title()}")
                    
                    score = record.get('overall_score', 0)
                    risk = record.get('risk_level', 'N/A')
                    color = config.RISK_LEVELS.get(risk, {}).get('color', '#00FF00')
                    
                    st.markdown(
                        f"**Score:** <span style='color: {color}; font-weight: bold; font-size: 18px;'>"
                        f"{score*100:.1f}%</span>",
                        unsafe_allow_html=True
                    )
                    
                    st.markdown(
                        f"**Risco:** <span style='background-color: {color}; color: white; "
                        f"padding: 5px 10px; border-radius: 5px; font-weight: bold;'>{risk}</span>",
                        unsafe_allow_html=True
                    )
                else:
                    st.info("Sem análise de compliance")
    
    # Botão de exportação
    st.markdown("---")
    col1, col2, col3 = st.columns([2, 1, 1])
    
    with col2:
        if st.button("📥 Exportar Resultados", type="primary", use_container_width=True):
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            
            if export_format == "JSON":
                export_path = config.REPORTS_DIR / f"audit_trail_{timestamp}.json"
                with open(export_path, 'w', encoding='utf-8') as f:
                    json.dump(audit_trail, f, indent=2, ensure_ascii=False)
            else:  # CSV
                import csv
                export_path = config.REPORTS_DIR / f"audit_trail_{timestamp}.csv"
                if audit_trail:
                    keys = audit_trail[0].keys()
                    with open(export_path, 'w', newline='', encoding='utf-8') as f:
                        writer = csv.DictWriter(f, fieldnames=keys)
                        writer.writeheader()
                        writer.writerows(audit_trail)
            
            st.success(f"✅ Exportado para: {export_path}")
    
    with col3:
        if st.button("🗑️ Limpar Filtros", use_container_width=True):
            st.rerun()

else:
    st.info("📭 Nenhum registro encontrado para os filtros selecionados")
    
    st.markdown("""
    **Dicas:**
    - Ajuste os filtros na barra lateral
    - Expanda o período de busca
    - Verifique se há interações registradas
    """)

# Informações adicionais
st.markdown("---")
with st.expander("ℹ️ Sobre a Trilha de Auditoria"):
    st.markdown("""
    ### 📝 Trilha de Auditoria
    
    A trilha de auditoria registra todas as interações com modelos de IA e suas respectivas análises de compliance.
    
    **Informações Registradas:**
    - ✅ Timestamp de cada interação
    - ✅ Provedor e modelo utilizados
    - ✅ Prompts e respostas
    - ✅ Análises de compliance realizadas
    - ✅ Scores e níveis de risco
    - ✅ Issues detectados
    
    **Funcionalidades:**
    - 🔍 Busca e filtragem avançada
    - 📊 Visualização detalhada de cada registro
    - 📥 Exportação em JSON ou CSV
    - 📈 Rastreabilidade completa
    
    **Compliance:**
    - Atende requisitos de auditoria
    - Permite rastreamento de decisões
    - Facilita investigações
    - Suporta relatórios regulatórios
    """)
