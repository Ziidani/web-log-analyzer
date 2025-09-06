"""
Geração de relatórios em diferentes formatos
"""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, Any

from .models import AnalysisResults

logger = logging.getLogger(__name__)

class ReportGenerator:
    """Gera relatórios em diferentes formatos"""
    
    def __init__(self, output_dir: Path):
        self.output_dir = output_dir
    
    def generate_json_report(self, report: AnalysisResults, filename: str = "report.json") -> None:
        """Gera relatório em JSON"""
        report_dict = {
            'summary': self._get_summary(report),
            'traffic_analysis': self._get_traffic_analysis(report),
            'status_analysis': self._get_status_analysis(report),
            'top_analysis': self._get_top_analysis(report),
            'security_analysis': self._get_security_analysis(report),
            'performance_analysis': self._get_performance_analysis(report),
            'generated_at': datetime.now().isoformat()
        }
        
        output_path = self.output_dir / filename
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(report_dict, f, indent=2, ensure_ascii=False, default=str)
        
        logger.info(f"Relatório JSON salvo em: {output_path}")
    
    def generate_text_report(self, report: AnalysisResults, filename: str = "report.txt") -> None:
        """Gera relatório em texto"""
        output_path = self.output_dir / filename
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write("=" * 80 + "\n")
            f.write("ANÁLISE DE LOGS DO SERVIDOR WEB\n")
            f.write("=" * 80 + "\n\n")
            
            # Resumo
            summary = self._get_summary(report)
            f.write("RESUMO GERAL:\n")
            f.write(f"Total de requisições: {summary['total_requests']:,}\n")
            f.write(f"Total de bytes transferidos: {summary['total_bytes']:,}\n")
            if summary['time_range']['start'] and summary['time_range']['end']:
                f.write(f"Taxa de requisições/segundo: {summary['requests_per_second']:.2f}\n")
                f.write(f"Taxa de bytes/segundo: {summary['bytes_per_second']:.2f}\n")
                f.write(f"Período analisado: {summary['time_range']['start']} to {summary['time_range']['end']}\n")
                f.write(f"Duração: {summary['time_range']['duration_hours']:.2f} horas\n\n")
            else:
                f.write("Período analisado: N/A\n\n")
            
            # Status codes
            status = self._get_status_analysis(report)
            f.write("ANÁLISE DE STATUS:\n")
            f.write(f"Taxa de sucesso: {status['success_rate']:.2f}%\n")
            f.write(f"Taxa de erro: {status['error_rate']:.2f}%\n")
            f.write(f"Taxa de redirecionamento: {status['redirect_rate']:.2f}%\n\n")
            
            # Distribuição de métodos
            traffic = self._get_traffic_analysis(report)
            f.write("DISTRIBUIÇÃO DE MÉTODOS HTTP:\n")
            for method, count in traffic['methods_distribution'].items():
                percentage = (count / summary['total_requests'] * 100) if summary['total_requests'] > 0 else 0
                f.write(f"  {method}: {count:,} ({percentage:.1f}%)\n")
            f.write("\n")
            
            # Top items
            top = self._get_top_analysis(report)
            f.write("TOP 10 IPs:\n")
            for ip, count in top['top_ips'].items():
                f.write(f"  {ip}: {count:,}\n")
            
            f.write("\nTOP 10 URLs:\n")
            for url, count in top['top_urls'].items():
                f.write(f"  {url}: {count:,}\n")
            
            f.write("\nTOP 10 User Agents:\n")
            for ua, count in top['top_user_agents'].items():
                f.write(f"  {ua}: {count:,}\n")
            
            # Análise de segurança
            security = self._get_security_analysis(report)
            if security['suspicious_activities']:
                f.write("\nATIVIDADES SUSPEITAS DETECTADAS:\n")
                for activity in security['suspicious_activities']:
                    reason = activity.get('reason', activity.get('type', 'Unknown'))
                    target = activity.get('ip', activity.get('url', 'N/A'))
                    count = activity.get('count', 'N/A')
                    f.write(f"  {reason}: {target} (Count: {count})\n")
        
        logger.info(f"Relatório texto salvo em: {output_path}")
    
    def generate_html_report(self, report: AnalysisResults, filename: str = "report.html") -> None:
        """Gera relatório em HTML"""
        output_path = self.output_dir / filename
        
        summary = self._get_summary(report)
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Web Log Analysis Report</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 40px; }}
                h1 {{ color: #333; }}
                table {{ border-collapse: collapse; width: 100%; margin-bottom: 20px; }}
                th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
                th {{ background-color: #f2f2f2; }}
                .warning {{ color: #e74c3c; font-weight: bold; }}
            </style>
        </head>
        <body>
            <h1>Web Log Analysis Report</h1>
            <p>Generated at: {datetime.now().isoformat()}</p>
            
            <h2>Summary</h2>
            <table>
                <tr><th>Total Requests</th><td>{summary['total_requests']:,}</td></tr>
                <tr><th>Total Bytes</th><td>{summary['total_bytes']:,}</td></tr>
        """
        
        if summary['time_range']['start'] and summary['time_range']['end']:
            html_content += f"""
                <tr><th>Time Range</th><td>{summary['time_range']['start']} to {summary['time_range']['end']}</td></tr>
                <tr><th>Duration</th><td>{summary['time_range']['duration_hours']:.2f} hours</td></tr>
                <tr><th>Requests/Second</th><td>{summary['requests_per_second']:.2f}</td></tr>
            """
        
        html_content += """
            </table>
            
            <h2>Status Code Distribution</h2>
            <table>
                <tr><th>Status Code</th><th>Count</th><th>Percentage</th></tr>
        """
        
        total = summary['total_requests']
        for code, count in report.status_codes.items():
            percentage = (count / total * 100) if total > 0 else 0
            html_content += f"<tr><td>{code}</td><td>{count}</td><td>{percentage:.1f}%</td></tr>"
        
        html_content += """
            </table>
            
            <h2>Top IP Addresses</h2>
            <table>
                <tr><th>IP Address</th><th>Requests</th></tr>
        """
        
        for ip, count in report.top_ips.items():
            html_content += f"<tr><td>{ip}</td><td>{count}</td></tr>"
        
        html_content += """
            </table>
        </body>
        </html>
        """
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        logger.info(f"Relatório HTML salvo em: {output_path}")
    
    def _get_summary(self, report: AnalysisResults) -> Dict[str, Any]:
        """Gera resumo geral"""
        duration = (report.time_range['end'] - report.time_range['start']) if \
                  report.time_range.get('start') and report.time_range.get('end') else None
        
        duration_seconds = duration.total_seconds() if duration else 0
        
        return {
            'total_requests': report.total_requests,
            'total_bytes': report.total_bytes,
            'time_range': {
                'start': report.time_range.get('start'),
                'end': report.time_range.get('end'),
                'duration_hours': duration_seconds / 3600 if duration_seconds > 0 else 0
            },
            'requests_per_second': report.total_requests / duration_seconds if duration_seconds > 0 else 0,
            'bytes_per_second': report.total_bytes / duration_seconds if duration_seconds > 0 else 0
        }
    
    def _get_traffic_analysis(self, report: AnalysisResults) -> Dict[str, Any]:
        """Análise de tráfego"""
        return {
            'hourly_distribution': report.hourly_requests,
            'methods_distribution': report.methods
        }
    
    def _get_status_analysis(self, report: AnalysisResults) -> Dict[str, Any]:
        """Análise de status codes"""
        total = report.total_requests
        return {
            'status_codes': report.status_codes,
            'success_rate': (report.success_requests / total * 100) if total > 0 else 0,
            'error_rate': (report.error_requests / total * 100) if total > 0 else 0,
            'redirect_rate': (report.redirect_requests / total * 100) if total > 0 else 0
        }
    
    def _get_top_analysis(self, report: AnalysisResults) -> Dict[str, Any]:
        """Análise dos top items"""
        return {
            'top_ips': report.top_ips,
            'top_urls': report.top_urls,
            'top_user_agents': report.top_user_agents
        }
    
    def _get_security_analysis(self, report: AnalysisResults) -> Dict[str, Any]:
        """Análise de segurança"""
        return {
            'suspicious_activities': report.suspicious_activities,
            'total_suspicious_activities': len(report.suspicious_activities)
        }
    
    def _get_performance_analysis(self, report: AnalysisResults) -> Dict[str, Any]:
        """Análise de performance"""
        return report.performance_metrics or {'message': 'Processing time data not available'}