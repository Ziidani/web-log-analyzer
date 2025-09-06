# Web Log Analyzer

Analisador avançado de logs de servidor web com suporte para Apache, Nginx e IIS.

## Funcionalidades

- ✅ Suporte a múltiplos formatos de log (Apache, Nginx, IIS)
- ✅ Processamento assíncrono para alta performance
- ✅ Análise completa de métricas e estatísticas
- ✅ Detecção de atividades suspeitas e padrões de segurança
- ✅ Geração de relatórios em JSON, texto e HTML
- ✅ Visualizações gráficas com matplotlib
- ✅ Configuração flexível via arquivo JSON

## Instalação

```bash
git clone https://github.com/zidas/web-log-analyzer.git
cd web-log-analyzer
pip install -r requirements.txt
```

## Uso

# Análise básica
python main.py access.log

# Análise com gráficos e relatório completo
python main.py access.log --plots --format all --output reports

# Análise de arquivo compactado
python main.py access.log.gz --workers 8

# Modo verboso
python main.py access.log -v

## Exemplos de Saída

```bash
O analisador gera:

Relatórios em JSON, texto e HTML

Gráficos de distribuição de status codes

Gráficos de tráfego horário

Análise de segurança com atividades suspeitas
```

## Estrutura do Projeto

```text
web-log-analyzer/
├── src/                 # Código fonte
├── config/             # Arquivos de configuração
├── scripts/            # Scripts auxiliares
└── reports/            # Relatórios gerados (criado automaticamente)
```

## Contribuição

1. Faça um fork do projeto

2. Crie uma branch para sua feature (git checkout -b feature/AmazingFeature)

3. Commit suas mudanças (git commit -m 'Add some AmazingFeature')

4. Push para a branch (git push origin feature/AmazingFeature)

5. Abra um Pull Request

## Licença
Distribuído sob licença MIT. Veja LICENSE para mais informações.


# LICENSE

```
MIT License

Copyright (c) 2023 Zidani

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```