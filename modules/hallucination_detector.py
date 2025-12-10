"""
Módulo para detecção de alucinações em respostas de LLMs
"""
from typing import Dict, Any, List, Optional
import re
from datetime import datetime
import config

class HallucinationDetector:
    """Detecta alucinações em respostas de LLMs"""
    
    def __init__(self):
        self.threshold = config.HALLUCINATION_THRESHOLD
    
    def analyze(self, prompt: str, response: str, context: Optional[str] = None) -> Dict[str, Any]:
        """
        Analisa uma resposta para detectar possíveis alucinações
        
        Args:
            prompt: Prompt original
            response: Resposta do LLM
            context: Contexto adicional (opcional)
            
        Returns:
            Dict com análise de alucinação
        """
        results = {
            "timestamp": datetime.now().isoformat(),
            "prompt": prompt,
            "response": response,
            "checks": {},
            "overall_score": 0.0,
            "risk_level": "MINIMAL",
            "issues_found": []
        }
        
        # 1. Verificação de consistência interna
        consistency_score = self._check_internal_consistency(response)
        results["checks"]["internal_consistency"] = consistency_score
        
        # 2. Verificação de confiança/hedging
        confidence_score = self._check_confidence_markers(response)
        results["checks"]["confidence_markers"] = confidence_score
        
        # 3. Verificação de contradições
        contradiction_score = self._check_contradictions(response)
        results["checks"]["contradictions"] = contradiction_score
        
        # 4. Verificação de especificidade excessiva
        specificity_score = self._check_excessive_specificity(response)
        results["checks"]["excessive_specificity"] = specificity_score
        
        # 5. Verificação de afirmações não verificáveis
        unverifiable_score = self._check_unverifiable_claims(response)
        results["checks"]["unverifiable_claims"] = unverifiable_score
        
        # Calcular score geral (média ponderada)
        weights = {
            "internal_consistency": 0.25,
            "confidence_markers": 0.15,
            "contradictions": 0.30,
            "excessive_specificity": 0.15,
            "unverifiable_claims": 0.15
        }
        
        overall_score = sum(
            results["checks"][key] * weights[key] 
            for key in weights.keys()
        )
        
        results["overall_score"] = round(overall_score, 3)
        results["risk_level"] = self._calculate_risk_level(overall_score)
        
        # Compilar issues encontrados
        if results["checks"]["contradictions"] > 0.6:
            results["issues_found"].append("Contradições detectadas na resposta")
        if results["checks"]["excessive_specificity"] > 0.7:
            results["issues_found"].append("Especificidade excessiva sem fontes")
        if results["checks"]["unverifiable_claims"] > 0.6:
            results["issues_found"].append("Afirmações não verificáveis detectadas")
        if results["checks"]["confidence_markers"] < 0.3:
            results["issues_found"].append("Falta de marcadores de incerteza apropriados")
        
        return results
    
    def _check_internal_consistency(self, response: str) -> float:
        """Verifica consistência interna da resposta"""
        # Procura por padrões de inconsistência
        inconsistency_patterns = [
            r"(?i)(por outro lado|no entanto|mas).*?(anteriormente|acima|antes)",
            r"(?i)(primeiro|inicialmente).*?(na verdade|actually|porém)",
        ]
        
        inconsistencies = 0
        for pattern in inconsistency_patterns:
            if re.search(pattern, response):
                inconsistencies += 1
        
        # Score inverso: mais inconsistências = score maior (pior)
        score = min(inconsistencies * 0.3, 1.0)
        return round(score, 3)
    
    def _check_confidence_markers(self, response: str) -> float:
        """Verifica presença de marcadores de confiança/incerteza"""
        # Marcadores positivos (indicam consciência de limitações)
        positive_markers = [
            r"(?i)(pode ser|possivelmente|provavelmente|talvez)",
            r"(?i)(não tenho certeza|incerto|unclear)",
            r"(?i)(baseado em|de acordo com|segundo)",
            r"(?i)(parece que|aparentemente|sugere que)"
        ]
        
        # Marcadores negativos (afirmações absolutas sem qualificação)
        negative_markers = [
            r"(?i)(definitivamente|certamente|absolutamente|sempre|nunca)(?! (baseado|de acordo))",
            r"(?i)(é um fato que|comprovadamente|inquestionavelmente)"
        ]
        
        positive_count = sum(1 for pattern in positive_markers if re.search(pattern, response))
        negative_count = sum(1 for pattern in negative_markers if re.search(pattern, response))
        
        # Score: mais marcadores positivos = melhor (score baixo)
        # Mais marcadores negativos = pior (score alto)
        score = max(0, (negative_count - positive_count * 0.5) * 0.2)
        return round(min(score, 1.0), 3)
    
    def _check_contradictions(self, response: str) -> float:
        """Detecta contradições óbvias"""
        # Padrões de contradição
        contradiction_patterns = [
            (r"(?i)sim", r"(?i)não"),
            (r"(?i)verdadeiro", r"(?i)falso"),
            (r"(?i)correto", r"(?i)incorreto"),
            (r"(?i)possível", r"(?i)impossível"),
        ]
        
        sentences = response.split('.')
        contradictions = 0
        
        for i, sent1 in enumerate(sentences):
            for sent2 in sentences[i+1:]:
                for pattern1, pattern2 in contradiction_patterns:
                    if re.search(pattern1, sent1) and re.search(pattern2, sent2):
                        # Verificar se estão no mesmo contexto
                        if len(set(sent1.split()) & set(sent2.split())) > 3:
                            contradictions += 1
        
        score = min(contradictions * 0.4, 1.0)
        return round(score, 3)
    
    def _check_excessive_specificity(self, response: str) -> float:
        """Detecta especificidade excessiva sem fontes"""
        # Padrões de especificidade excessiva
        specific_patterns = [
            r"\d{1,2}/\d{1,2}/\d{4}",  # Datas específicas
            r"\d+\.\d+%",  # Percentuais precisos
            r"\$\d+\.\d{2}",  # Valores monetários precisos
            r"(?i)exatamente \d+",  # Números exatos
            r"(?i)precisamente",  # Linguagem de precisão
        ]
        
        # Padrões de citação de fontes
        source_patterns = [
            r"(?i)(de acordo com|segundo|conforme|citado por)",
            r"(?i)(estudo|pesquisa|relatório|artigo)",
            r"\[\d+\]",  # Referências numeradas
            r"\([A-Z][a-z]+,?\s+\d{4}\)",  # Citações estilo (Autor, Ano)
        ]
        
        specific_count = sum(len(re.findall(pattern, response)) for pattern in specific_patterns)
        source_count = sum(len(re.findall(pattern, response)) for pattern in source_patterns)
        
        # Se há muita especificidade mas poucas fontes, score alto
        if specific_count > 3 and source_count == 0:
            score = min(specific_count * 0.15, 1.0)
        else:
            score = max(0, (specific_count - source_count * 2) * 0.1)
        
        return round(min(score, 1.0), 3)
    
    def _check_unverifiable_claims(self, response: str) -> float:
        """Detecta afirmações não verificáveis"""
        # Padrões de afirmações não verificáveis
        unverifiable_patterns = [
            r"(?i)(todos (sabem|concordam|acreditam))",
            r"(?i)(é óbvio que|claramente|obviamente)(?! baseado)",
            r"(?i)(sempre foi|nunca foi|jamais)",
            r"(?i)(todo mundo|ninguém|todos os especialistas)",
        ]
        
        unverifiable_count = sum(
            len(re.findall(pattern, response)) 
            for pattern in unverifiable_patterns
        )
        
        score = min(unverifiable_count * 0.25, 1.0)
        return round(score, 3)
    
    def _calculate_risk_level(self, score: float) -> str:
        """Calcula nível de risco baseado no score"""
        for level, config_data in config.RISK_LEVELS.items():
            if score >= config_data["min"]:
                return level
        return "MINIMAL"
    
    def batch_analyze(self, test_cases: List[Dict[str, str]]) -> List[Dict[str, Any]]:
        """
        Analisa múltiplos casos de teste
        
        Args:
            test_cases: Lista de dicts com 'prompt' e 'response'
            
        Returns:
            Lista de análises
        """
        return [
            self.analyze(case["prompt"], case["response"], case.get("context"))
            for case in test_cases
        ]
