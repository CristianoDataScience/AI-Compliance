"""
Cliente unificado para múltiplos provedores de LLM
"""
import os
from typing import Optional, Dict, Any, List
import config

class LLMClient:
    """Cliente unificado para interagir com diferentes provedores de LLM"""
    
    def __init__(self, provider: str = "openai", model: Optional[str] = None):
        """
        Inicializa o cliente LLM
        
        Args:
            provider: Provedor do LLM (openai, anthropic, google)
            model: Modelo específico a usar (opcional)
        """
        self.provider = provider.lower()
        self.model = model or config.LLM_CONFIGS[self.provider]["default_model"]
        self.client = None
        self._initialize_client()
    
    def _initialize_client(self):
        """Inicializa o cliente específico do provedor"""
        if self.provider == "openai":
            try:
                from openai import OpenAI
                # Criar cliente sem parâmetros extras que podem causar conflito
                if config.OPENAI_API_KEY:
                    self.client = OpenAI(api_key=config.OPENAI_API_KEY)
                else:
                    raise ValueError("OPENAI_API_KEY não configurada")
            except ImportError:
                raise ImportError("OpenAI package not installed. Run: pip install openai")
        
        elif self.provider == "anthropic":
            try:
                from anthropic import Anthropic
                # Criar cliente sem parâmetros extras que podem causar conflito
                if config.ANTHROPIC_API_KEY:
                    self.client = Anthropic(api_key=config.ANTHROPIC_API_KEY)
                else:
                    raise ValueError("ANTHROPIC_API_KEY não configurada")
            except ImportError:
                raise ImportError("Anthropic package not installed. Run: pip install anthropic")
        
        elif self.provider == "google":
            try:
                import google.generativeai as genai
                if config.GOOGLE_API_KEY:
                    genai.configure(api_key=config.GOOGLE_API_KEY)
                    self.client = genai
                else:
                    raise ValueError("GOOGLE_API_KEY não configurada")
            except ImportError:
                raise ImportError("Google GenAI package not installed. Run: pip install google-generativeai")
        
        else:
            raise ValueError(f"Unsupported provider: {self.provider}")
    
    def generate(self, 
                 prompt: str, 
                 system_prompt: Optional[str] = None,
                 temperature: float = 0.7,
                 max_tokens: int = 2000) -> Dict[str, Any]:
        """
        Gera resposta do LLM
        
        Args:
            prompt: Prompt do usuário
            system_prompt: Prompt do sistema (opcional)
            temperature: Temperatura para geração
            max_tokens: Número máximo de tokens
            
        Returns:
            Dict com resposta e metadados
        """
        try:
            if self.provider == "openai":
                return self._generate_openai(prompt, system_prompt, temperature, max_tokens)
            elif self.provider == "anthropic":
                return self._generate_anthropic(prompt, system_prompt, temperature, max_tokens)
            elif self.provider == "google":
                return self._generate_google(prompt, system_prompt, temperature, max_tokens)
        except Exception as e:
            return {
                "response": "",
                "error": str(e),
                "provider": self.provider,
                "model": self.model
            }
    
    def _generate_openai(self, prompt: str, system_prompt: Optional[str], 
                        temperature: float, max_tokens: int) -> Dict[str, Any]:
        """Gera resposta usando OpenAI"""
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens
        )
        
        return {
            "response": response.choices[0].message.content,
            "provider": self.provider,
            "model": self.model,
            "tokens_used": response.usage.total_tokens,
            "finish_reason": response.choices[0].finish_reason
        }
    
    def _generate_anthropic(self, prompt: str, system_prompt: Optional[str],
                           temperature: float, max_tokens: int) -> Dict[str, Any]:
        """Gera resposta usando Anthropic"""
        kwargs = {
            "model": self.model,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "messages": [{"role": "user", "content": prompt}]
        }
        
        if system_prompt:
            kwargs["system"] = system_prompt
        
        response = self.client.messages.create(**kwargs)
        
        return {
            "response": response.content[0].text,
            "provider": self.provider,
            "model": self.model,
            "tokens_used": response.usage.input_tokens + response.usage.output_tokens,
            "finish_reason": response.stop_reason
        }
    
    def _generate_google(self, prompt: str, system_prompt: Optional[str],
                        temperature: float, max_tokens: int) -> Dict[str, Any]:
        """Gera resposta usando Google"""
        model = self.client.GenerativeModel(self.model)
        
        full_prompt = prompt
        if system_prompt:
            full_prompt = f"{system_prompt}\n\n{prompt}"
        
        response = model.generate_content(
            full_prompt,
            generation_config={
                "temperature": temperature,
                "max_output_tokens": max_tokens
            }
        )
        
        return {
            "response": response.text,
            "provider": self.provider,
            "model": self.model,
            "finish_reason": "completed"
        }
    
    def batch_generate(self, prompts: List[str], **kwargs) -> List[Dict[str, Any]]:
        """
        Gera respostas para múltiplos prompts
        
        Args:
            prompts: Lista de prompts
            **kwargs: Argumentos adicionais para generate()
            
        Returns:
            Lista de respostas
        """
        return [self.generate(prompt, **kwargs) for prompt in prompts]
    
    @staticmethod
    def get_available_providers() -> List[str]:
        """Retorna lista de provedores disponíveis"""
        return list(config.LLM_CONFIGS.keys())
    
    @staticmethod
    def get_available_models(provider: str) -> List[str]:
        """Retorna lista de modelos disponíveis para um provedor"""
        return config.LLM_CONFIGS.get(provider, {}).get("models", [])
