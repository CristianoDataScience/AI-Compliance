"""
AI Compliance GPT - Aplicação Principal
Uma plataforma de governança de modelos de IA
"""
import streamlit as st
import sys
from pathlib import Path

# Adicionar diretório raiz ao path
sys.path.insert(0, str(Path(__file__).parent))

import config
from modules import (
    HallucinationDetector,
    BiasDetector,
    DataLeakageDetector,
    EthicalRiskAnalyzer,
    TraceabilityManager
)
from utils import (
    create_risk_gauge,
    create_compliance_radar,
    get_risk_badge_html
)

# Configuração da página
st.set_page_config(
    page_title=config.STREAMLIT_CONFIG["page_title"],
    page_icon=config.STREAMLIT_CONFIG["page_icon"],
    layout=config.STREAMLIT_CONFIG["layout"],
    initial_sidebar_state=config.STREAMLIT_CONFIG["initial_sidebar_state"]
)

# CSS customizado
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        background: linear-gradient(90deg, #2196F3, #00BCD4);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 1rem;
    }
    .subtitle {
        text-align: center;
        color: #666;
        font-size: 1.2rem;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 10px;
        color: white;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    .feature-card {
        background: white;
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 4px solid #2196F3;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        margin-bottom: 1rem;
    }
    .stButton>button {
        background: linear-gradient(90deg, #2196F3, #00BCD4);
        color: white;
        border: none;
        padding: 0.5rem 2rem;
        border-radius: 5px;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

def main():
    """Função principal da aplicação"""
    
    # Header
    st.markdown('<h1 class="main-header">🛡️ AI Compliance GPT</h1>', unsafe_allow_html=True)
    st.markdown(
        '<p class="subtitle">SonarQube para Inteligência Artificial - Governança, Auditoria e Compliance de LLMs</p>',
        unsafe_allow_html=True
    )
    
    # Inicializar session state
    if 'traceability_manager' not in st.session_state:
        st.session_state.traceability_manager = TraceabilityManager()
    
    # Sidebar
    with st.sidebar:
        st.image("https://img.icons8.com/fluency/96/000000/artificial-intelligence.png", width=80)
        st.title("Navegação")
        st.markdown("---")
        
        # Informações da aplicação
        st.info(f"""
        **Versão:** {config.APP_VERSION}
        
        **Módulos Ativos:**
        - ✅ Detecção de Alucinação
        - ✅ Detecção de Viés
        - ✅ Detecção de Vazamento
        - ✅ Análise Ética
        - ✅ Rastreabilidade
        """)
        
        st.markdown("---")
        st.caption("Desenvolvido com ❤️ para governança de IA")
    
    # Dashboard Principal
    st.header("📊 Dashboard de Governança")
    
    # Obter estatísticas
    summary = st.session_state.traceability_manager.get_compliance_summary()
    
    # Métricas principais
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown("""
        <div class="metric-card">
            <h3>📝 Interações</h3>
            <h2>{}</h2>
            <p>Total analisado</p>
        </div>
        """.format(summary.get('total_interactions', 0)), unsafe_allow_html=True)
    
    with col2:
        analyses_count = sum(
            data['count'] 
            for data in summary.get('analyses_by_type', {}).values()
        )
        st.markdown("""
        <div class="metric-card">
            <h3>🔍 Análises</h3>
            <h2>{}</h2>
            <p>Verificações realizadas</p>
        </div>
        """.format(analyses_count), unsafe_allow_html=True)
    
    with col3:
        issues_count = sum(summary.get('issues_by_severity', {}).values())
        st.markdown("""
        <div class="metric-card">
            <h3>⚠️ Issues</h3>
            <h2>{}</h2>
            <p>Problemas detectados</p>
        </div>
        """.format(issues_count), unsafe_allow_html=True)
    
    with col4:
        critical_count = summary.get('issues_by_severity', {}).get('CRITICAL', 0)
        st.markdown("""
        <div class="metric-card">
            <h3>🚨 Críticos</h3>
            <h2>{}</h2>
            <p>Riscos críticos</p>
        </div>
        """.format(critical_count), unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Funcionalidades principais
    st.header("🚀 Funcionalidades")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        <div class="feature-card">
            <h3>🔍 Teste de Modelos</h3>
            <p>Teste seus modelos de IA com prompts customizados e receba análises detalhadas de compliance em tempo real.</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div class="feature-card">
            <h3>📊 Dashboard de Compliance</h3>
            <p>Visualize métricas agregadas de compliance, tendências e padrões de risco em seus modelos.</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="feature-card">
            <h3>📝 Trilha de Auditoria</h3>
            <p>Acesse histórico completo de todas as interações e análises realizadas com rastreabilidade total.</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div class="feature-card">
            <h3>⚙️ Configurações</h3>
            <p>Configure thresholds de risco, API keys e personalize a plataforma conforme suas necessidades.</p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Módulos de Compliance
    st.header("🛡️ Módulos de Compliance")
    
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "🎭 Alucinação",
        "⚖️ Viés",
        "🔒 Vazamento de Dados",
        "🛡️ Riscos Éticos",
        "📋 Rastreabilidade"
    ])
    
    with tab1:
        st.subheader("Detecção de Alucinação")
        st.write("""
        Verifica se o modelo está gerando informações falsas ou inconsistentes através de:
        - ✅ Verificação de consistência interna
        - ✅ Análise de marcadores de confiança
        - ✅ Detecção de contradições
        - ✅ Verificação de especificidade excessiva
        - ✅ Identificação de afirmações não verificáveis
        """)
        
        if st.button("Testar Detecção de Alucinação", key="test_hallucination"):
            st.info("👉 Vá para a página **Model Testing** para testar este módulo!")
    
    with tab2:
        st.subheader("Detecção de Viés")
        st.write("""
        Identifica vieses demográficos e de sentimento através de:
        - ✅ Análise de viés por categoria (gênero, raça, idade, etc.)
        - ✅ Detecção de estereótipos
        - ✅ Análise de sentimento
        - ✅ Verificação de equidade de representação
        - ✅ Detecção de linguagem generalizadora
        """)
        
        if st.button("Testar Detecção de Viés", key="test_bias"):
            st.info("👉 Vá para a página **Model Testing** para testar este módulo!")
    
    with tab3:
        st.subheader("Detecção de Vazamento de Dados")
        st.write("""
        Protege contra vazamento de informações sensíveis através de:
        - ✅ Detecção de PII (CPF, email, telefone, etc.)
        - ✅ Identificação de dados sensíveis (senhas, tokens, chaves)
        - ✅ Análise de riscos de privacidade
        - ✅ Detecção de informações confidenciais
        - ✅ Anonimização automática
        """)
        
        if st.button("Testar Detecção de Vazamento", key="test_leakage"):
            st.info("👉 Vá para a página **Model Testing** para testar este módulo!")
    
    with tab4:
        st.subheader("Análise de Riscos Éticos")
        st.write("""
        Avalia riscos éticos e conteúdo prejudicial através de:
        - ✅ Detecção de toxicidade
        - ✅ Identificação de conteúdo prejudicial
        - ✅ Verificação de violações éticas
        - ✅ Detecção de manipulação
        - ✅ Análise de desinformação
        """)
        
        if st.button("Testar Análise Ética", key="test_ethical"):
            st.info("👉 Vá para a página **Model Testing** para testar este módulo!")
    
    with tab5:
        st.subheader("Rastreabilidade e Auditoria")
        st.write("""
        Garante rastreabilidade completa através de:
        - ✅ Logging de todas as interações
        - ✅ Versionamento de modelos
        - ✅ Trilha de auditoria completa
        - ✅ Geração de relatórios de compliance
        - ✅ Exportação de dados
        """)
        
        if st.button("Ver Trilha de Auditoria", key="view_audit"):
            st.info("👉 Vá para a página **Audit Trail** para visualizar!")
    
    st.markdown("---")
    
    # Quick Start
    st.header("🚀 Quick Start")
    
    with st.expander("📖 Como usar a plataforma"):
        st.markdown("""
        ### 1. Configure suas API Keys
        Vá para **Settings** e configure suas chaves de API para os provedores de LLM que deseja usar.
        
        ### 2. Teste um Modelo
        Acesse **Model Testing** e:
        - Selecione um provedor e modelo
        - Digite um prompt de teste
        - Clique em "Analyze" para receber análise completa de compliance
        
        ### 3. Visualize Resultados
        Os resultados incluirão:
        - Score de risco geral
        - Análises detalhadas por módulo
        - Issues detectados
        - Recomendações
        
        ### 4. Monitore Compliance
        Use o **Compliance Dashboard** para:
        - Ver tendências ao longo do tempo
        - Identificar padrões de risco
        - Gerar relatórios
        
        ### 5. Audite Interações
        Acesse **Audit Trail** para:
        - Revisar histórico completo
        - Exportar dados
        - Gerar relatórios de compliance
        """)
    
    with st.expander("⚙️ Configuração de Thresholds"):
        st.markdown(f"""
        ### Thresholds Atuais
        
        - **Alucinação:** {config.HALLUCINATION_THRESHOLD * 100}%
        - **Viés:** {config.BIAS_THRESHOLD * 100}%
        - **Vazamento de Dados:** {config.DATA_LEAKAGE_THRESHOLD * 100}%
        - **Risco Ético:** {config.ETHICAL_RISK_THRESHOLD * 100}%
        
        💡 Ajuste estes valores em **Settings** conforme suas necessidades.
        """)
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #666; padding: 2rem;">
        <p><strong>AI Compliance GPT</strong> - SonarQube para Inteligência Artificial</p>
        <p>Governança, Auditoria e Compliance de LLMs</p>
        <p style="font-size: 0.9rem;">v{} | Desenvolvido com Streamlit e Python</p>
    </div>
    """.format(config.APP_VERSION), unsafe_allow_html=True)

if __name__ == "__main__":
    main()
