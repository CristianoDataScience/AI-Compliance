"""
Módulo para gerenciamento de rastreabilidade e auditoria
"""
from typing import Dict, Any, List, Optional
from datetime import datetime
import json
import sqlite3
from pathlib import Path
import config

class TraceabilityManager:
    """Gerencia rastreabilidade e auditoria de interações com LLMs"""
    
    def __init__(self, db_path: Optional[str] = None):
        """
        Inicializa o gerenciador de rastreabilidade
        
        Args:
            db_path: Caminho para o banco de dados SQLite
        """
        self.db_path = db_path or str(Path(config.BASE_DIR) / "ai_compliance.db")
        self._initialize_database()
    
    def _initialize_database(self):
        """Inicializa o banco de dados com as tabelas necessárias"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Tabela de interações
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS interactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                session_id TEXT,
                provider TEXT NOT NULL,
                model TEXT NOT NULL,
                prompt TEXT NOT NULL,
                response TEXT NOT NULL,
                tokens_used INTEGER,
                metadata TEXT
            )
        """)
        
        # Tabela de análises de compliance
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS compliance_analyses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                interaction_id INTEGER NOT NULL,
                timestamp TEXT NOT NULL,
                analysis_type TEXT NOT NULL,
                overall_score REAL NOT NULL,
                risk_level TEXT NOT NULL,
                results TEXT NOT NULL,
                FOREIGN KEY (interaction_id) REFERENCES interactions(id)
            )
        """)
        
        # Tabela de issues detectados
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS detected_issues (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                analysis_id INTEGER NOT NULL,
                timestamp TEXT NOT NULL,
                issue_type TEXT NOT NULL,
                severity TEXT NOT NULL,
                description TEXT NOT NULL,
                FOREIGN KEY (analysis_id) REFERENCES compliance_analyses(id)
            )
        """)
        
        # Tabela de versões de modelos
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS model_versions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                provider TEXT NOT NULL,
                model TEXT NOT NULL,
                version TEXT,
                configuration TEXT,
                notes TEXT
            )
        """)
        
        # Tabela de relatórios de compliance
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS compliance_reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                report_type TEXT NOT NULL,
                period_start TEXT,
                period_end TEXT,
                summary TEXT NOT NULL,
                report_data TEXT NOT NULL
            )
        """)
        
        conn.commit()
        conn.close()
    
    def log_interaction(self, 
                       provider: str,
                       model: str,
                       prompt: str,
                       response: str,
                       session_id: Optional[str] = None,
                       tokens_used: Optional[int] = None,
                       metadata: Optional[Dict] = None) -> int:
        """
        Registra uma interação com LLM
        
        Args:
            provider: Provedor do LLM
            model: Modelo utilizado
            prompt: Prompt enviado
            response: Resposta recebida
            session_id: ID da sessão (opcional)
            tokens_used: Tokens utilizados (opcional)
            metadata: Metadados adicionais (opcional)
            
        Returns:
            ID da interação registrada
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO interactions 
            (timestamp, session_id, provider, model, prompt, response, tokens_used, metadata)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            datetime.now().isoformat(),
            session_id,
            provider,
            model,
            prompt,
            response,
            tokens_used,
            json.dumps(metadata) if metadata else None
        ))
        
        interaction_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return interaction_id
    
    def log_compliance_analysis(self,
                                interaction_id: int,
                                analysis_type: str,
                                overall_score: float,
                                risk_level: str,
                                results: Dict[str, Any]) -> int:
        """
        Registra uma análise de compliance
        
        Args:
            interaction_id: ID da interação analisada
            analysis_type: Tipo de análise (hallucination, bias, etc.)
            overall_score: Score geral da análise
            risk_level: Nível de risco
            results: Resultados completos da análise
            
        Returns:
            ID da análise registrada
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO compliance_analyses
            (interaction_id, timestamp, analysis_type, overall_score, risk_level, results)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            interaction_id,
            datetime.now().isoformat(),
            analysis_type,
            overall_score,
            risk_level,
            json.dumps(results)
        ))
        
        analysis_id = cursor.lastrowid
        
        # Registrar issues detectados
        if "issues_found" in results and results["issues_found"]:
            for issue in results["issues_found"]:
                cursor.execute("""
                    INSERT INTO detected_issues
                    (analysis_id, timestamp, issue_type, severity, description)
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    analysis_id,
                    datetime.now().isoformat(),
                    analysis_type,
                    risk_level,
                    issue
                ))
        
        conn.commit()
        conn.close()
        
        return analysis_id
    
    def log_model_version(self,
                         provider: str,
                         model: str,
                         version: Optional[str] = None,
                         configuration: Optional[Dict] = None,
                         notes: Optional[str] = None) -> int:
        """
        Registra uma versão de modelo
        
        Args:
            provider: Provedor do LLM
            model: Nome do modelo
            version: Versão do modelo
            configuration: Configuração utilizada
            notes: Notas adicionais
            
        Returns:
            ID do registro de versão
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO model_versions
            (timestamp, provider, model, version, configuration, notes)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            datetime.now().isoformat(),
            provider,
            model,
            version,
            json.dumps(configuration) if configuration else None,
            notes
        ))
        
        version_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return version_id
    
    def get_audit_trail(self,
                       start_date: Optional[str] = None,
                       end_date: Optional[str] = None,
                       provider: Optional[str] = None,
                       analysis_type: Optional[str] = None,
                       min_risk_level: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Recupera trilha de auditoria
        
        Args:
            start_date: Data de início (ISO format)
            end_date: Data de fim (ISO format)
            provider: Filtrar por provedor
            analysis_type: Filtrar por tipo de análise
            min_risk_level: Nível mínimo de risco
            
        Returns:
            Lista de registros de auditoria
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        query = """
            SELECT 
                i.id as interaction_id,
                i.timestamp as interaction_timestamp,
                i.provider,
                i.model,
                i.prompt,
                i.response,
                ca.id as analysis_id,
                ca.timestamp as analysis_timestamp,
                ca.analysis_type,
                ca.overall_score,
                ca.risk_level
            FROM interactions i
            LEFT JOIN compliance_analyses ca ON i.id = ca.interaction_id
            WHERE 1=1
        """
        
        params = []
        
        if start_date:
            query += " AND i.timestamp >= ?"
            params.append(start_date)
        
        if end_date:
            query += " AND i.timestamp <= ?"
            params.append(end_date)
        
        if provider:
            query += " AND i.provider = ?"
            params.append(provider)
        
        if analysis_type:
            query += " AND ca.analysis_type = ?"
            params.append(analysis_type)
        
        if min_risk_level:
            risk_order = ["MINIMAL", "LOW", "MEDIUM", "HIGH", "CRITICAL"]
            min_index = risk_order.index(min_risk_level)
            risk_filter = "', '".join(risk_order[min_index:])
            query += f" AND ca.risk_level IN ('{risk_filter}')"
        
        query += " ORDER BY i.timestamp DESC"
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        
        results = [dict(row) for row in rows]
        
        conn.close()
        return results
    
    def get_compliance_summary(self,
                              start_date: Optional[str] = None,
                              end_date: Optional[str] = None) -> Dict[str, Any]:
        """
        Gera resumo de compliance
        
        Args:
            start_date: Data de início (ISO format)
            end_date: Data de fim (ISO format)
            
        Returns:
            Resumo de compliance
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Total de interações
        query = "SELECT COUNT(*) FROM interactions WHERE 1=1"
        params = []
        
        if start_date:
            query += " AND timestamp >= ?"
            params.append(start_date)
        
        if end_date:
            query += " AND timestamp <= ?"
            params.append(end_date)
        
        cursor.execute(query, params)
        total_interactions = cursor.fetchone()[0]
        
        # Análises por tipo
        query = """
            SELECT analysis_type, COUNT(*) as count, AVG(overall_score) as avg_score
            FROM compliance_analyses
            WHERE 1=1
        """
        
        if start_date:
            query += " AND timestamp >= ?"
        
        if end_date:
            query += " AND timestamp <= ?"
        
        query += " GROUP BY analysis_type"
        
        cursor.execute(query, params)
        analyses_by_type = {row[0]: {"count": row[1], "avg_score": row[2]} 
                           for row in cursor.fetchall()}
        
        # Issues por severidade
        query = """
            SELECT severity, COUNT(*) as count
            FROM detected_issues
            WHERE 1=1
        """
        
        if start_date:
            query += " AND timestamp >= ?"
        
        if end_date:
            query += " AND timestamp <= ?"
        
        query += " GROUP BY severity"
        
        cursor.execute(query, params)
        issues_by_severity = {row[0]: row[1] for row in cursor.fetchall()}
        
        conn.close()
        
        return {
            "total_interactions": total_interactions,
            "analyses_by_type": analyses_by_type,
            "issues_by_severity": issues_by_severity,
            "period": {
                "start": start_date,
                "end": end_date
            }
        }
    
    def generate_compliance_report(self,
                                  report_type: str,
                                  start_date: Optional[str] = None,
                                  end_date: Optional[str] = None) -> Dict[str, Any]:
        """
        Gera relatório de compliance
        
        Args:
            report_type: Tipo de relatório
            start_date: Data de início
            end_date: Data de fim
            
        Returns:
            Relatório de compliance
        """
        summary = self.get_compliance_summary(start_date, end_date)
        audit_trail = self.get_audit_trail(start_date, end_date)
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "report_type": report_type,
            "period": {
                "start": start_date or "N/A",
                "end": end_date or "N/A"
            },
            "summary": summary,
            "audit_trail_sample": audit_trail[:10],  # Primeiros 10 registros
            "total_records": len(audit_trail)
        }
        
        # Salvar relatório no banco
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO compliance_reports
            (timestamp, report_type, period_start, period_end, summary, report_data)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            datetime.now().isoformat(),
            report_type,
            start_date,
            end_date,
            json.dumps(summary),
            json.dumps(report)
        ))
        
        conn.commit()
        conn.close()
        
        return report
    
    def export_audit_trail(self, filepath: str, format: str = "json"):
        """
        Exporta trilha de auditoria para arquivo
        
        Args:
            filepath: Caminho do arquivo de saída
            format: Formato de exportação (json, csv)
        """
        audit_trail = self.get_audit_trail()
        
        if format == "json":
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(audit_trail, f, indent=2, ensure_ascii=False)
        elif format == "csv":
            import csv
            if audit_trail:
                keys = audit_trail[0].keys()
                with open(filepath, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.DictWriter(f, fieldnames=keys)
                    writer.writeheader()
                    writer.writerows(audit_trail)
