"""
Parser para diferentes formatos de logs de servidor web
"""

import re
import logging
from datetime import datetime
from typing import Optional
from .models import LogEntry, LogFormat

logger = logging.getLogger(__name__)

class LogParser:
    """Parser para diferentes formatos de logs"""
    
    # Padrões regex para diferentes formatos
    PATTERNS = {
        LogFormat.APACHE_COMMON: re.compile(
            r'^(?P<ip>\S+) \S+ \S+ \[(?P<timestamp>[^\]]+)\] '
            r'"(?P<method>\S+) (?P<url>\S+) \S+" '
            r'(?P<status>\d+) (?P<size>\S+)'
        ),
        LogFormat.APACHE_COMBINED: re.compile(
            r'^(?P<ip>\S+) \S+ \S+ \[(?P<timestamp>[^\]]+)\] '
            r'"(?P<method>\S+) (?P<url>\S+) \S+" '
            r'(?P<status>\d+) (?P<size>\S+) '
            r'"(?P<referrer>[^"]*)" "(?P<user_agent>[^"]*)"'
        ),
        LogFormat.NGINX: re.compile(
            r'^(?P<ip>\S+) - - \[(?P<timestamp>[^\]]+)\] '
            r'"(?P<method>\S+) (?P<url>\S+) \S+" '
            r'(?P<status>\d+) (?P<size>\S+) '
            r'"(?P<referrer>[^"]*)" "(?P<user_agent>[^"]*)"'
        ),
        LogFormat.IIS: re.compile(
            r'^(?P<timestamp>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}) '
            r'(?P<ip>\S+) '
            r'(?P<method>\S+) '
            r'(?P<url>\S+) '
            r'(?P<query>\S+) '
            r'(?P<port>\d+) '
            r'(?P<username>\S+) '
            r'(?P<ip_client>\S+) '
            r'(?P<user_agent>[^"]+) '
            r'(?P<referrer>[^"]+) '
            r'(?P<status>\d+) '
            r'(?P<substatus>\d+) '
            r'(?P<win32status>\d+) '
            r'(?P<time_taken>\d+)'
        )
    }
    
    @staticmethod
    def detect_format(line: str) -> LogFormat:
        """Detecta o formato do log baseado no padrão da linha"""
        for fmt, pattern in LogParser.PATTERNS.items():
            if pattern.match(line):
                return fmt
        return LogFormat.UNKNOWN
    
    @staticmethod
    def parse_timestamp(timestamp_str: str, format_type: LogFormat) -> datetime:
        """Converte string de timestamp para objeto datetime"""
        try:
            if format_type == LogFormat.IIS:
                return datetime.strptime(timestamp_str, '%Y-%m-%d %H:%M:%S')
            else:
                # Formato Apache/Nginx: [day/month/year:hour:minute:second zone]
                return datetime.strptime(timestamp_str, '%d/%b/%Y:%H:%M:%S %z')
        except ValueError as e:
            logger.warning(f"Erro ao parsear timestamp: {timestamp_str} - {e}")
            # Fallback para tentar parse sem timezone
            try:
                return datetime.strptime(timestamp_str.split(' ')[0], '%d/%b/%Y:%H:%M:%S')
            except ValueError:
                logger.error(f"Timestamp não parseável: {timestamp_str}")
                return datetime.now()
    
    @staticmethod
    def parse_line(line: str, format_type: LogFormat) -> Optional[LogEntry]:
        """Parseia uma linha de log"""
        try:
            match = LogParser.PATTERNS[format_type].match(line)
            if not match:
                return None
            
            groups = match.groupdict()
            
            if format_type == LogFormat.IIS:
                return LogEntry(
                    ip_address=groups['ip'],
                    timestamp=LogParser.parse_timestamp(groups['timestamp'], format_type),
                    method=groups['method'],
                    url=groups['url'],
                    status_code=int(groups['status']),
                    response_size=int(groups.get('size', 0)),
                    referrer=groups['referrer'],
                    user_agent=groups['user_agent'],
                    processing_time=float(groups.get('time_taken', 0)) / 1000.0,
                    raw_line=line
                )
            else:
                size = groups['size']
                return LogEntry(
                    ip_address=groups['ip'],
                    timestamp=LogParser.parse_timestamp(groups['timestamp'], format_type),
                    method=groups['method'],
                    url=groups['url'],
                    status_code=int(groups['status']),
                    response_size=int(size) if size != '-' else 0,
                    referrer=groups.get('referrer', ''),
                    user_agent=groups.get('user_agent', ''),
                    raw_line=line
                )
        except (ValueError, KeyError, AttributeError) as e:
            logger.warning(f"Erro ao parsear linha: {line[:100]}... Erro: {e}")
            return None