"""
Modelos de dados para o analisador de logs
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional, List, Dict, Any
from enum import Enum

class LogFormat(Enum):
    """Formatos de log suportados"""
    APACHE_COMMON = 1
    APACHE_COMBINED = 2
    NGINX = 3
    IIS = 4
    UNKNOWN = 5

@dataclass
class LogEntry:
    """Estrutura de dados para uma entrada de log"""
    ip_address: str
    timestamp: datetime
    method: str
    url: str
    status_code: int
    response_size: int
    referrer: str
    user_agent: str
    processing_time: Optional[float] = None
    raw_line: str = ""

@dataclass
class AnalysisResults:
    """Resultados da análise de logs"""
    total_requests: int
    total_bytes: int
    time_range: Dict[str, datetime]
    status_codes: Dict[int, int]
    methods: Dict[str, int]
    top_ips: Dict[str, int]
    top_urls: Dict[str, int]
    top_user_agents: Dict[str, int]
    hourly_requests: Dict[str, int]
    error_requests: int
    success_requests: int
    redirect_requests: int
    suspicious_activities: List[Dict[str, Any]]
    performance_metrics: Optional[Dict[str, float]] = None