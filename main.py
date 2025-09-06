#!/usr/bin/env python3
"""
Web Log Analyzer - Ponto de entrada principal da aplicação
"""

import argparse
import asyncio
import logging
import sys
from pathlib import Path

# Adiciona o diretório src ao path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from src.analyzer import LogAnalyzer
from src.reporter import ReportGenerator
from src.visualizer import DataVisualizer
from src.utils import setup_logging, load_config

async def main():
    """Função principal"""
    parser = argparse.ArgumentParser(description='Analisador de Logs de Servidor Web')
    parser.add_argument('file', help='Arquivo de log para análise (suporta .gz)')
    parser.add_argument('--output', '-o', default='reports', help='Diretório de saída')
    parser.add_argument('--format', '-f', choices=['json', 'text', 'html', 'all'], 
                       default='all', help='Formato do relatório')
    parser.add_argument('--workers', '-w', type=int, default=4, 
                       help='Número de workers para processamento')
    parser.add_argument('--plots', '-p', action='store_true', help='Gerar gráficos')
    parser.add_argument('--config', '-c', default='config/default_config.json', 
                       help='Arquivo de configuração')
    parser.add_argument('--verbose', '-v', action='store_true', help='Modo verboso')
    
    args = parser.parse_args()
    
    # Configura logging
    log_level = logging.DEBUG if args.verbose else logging.INFO
    setup_logging(log_level)
    
    # Carrega configuração
    config = load_config(args.config)
    
    # Cria diretório de saída
    output_dir = Path(args.output)
    output_dir.mkdir(exist_ok=True)
    
    # Processa arquivo
    analyzer = LogAnalyzer(config)
    await analyzer.process_file(args.file, args.workers)
    
    # Gera relatório
    report = analyzer.generate_report()
    
    # Salva relatórios
    reporter = ReportGenerator(output_dir)
    
    report_paths = {}
    
    if args.format in ['json', 'all']:
        report_paths['json'] = reporter.generate_json_report(report, 'report.json')
    
    if args.format in ['text', 'all']:
        report_paths['text'] = reporter.generate_text_report(report, 'report.txt')
    
    if args.format in ['html', 'all']:
        report_paths['html'] = reporter.generate_html_report(report, 'report.html')
    
    if args.plots:
        visualizer = DataVisualizer(output_dir)
        visualizer.generate_all_plots(report)
    
    print(f"Análise concluída! Relatórios salvos em: {output_dir}")

if __name__ == "__main__":
    asyncio.run(main())