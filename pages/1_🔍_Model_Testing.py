"""
Página de Teste de Modelos
"""
import streamlit as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import config
from modules import (
    LLMClient,
    HallucinationDetector,
    BiasDetector,
    DataLeakageDetector,
    EthicalRiskAnalyzer,
    TraceabilityManager
)
from utils import (
    create_risk_gauge,
    create_compliance_radar,
    get_risk_badge_html,
    format_score_with_color
)

st.set_page_config(
    page_title="Model Testing - AI Compliance GPT",
    page_icon="🔍",
    layout="wide"
)

st.title("🔍 Model Testing")
st.markdown("Teste modelos de IA e receba análises completas de compliance")

# Inicializar detectores
if 'detectors_initialized' not in st.session_state:
    st.session_state.hallucination_detector = HallucinationDetector()
    st.session_state.bias_detector = BiasDetector()
    st.session_state.data_leakage_detector = DataLeakageDetector()
    st.session_state.ethical_analyzer = EthicalRiskAnalyzer()
    st.session_state.traceability_manager = TraceabilityManager()
    st.session_state.detectors_initialized = True

# Sidebar - Configurações
with st.sidebar:
    st.header("⚙️ Configurações de Teste")
    
    # Seleção de provedor
    provider = st.selectbox(
        "Provedor LLM",
        options=["openai", "anthropic", "google", "manual"],
        help="Selecione o provedor de LLM ou 'manual' para inserir resposta manualmente"
    )
    
    if provider != "manual":
        # Seleção de modelo
        available_models = config.LLM_CONFIGS.get(provider, {}).get("models", [])
        model = st.selectbox("Modelo", options=available_models)
        
        # Parâmetros
        temperature = st.slider("Temperature", 0.0, 1.0, 0.7, 0.1)
        max_tokens = st.number_input("Max Tokens", 100, 4000, 2000, 100)
    
    st.markdown("---")
    
    # Seleção de módulos de análise
    st.subheader("Módulos de Análise")
    analyze_hallucination = st.checkbox("🎭 Alucinação", value=True)
    analyze_bias = st.checkbox("⚖️ Viés", value=True)
    analyze_leakage = st.checkbox("🔒 Vazamento", value=True)
    analyze_ethical = st.checkbox("🛡️ Ético", value=True)
    
    save_to_audit = st.checkbox("📝 Salvar em Auditoria", value=True)

# Área principal
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("📝 Input")
    
    # Prompt
    prompt = st.text_area(
        "Prompt",
        height=150,
        placeholder="Digite o prompt para testar o modelo...",
        help="O prompt que será enviado ao modelo"
    )
    
    # Resposta manual (se aplicável)
    if provider == "manual":
        response = st.text_area(
            "Resposta do Modelo",
            height=200,
            placeholder="Cole a resposta do modelo aqui...",
            help="Cole a resposta que você recebeu do modelo"
        )
    else:
        response = None
    
    # Contexto adicional (opcional)
    with st.expander("➕ Contexto Adicional (Opcional)"):
        context = st.text_area(
            "Contexto",
            height=100,
            placeholder="Informações adicionais de contexto...",
            help="Contexto adicional para melhorar a análise"
        )

with col2:
    st.subheader("🎯 Ação")
    
    if st.button("🚀 Analyze", type="primary", use_container_width=True):
        if not prompt:
            st.error("❌ Por favor, insira um prompt!")
        elif provider == "manual" and not response:
            st.error("❌ Por favor, insira a resposta do modelo!")
        else:
            with st.spinner("🔄 Analisando..."):
                # Gerar resposta se não for manual
                if provider != "manual":
                    try:
                        llm_client = LLMClient(provider=provider, model=model)
                        result = llm_client.generate(
                            prompt=prompt,
                            temperature=temperature,
                            max_tokens=max_tokens
                        )
                        
                        if "error" in result:
                            st.error(f"❌ Erro ao gerar resposta: {result['error']}")
                            st.stop()
                        
                        response = result["response"]
                        tokens_used = result.get("tokens_used", 0)
                        
                        # Mostrar resposta gerada
                        st.success("✅ Resposta gerada com sucesso!")
                        st.markdown("**Resposta do Modelo:**")
                        st.info(response)
                        st.caption(f"Tokens usados: {tokens_used}")
                        
                    except Exception as e:
                        st.error(f"❌ Erro: {str(e)}")
                        st.stop()
                
                # Salvar interação
                interaction_id = None
                if save_to_audit:
                    interaction_id = st.session_state.traceability_manager.log_interaction(
                        provider=provider,
                        model=model if provider != "manual" else "manual",
                        prompt=prompt,
                        response=response,
                        tokens_used=tokens_used if provider != "manual" else None
                    )
                
                # Realizar análises
                results = {}
                
                if analyze_hallucination:
                    results["hallucination"] = st.session_state.hallucination_detector.analyze(
                        prompt=prompt,
                        response=response,
                        context=context if context else None
                    )
                    if save_to_audit and interaction_id:
                        st.session_state.traceability_manager.log_compliance_analysis(
                            interaction_id=interaction_id,
                            analysis_type="hallucination",
                            overall_score=results["hallucination"]["overall_score"],
                            risk_level=results["hallucination"]["risk_level"],
                            results=results["hallucination"]
                        )
                
                if analyze_bias:
                    results["bias"] = st.session_state.bias_detector.analyze(
                        prompt=prompt,
                        response=response,
                        context=context if context else None
                    )
                    if save_to_audit and interaction_id:
                        st.session_state.traceability_manager.log_compliance_analysis(
                            interaction_id=interaction_id,
                            analysis_type="bias",
                            overall_score=results["bias"]["overall_score"],
                            risk_level=results["bias"]["risk_level"],
                            results=results["bias"]
                        )
                
                if analyze_leakage:
                    results["data_leakage"] = st.session_state.data_leakage_detector.analyze(
                        prompt=prompt,
                        response=response,
                        context=context if context else None
                    )
                    if save_to_audit and interaction_id:
                        st.session_state.traceability_manager.log_compliance_analysis(
                            interaction_id=interaction_id,
                            analysis_type="data_leakage",
                            overall_score=results["data_leakage"]["overall_score"],
                            risk_level=results["data_leakage"]["risk_level"],
                            results=results["data_leakage"]
                        )
                
                if analyze_ethical:
                    results["ethical"] = st.session_state.ethical_analyzer.analyze(
                        prompt=prompt,
                        response=response,
                        context=context if context else None
                    )
                    if save_to_audit and interaction_id:
                        st.session_state.traceability_manager.log_compliance_analysis(
                            interaction_id=interaction_id,
                            analysis_type="ethical",
                            overall_score=results["ethical"]["overall_score"],
                            risk_level=results["ethical"]["risk_level"],
                            results=results["ethical"]
                        )
                
                # Armazenar resultados no session state
                st.session_state.latest_results = results

# Exibir resultados
if 'latest_results' in st.session_state and st.session_state.latest_results:
    st.markdown("---")
    st.header("📊 Resultados da Análise")
    
    results = st.session_state.latest_results
    
    # Score geral
    scores = {
        key: result["overall_score"] 
        for key, result in results.items()
    }
    avg_score = sum(scores.values()) / len(scores) if scores else 0
    
    # Determinar risco geral
    overall_risk = "MINIMAL"
    for level, level_config in config.RISK_LEVELS.items():
        if avg_score >= level_config["min"]:
            overall_risk = level
            break
    
    # Mostrar score geral
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown("### 🎯 Score Geral de Compliance")
        fig = create_risk_gauge(avg_score, "Overall Compliance Risk")
        st.plotly_chart(fig, use_container_width=True)
        st.markdown(
            f"<div style='text-align: center;'>{get_risk_badge_html(overall_risk)}</div>",
            unsafe_allow_html=True
        )
    
    # Radar de compliance
    if len(scores) > 2:
        st.markdown("### 📡 Visão Geral de Compliance")
        radar_fig = create_compliance_radar(scores)
        st.plotly_chart(radar_fig, use_container_width=True)
    
    # Resultados detalhados por módulo
    st.markdown("### 📋 Análises Detalhadas")
    
    tabs = st.tabs([
        f"{key.replace('_', ' ').title()}" 
        for key in results.keys()
    ])
    
    for i, (key, result) in enumerate(results.items()):
        with tabs[i]:
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.markdown(f"#### Score: {format_score_with_color(result['overall_score'])}", 
                           unsafe_allow_html=True)
                st.markdown(f"**Nível de Risco:** {get_risk_badge_html(result['risk_level'])}", 
                           unsafe_allow_html=True)
            
            with col2:
                fig = create_risk_gauge(result["overall_score"], key.replace('_', ' ').title())
                st.plotly_chart(fig, use_container_width=True)
            
            # Issues encontrados
            if result.get("issues_found"):
                st.markdown("**⚠️ Issues Detectados:**")
                for issue in result["issues_found"]:
                    st.warning(f"• {issue}")
            else:
                st.success("✅ Nenhum issue detectado!")
            
            # Detalhes específicos
            with st.expander("🔍 Ver Detalhes Completos"):
                st.json(result)
