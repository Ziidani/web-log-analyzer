"""
Utilitários para o analisador de logs
"""

import json
import logging
import logging.handlers
from pathlib import Path
from typing import Dict, Any

def setup_logging(level: int = logging.INFO) -> None:
    """Configura o sistema de logging"""
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('web_log_analyzer.log'),
            logging.StreamHandler()
        ]
    )

def load_config(config_path: str) -> Dict[str, Any]:
    """Carrega configuração do arquivo JSON"""
    default_config = {
        "max_private_ip_requests": 100,
        "max_requests_per_ip": 1000,
        "max_suspicious_url_requests": 5,
        "error_threshold": 0.1,
        "suspicious_keywords": [
            "admin", "login", "wp-admin", "config", ".env", 
            "phpmyadmin", "shell", "cmd", "exec"
        ]
    }
    
    try:
        with open(config_path, 'r') as f:
            config = json.load(f)
            # Mescla com configuração padrão
            return {**default_config, **config}
    except FileNotFoundError:
        logging.warning(f"Arquivo de configuração {config_path} não encontrado. Usando configuração padrão.")
        return default_config
    except json.JSONDecodeError as e:
        logging.error(f"Erro ao parsear arquivo de configuração: {e}. Usando configuração padrão.")
        return default_config

def format_bytes(size: int) -> str:
    """Formata bytes em formato legível"""
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size < 1024.0:
            return f"{size:.2f} {unit}"
        size /= 1024.0
    return f"{size:.2f} PB"