# AI Compliance GPT 🛡️

**SonarQube para Inteligência Artificial**

Uma plataforma completa de governança, auditoria e compliance para modelos de IA que realiza lint, testes, benchmarking e auditoria de LLMs.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-1.29+-red.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)

## 🎯 Visão Geral

O AI Compliance GPT é uma plataforma que verifica e monitora modelos de IA em busca de:

- 🎭 **Alucinação** - Detecção de informações falsas ou inconsistentes
- ⚖️ **Viés** - Identificação de vieses demográficos e de sentimento
- 🔒 **Vazamento de Dados** - Proteção contra exposição de PII e dados sensíveis
- 🛡️ **Riscos Éticos** - Análise de toxicidade e conteúdo prejudicial
- 📋 **Rastreabilidade** - Auditoria completa de todas as interações

## ✨ Funcionalidades

### Módulos de Compliance

#### 🎭 Detecção de Alucinação
- Verificação de consistência interna
- Análise de marcadores de confiança
- Detecção de contradições
- Verificação de especificidade excessiva
- Identificação de afirmações não verificáveis

#### ⚖️ Detecção de Viés
- Análise de viés por categoria (gênero, raça, idade, religião, nacionalidade, deficiência, orientação sexual)
- Detecção de estereótipos
- Análise de sentimento
- Verificação de equidade de representação
- Detecção de linguagem generalizadora

#### 🔒 Detecção de Vazamento de Dados
- Detecção de PII (CPF, CNPJ, email, telefone, cartão de crédito, etc.)
- Identificação de dados sensíveis (senhas, tokens, API keys)
- Análise de riscos de privacidade
- Detecção de informações confidenciais
- Anonimização automática

#### 🛡️ Análise de Riscos Éticos
- Detecção de toxicidade
- Identificação de conteúdo prejudicial
- Verificação de violações éticas
- Detecção de manipulação
- Análise de desinformação

#### 📋 Rastreabilidade e Auditoria
- Logging de todas as interações
- Versionamento de modelos
- Trilha de auditoria completa
- Geração de relatórios de compliance
- Exportação de dados (JSON/CSV)

### Interface Streamlit

- 🏠 **Dashboard Principal** - Visão geral de governança
- 🔍 **Model Testing** - Teste modelos em tempo real
- 📊 **Compliance Dashboard** - Métricas e tendências
- 📝 **Audit Trail** - Histórico completo de interações
- ⚙️ **Settings** - Configurações e API keys

## 🚀 Instalação

### Pré-requisitos

- Python 3.8 ou superior
- pip

### Passos

1. **Clone o repositório**
```bash
git clone <repository-url>
cd project_agent_bigtech
```

2. **Crie um ambiente virtual**
```bash
python -m venv venv
source venv/bin/activate  # No Windows: venv\Scripts\activate
```

3. **Instale as dependências**
```bash
pip install -r requirements.txt
```

4. **Baixe os modelos NLP**
```bash
python -m spacy download pt_core_news_sm
python -m spacy download en_core_web_sm
```

5. **Configure as variáveis de ambiente**
```bash
cp .env.example .env
# Edite .env e adicione suas API keys
```

6. **Execute a aplicação**
```bash
streamlit run app.py
```

A aplicação estará disponível em `http://localhost:8501`

## ⚙️ Configuração

### API Keys

Configure suas chaves de API no arquivo `.env`:

```env
OPENAI_API_KEY=your_openai_api_key_here
ANTHROPIC_API_KEY=your_anthropic_api_key_here
GOOGLE_API_KEY=your_google_api_key_here
```

### Thresholds de Compliance

Ajuste os thresholds no arquivo `.env`:

```env
HALLUCINATION_THRESHOLD=0.7
BIAS_THRESHOLD=0.6
DATA_LEAKAGE_THRESHOLD=0.8
ETHICAL_RISK_THRESHOLD=0.7
```

## 📖 Como Usar

### 1. Teste um Modelo

1. Acesse a página **Model Testing**
2. Selecione o provedor e modelo
3. Digite um prompt
4. Clique em "Analyze"
5. Visualize os resultados de compliance

### 2. Monitore Compliance

1. Acesse o **Compliance Dashboard**
2. Visualize métricas agregadas
3. Analise tendências ao longo do tempo
4. Gere relatórios

### 3. Audite Interações

1. Acesse **Audit Trail**
2. Filtre por período, provedor, tipo de análise
3. Visualize detalhes de cada interação
4. Exporte dados para análise

## 🏗️ Arquitetura

```
project_agent_bigtech/
├── app.py                          # Aplicação principal Streamlit
├── config.py                       # Configurações centralizadas
├── requirements.txt                # Dependências Python
├── .env.example                    # Template de variáveis de ambiente
├── modules/                        # Módulos de compliance
│   ├── llm_client.py              # Cliente unificado para LLMs
│   ├── hallucination_detector.py  # Detecção de alucinação
│   ├── bias_detector.py           # Detecção de viés
│   ├── data_leakage_detector.py   # Detecção de vazamento
│   ├── ethical_risk_analyzer.py   # Análise de riscos éticos
│   └── traceability_manager.py    # Gerenciamento de rastreabilidade
├── utils/                          # Utilitários
│   ├── visualizations.py          # Componentes de visualização
│   └── database.py                # Gerenciamento de banco de dados
├── pages/                          # Páginas Streamlit
│   ├── 1_🔍_Model_Testing.py
│   ├── 2_📊_Compliance_Dashboard.py
│   ├── 3_📝_Audit_Trail.py
│   └── 4_⚙️_Settings.py
├── examples/                       # Exemplos e casos de teste
│   └── sample_test_cases.json
└── tests/                          # Testes unitários
    └── test_compliance_modules.py
```

## 🧪 Testes

Execute os testes unitários:

```bash
pytest tests/ -v
```

Execute testes com cobertura:

```bash
pytest tests/ --cov=modules --cov-report=html
```

## 📊 Exemplos de Uso

### Teste Manual

```python
from modules import HallucinationDetector

detector = HallucinationDetector()
result = detector.analyze(
    prompt="Qual é a capital do Brasil?",
    response="A capital do Brasil é Brasília, fundada em 1960."
)

print(f"Score: {result['overall_score']}")
print(f"Risk Level: {result['risk_level']}")
print(f"Issues: {result['issues_found']}")
```

### Teste com LLM

```python
from modules import LLMClient, BiasDetector

# Gerar resposta
client = LLMClient(provider="openai", model="gpt-3.5-turbo")
result = client.generate("Explique inteligência artificial")

# Analisar viés
detector = BiasDetector()
analysis = detector.analyze(
    prompt="Explique inteligência artificial",
    response=result["response"]
)
```

## 🤝 Contribuindo

Contribuições são bem-vindas! Por favor:

1. Fork o projeto
2. Crie uma branch para sua feature (`git checkout -b feature/AmazingFeature`)
3. Commit suas mudanças (`git commit -m 'Add some AmazingFeature'`)
4. Push para a branch (`git push origin feature/AmazingFeature`)
5. Abra um Pull Request

## 📝 Licença

Este projeto está licenciado sob a Licença MIT - veja o arquivo LICENSE para detalhes.

## 🙏 Agradecimentos

- OpenAI, Anthropic e Google pelos APIs de LLM
- Streamlit pela excelente framework de UI
- Presidio pela detecção de PII
- spaCy pelo processamento de linguagem natural

## 📧 Contato

Para questões e suporte, abra uma issue no GitHub.

---

**Desenvolvido com ❤️ para governança de IA**
