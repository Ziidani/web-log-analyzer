"""
Analisador principal de logs de servidor web
"""

import asyncio
import gzip
import ipaddress
import logging
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Dict, List, Any, Optional

import numpy as np

from .models import LogEntry, LogFormat, AnalysisResults
from .parser import LogParser

logger = logging.getLogger(__name__)

class LogAnalyzer:
    """Analisador principal de logs"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.entries: List[LogEntry] = []
        self.metrics = {
            'total_requests': 0,
            'total_bytes': 0,
            'status_codes': Counter(),
            'methods': Counter(),
            'top_ips': Counter(),
            'top_urls': Counter(),
            'top_user_agents': Counter(),
            'hourly_requests': defaultdict(int),
            'error_requests': 0,
            'success_requests': 0,
            'redirect_requests': 0
        }
        self.time_range = {'start': None, 'end': None}
        self.suspicious_activities: List[Dict[str, Any]] = []
    
    async def process_file(self, file_path: str, max_workers: int = 4) -> None:
        """Processa arquivo de log de forma assíncrona"""
        logger.info(f"Processando arquivo: {file_path}")
        
        def read_lines():
            """Generator para ler linhas do arquivo"""
            try:
                if str(file_path).endswith('.gz'):
                    with gzip.open(file_path, 'rt', encoding='utf-8') as f:
                        for line in f:
                            yield line.strip()
                else:
                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                        for line in f:
                            yield line.strip()
            except Exception as e:
                logger.error(f"Erro ao ler arquivo: {e}")
                raise
        
        format_type = None
        processed = 0
        errors = 0
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            loop = asyncio.get_event_loop()
            
            for line in read_lines():
                if not line.strip():
                    continue
                
                if format_type is None:
                    format_type = LogParser.detect_format(line)
                    logger.info(f"Formato detectado: {format_type.name}")
                
                if format_type == LogFormat.UNKNOWN:
                    errors += 1
                    continue
                
                # Processamento assíncrono
                entry = await loop.run_in_executor(
                    executor, LogParser.parse_line, line, format_type
                )
                
                if entry:
                    self.entries.append(entry)
                    self._update_metrics(entry)
                    processed += 1
                    
                    if processed % 10000 == 0:
                        logger.info(f"Processadas {processed} linhas...")
                else:
                    errors += 1
        
        # Realiza análise de segurança após processar todos os logs
        self._perform_security_analysis()
        
        logger.info(f"Processamento concluído. Linhas: {processed}, Erros: {errors}")
    
    def _update_metrics(self, entry: LogEntry) -> None:
        """Atualiza métricas com nova entrada"""
        self.metrics['total_requests'] += 1
        self.metrics['total_bytes'] += entry.response_size
        self.metrics['status_codes'][entry.status_code] += 1
        self.metrics['methods'][entry.method] += 1
        self.metrics['top_ips'][entry.ip_address] += 1
        self.metrics['top_urls'][entry.url] += 1
        self.metrics['top_user_agents'][entry.user_agent] += 1
        
        # Agrupa por hora
        hour_key = entry.timestamp.strftime('%Y-%m-%d %H:00')
        self.metrics['hourly_requests'][hour_key] += 1
        
        # Categoriza por status
        if 200 <= entry.status_code < 300:
            self.metrics['success_requests'] += 1
        elif 300 <= entry.status_code < 400:
            self.metrics['redirect_requests'] += 1
        elif 400 <= entry.status_code < 600:
            self.metrics['error_requests'] += 1
        
        # Atualiza range de tempo
        if not self.time_range['start'] or entry.timestamp < self.time_range['start']:
            self.time_range['start'] = entry.timestamp
        if not self.time_range['end'] or entry.timestamp > self.time_range['end']:
            self.time_range['end'] = entry.timestamp
    
    def _perform_security_analysis(self) -> None:
        """Realiza análise de segurança nos logs"""
        suspicious_ips = []
        suspicious_patterns = []
        
        # Detecta IPs suspeitos
        for ip, count in self.metrics['top_ips'].items():
            try:
                ip_obj = ipaddress.ip_address(ip)
                if (ip_obj.is_private and count > self.config.get('max_private_ip_requests', 100)) or \
                   count > self.config.get('max_requests_per_ip', 1000):
                    suspicious_ips.append({
                        'ip': ip, 
                        'count': count, 
                        'reason': 'High number of requests from IP'
                    })
            except ValueError:
                # IP inválido, possivelmente um problema
                suspicious_ips.append({
                    'ip': ip, 
                    'count': count, 
                    'reason': 'Invalid IP format'
                })
        
        # Detecta padrões suspeitos nas URLs
        suspicious_keywords = self.config.get('suspicious_keywords', 
                                            ['admin', 'login', 'wp-admin', 'config', '.env', 'phpmyadmin'])
        for url, count in self.metrics['top_urls'].items():
            if any(keyword in url.lower() for keyword in suspicious_keywords) and \
               count > self.config.get('max_suspicious_url_requests', 5):
                suspicious_patterns.append({
                    'url': url, 
                    'count': count, 
                    'reason': 'Suspicious URL pattern'
                })
        
        # Detecta muitos erros 4xx/5xx
        error_threshold = self.config.get('error_threshold', 0.1)  # 10% de erro
        error_rate = self.metrics['error_requests'] / self.metrics['total_requests'] if self.metrics['total_requests'] > 0 else 0
        if error_rate > error_threshold:
            self.suspicious_activities.append({
                'type': 'High error rate',
                'details': f'Error rate: {error_rate:.2%}',
                'severity': 'medium'
            })
        
        self.suspicious_activities.extend(suspicious_ips)
        self.suspicious_activities.extend(suspicious_patterns)
    
    def generate_report(self) -> AnalysisResults:
        """Gera relatório completo das análises"""
        duration = (self.time_range['end'] - self.time_range['start']) if \
                  self.time_range['start'] and self.time_range['end'] else None
        
        # Calcula métricas de performance se disponíveis
        performance_metrics = None
        if any(entry.processing_time for entry in self.entries):
            processing_times = [entry.processing_time for entry in self.entries if entry.processing_time]
            performance_metrics = {
                'avg_processing_time': np.mean(processing_times) if processing_times else 0,
                'max_processing_time': max(processing_times) if processing_times else 0,
                'min_processing_time': min(processing_times) if processing_times else 0,
                'p95_processing_time': np.percentile(processing_times, 95) if processing_times else 0
            }
        
        return AnalysisResults(
            total_requests=self.metrics['total_requests'],
            total_bytes=self.metrics['total_bytes'],
            time_range=self.time_range,
            status_codes=dict(self.metrics['status_codes']),
            methods=dict(self.metrics['methods']),
            top_ips=dict(self.metrics['top_ips'].most_common(10)),
            top_urls=dict(self.metrics['top_urls'].most_common(10)),
            top_user_agents=dict(self.metrics['top_user_agents'].most_common(10)),
            hourly_requests=dict(self.metrics['hourly_requests']),
            error_requests=self.metrics['error_requests'],
            success_requests=self.metrics['success_requests'],
            redirect_requests=self.metrics['redirect_requests'],
            suspicious_activities=self.suspicious_activities,
            performance_metrics=performance_metrics
        )