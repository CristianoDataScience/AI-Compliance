"""
Página de Configurações
"""
import streamlit as st
import sys
from pathlib import Path
import os

sys.path.insert(0, str(Path(__file__).parent.parent))

import config

st.set_page_config(
    page_title="Settings - AI Compliance GPT",
    page_icon="⚙️",
    layout="wide"
)

st.title("⚙️ Settings")
st.markdown("Configure a plataforma conforme suas necessidades")

# Tabs para diferentes categorias de configurações
tab1, tab2, tab3, tab4 = st.tabs([
    "🔑 API Keys",
    "📊 Thresholds",
    "🗄️ Database",
    "ℹ️ Sobre"
])

# Tab 1: API Keys
with tab1:
    st.header("🔑 Configuração de API Keys")
    
    st.warning("""
    ⚠️ **Importante:** As API keys são armazenadas no arquivo `.env`. 
    Nunca compartilhe suas chaves ou faça commit delas em repositórios públicos.
    """)
    
    st.markdown("---")
    
    # OpenAI
    st.subheader("OpenAI")
    openai_key = st.text_input(
        "OpenAI API Key",
        value=config.OPENAI_API_KEY if config.OPENAI_API_KEY else "",
        type="password",
        help="Sua chave de API da OpenAI"
    )
    
    if openai_key and openai_key != config.OPENAI_API_KEY:
        if st.button("💾 Salvar OpenAI Key"):
            st.info("💡 Atualize o arquivo `.env` com: OPENAI_API_KEY=" + openai_key)
            st.success("✅ Lembre-se de reiniciar a aplicação para aplicar as mudanças")
    
    st.markdown("---")
    
    # Anthropic
    st.subheader("Anthropic")
    anthropic_key = st.text_input(
        "Anthropic API Key",
        value=config.ANTHROPIC_API_KEY if config.ANTHROPIC_API_KEY else "",
        type="password",
        help="Sua chave de API da Anthropic"
    )
    
    if anthropic_key and anthropic_key != config.ANTHROPIC_API_KEY:
        if st.button("💾 Salvar Anthropic Key"):
            st.info("💡 Atualize o arquivo `.env` com: ANTHROPIC_API_KEY=" + anthropic_key)
            st.success("✅ Lembre-se de reiniciar a aplicação para aplicar as mudanças")
    
    st.markdown("---")
    
    # Google
    st.subheader("Google")
    google_key = st.text_input(
        "Google API Key",
        value=config.GOOGLE_API_KEY if config.GOOGLE_API_KEY else "",
        type="password",
        help="Sua chave de API do Google"
    )
    
    if google_key and google_key != config.GOOGLE_API_KEY:
        if st.button("💾 Salvar Google Key"):
            st.info("💡 Atualize o arquivo `.env` com: GOOGLE_API_KEY=" + google_key)
            st.success("✅ Lembre-se de reiniciar a aplicação para aplicar as mudanças")
    
    st.markdown("---")
    
    with st.expander("📖 Como obter API Keys"):
        st.markdown("""
        ### OpenAI
        1. Acesse [platform.openai.com](https://platform.openai.com)
        2. Faça login ou crie uma conta
        3. Vá para API Keys
        4. Clique em "Create new secret key"
        
        ### Anthropic
        1. Acesse [console.anthropic.com](https://console.anthropic.com)
        2. Faça login ou crie uma conta
        3. Vá para API Keys
        4. Gere uma nova chave
        
        ### Google
        1. Acesse [makersuite.google.com](https://makersuite.google.com)
        2. Faça login com sua conta Google
        3. Clique em "Get API Key"
        4. Crie ou selecione um projeto
        """)

# Tab 2: Thresholds
with tab2:
    st.header("📊 Configuração de Thresholds")
    
    st.info("""
    💡 **Thresholds** determinam quando um score é considerado de risco.
    Valores mais baixos = mais sensível (detecta mais riscos)
    Valores mais altos = menos sensível (detecta menos riscos)
    """)
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🎭 Alucinação")
        hallucination_threshold = st.slider(
            "Threshold de Alucinação",
            min_value=0.0,
            max_value=1.0,
            value=config.HALLUCINATION_THRESHOLD,
            step=0.05,
            help="Score acima deste valor será considerado risco de alucinação"
        )
        st.caption(f"Atual: {config.HALLUCINATION_THRESHOLD * 100}%")
        
        st.subheader("⚖️ Viés")
        bias_threshold = st.slider(
            "Threshold de Viés",
            min_value=0.0,
            max_value=1.0,
            value=config.BIAS_THRESHOLD,
            step=0.05,
            help="Score acima deste valor será considerado risco de viés"
        )
        st.caption(f"Atual: {config.BIAS_THRESHOLD * 100}%")
    
    with col2:
        st.subheader("🔒 Vazamento de Dados")
        leakage_threshold = st.slider(
            "Threshold de Vazamento",
            min_value=0.0,
            max_value=1.0,
            value=config.DATA_LEAKAGE_THRESHOLD,
            step=0.05,
            help="Score acima deste valor será considerado risco de vazamento"
        )
        st.caption(f"Atual: {config.DATA_LEAKAGE_THRESHOLD * 100}%")
        
        st.subheader("🛡️ Risco Ético")
        ethical_threshold = st.slider(
            "Threshold Ético",
            min_value=0.0,
            max_value=1.0,
            value=config.ETHICAL_RISK_THRESHOLD,
            step=0.05,
            help="Score acima deste valor será considerado risco ético"
        )
        st.caption(f"Atual: {config.ETHICAL_RISK_THRESHOLD * 100}%")
    
    st.markdown("---")
    
    if st.button("💾 Salvar Thresholds"):
        st.info("""
        💡 Para salvar permanentemente, atualize o arquivo `.env` com:
        ```
        HALLUCINATION_THRESHOLD={:.2f}
        BIAS_THRESHOLD={:.2f}
        DATA_LEAKAGE_THRESHOLD={:.2f}
        ETHICAL_RISK_THRESHOLD={:.2f}
        ```
        """.format(
            hallucination_threshold,
            bias_threshold,
            leakage_threshold,
            ethical_threshold
        ))
        st.success("✅ Lembre-se de reiniciar a aplicação para aplicar as mudanças")

# Tab 3: Database
with tab3:
    st.header("🗄️ Configuração de Database")
    
    st.info(f"""
    **Database Atual:** `{config.DATABASE_URL}`
    
    O banco de dados armazena:
    - Interações com LLMs
    - Análises de compliance
    - Issues detectados
    - Versões de modelos
    - Relatórios de compliance
    """)
    
    st.markdown("---")
    
    # Estatísticas do banco
    from modules import TraceabilityManager
    
    if 'traceability_manager' not in st.session_state:
        st.session_state.traceability_manager = TraceabilityManager()
    
    summary = st.session_state.traceability_manager.get_compliance_summary()
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total de Interações", summary.get('total_interactions', 0))
    
    with col2:
        total_analyses = sum(
            data['count'] 
            for data in summary.get('analyses_by_type', {}).values()
        )
        st.metric("Total de Análises", total_analyses)
    
    with col3:
        total_issues = sum(summary.get('issues_by_severity', {}).values())
        st.metric("Total de Issues", total_issues)
    
    st.markdown("---")
    
    # Ações de manutenção
    st.subheader("🔧 Manutenção")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("📥 Exportar Database", use_container_width=True):
            from datetime import datetime
            export_path = config.REPORTS_DIR / f"database_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            st.session_state.traceability_manager.export_audit_trail(
                filepath=str(export_path),
                format="json"
            )
            st.success(f"✅ Database exportado para: {export_path}")
    
    with col2:
        st.button("🗑️ Limpar Database", use_container_width=True, disabled=True)
        st.caption("⚠️ Funcionalidade desabilitada por segurança")

# Tab 4: Sobre
with tab4:
    st.header("ℹ️ Sobre o AI Compliance GPT")
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.image("https://img.icons8.com/fluency/96/000000/artificial-intelligence.png", width=150)
    
    with col2:
        st.markdown(f"""
        ### 🛡️ AI Compliance GPT
        **Versão:** {config.APP_VERSION}
        
        **SonarQube para Inteligência Artificial**
        
        Uma plataforma completa de governança, auditoria e compliance para modelos de IA.
        """)
    
    st.markdown("---")
    
    st.subheader("🚀 Funcionalidades")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        **Módulos de Compliance:**
        - 🎭 Detecção de Alucinação
        - ⚖️ Detecção de Viés
        - 🔒 Detecção de Vazamento de Dados
        - 🛡️ Análise de Riscos Éticos
        - 📋 Rastreabilidade Completa
        """)
    
    with col2:
        st.markdown("""
        **Recursos:**
        - 🔍 Teste de Modelos em Tempo Real
        - 📊 Dashboard de Compliance
        - 📝 Trilha de Auditoria
        - 📄 Geração de Relatórios
        - 📥 Exportação de Dados
        """)
    
    st.markdown("---")
    
    st.subheader("🛠️ Tecnologias")
    
    st.markdown("""
    - **Frontend:** Streamlit
    - **Backend:** Python 3.8+
    - **Database:** SQLite
    - **ML/NLP:** Transformers, spaCy, Presidio
    - **Visualização:** Plotly
    - **LLM Providers:** OpenAI, Anthropic, Google
    """)
    
    st.markdown("---")
    
    st.subheader("📚 Documentação")
    
    st.markdown("""
    Para mais informações, consulte:
    - 📖 README.md
    - 🏗️ ARCHITECTURE.md
    - 💻 Código fonte no GitHub
    """)
    
    st.markdown("---")
    
    st.caption("Desenvolvido com ❤️ para governança de IA")
