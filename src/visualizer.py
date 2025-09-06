"""
Geração de visualizações e gráficos para análise de logs
"""

import logging
from pathlib import Path
from typing import Dict, Any

import matplotlib.pyplot as plt
import numpy as np

logger = logging.getLogger(__name__)

class DataVisualizer:
    """Gera visualizações para análise de logs"""
    
    def __init__(self, output_dir: Path):
        self.output_dir = output_dir
        plt.style.use('seaborn-v0_8')
    
    def generate_all_plots(self, report: Any) -> None:
        """Gera todos os gráficos disponíveis"""
        try:
            self.generate_status_code_plot(report)
            self.generate_hourly_distribution_plot(report)
            self.generate_methods_distribution_plot(report)
            self.generate_top_ips_plot(report)
            logger.info("Todos os gráficos gerados com sucesso")
        except Exception as e:
            logger.error(f"Erro ao gerar gráficos: {e}")
    
    def generate_status_code_plot(self, report: Any) -> None:
        """Gera gráfico de distribuição de status codes"""
        plt.figure(figsize=(10, 6))
        status_codes = report.status_codes
        plt.bar([str(code) for code in status_codes.keys()], status_codes.values())
        plt.title('Distribuição de Status Codes')
        plt.xlabel('Status Code')
        plt.ylabel('Quantidade')
        plt.savefig(self.output_dir / 'status_codes.png', bbox_inches='tight')
        plt.close()
    
    def generate_hourly_distribution_plot(self, report: Any) -> None:
        """Gera gráfico de distribuição horária"""
        plt.figure(figsize=(12, 6))
        hourly_data = report.hourly_requests
        # Ordena por hora
        sorted_hours = sorted(hourly_data.items())
        hours = [item[0] for item in sorted_hours]
        requests = [item[1] for item in sorted_hours]
        
        plt.plot(hours, requests)
        plt.title('Distribuição Horária de Requisições')
        plt.xlabel('Hora')
        plt.ylabel('Requisições')
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig(self.output_dir / 'hourly_distribution.png', bbox_inches='tight')
        plt.close()
    
    def generate_methods_distribution_plot(self, report: Any) -> None:
        """Gera gráfico de distribuição de métodos HTTP"""
        plt.figure(figsize=(8, 8))
        methods = report.methods
        plt.pie(methods.values(), labels=methods.keys(), autopct='%1.1f%%')
        plt.title('Distribuição de Métodos HTTP')
        plt.savefig(self.output_dir / 'methods_distribution.png', bbox_inches='tight')
        plt.close()
    
    def generate_top_ips_plot(self, report: Any) -> None:
        """Gera gráfico dos IPs mais frequentes"""
        plt.figure(figsize=(12, 6))
        top_ips = report.top_ips
        plt.bar(range(len(top_ips)), list(top_ips.values()))
        plt.title('Top IPs por Requisições')
        plt.xlabel('IP Address')
        plt.ylabel('Requisições')
        plt.xticks(range(len(top_ips)), list(top_ips.keys()), rotation=45)
        plt.tight_layout()
        plt.savefig(self.output_dir / 'top_ips.png', bbox_inches='tight')
        plt.close()