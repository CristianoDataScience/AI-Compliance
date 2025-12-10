"""
Gerenciador de banco de dados para AI Compliance GPT
"""
import sqlite3
from pathlib import Path
from typing import Optional
import config

class Database:
    """Gerenciador de conexões com banco de dados"""
    
    def __init__(self, db_path: Optional[str] = None):
        """
        Inicializa o gerenciador de banco de dados
        
        Args:
            db_path: Caminho para o banco de dados
        """
        self.db_path = db_path or str(Path(config.BASE_DIR) / "ai_compliance.db")
    
    def get_connection(self) -> sqlite3.Connection:
        """Retorna uma conexão com o banco de dados"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def execute_query(self, query: str, params: tuple = ()) -> list:
        """
        Executa uma query SELECT
        
        Args:
            query: Query SQL
            params: Parâmetros da query
            
        Returns:
            Lista de resultados
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(query, params)
        results = cursor.fetchall()
        conn.close()
        return [dict(row) for row in results]
    
    def execute_update(self, query: str, params: tuple = ()) -> int:
        """
        Executa uma query INSERT/UPDATE/DELETE
        
        Args:
            query: Query SQL
            params: Parâmetros da query
            
        Returns:
            ID do último registro inserido ou número de linhas afetadas
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(query, params)
        last_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return last_id
