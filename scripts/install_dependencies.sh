#!/bin/bash
# Script de instalação de dependências

echo "Instalando dependências do Web Log Analyzer..."

# Verifica se o Python está instalado
if ! command -v python3 &> /dev/null; then
    echo "Python 3 não encontrado. Por favor, instale Python 3.8 ou superior."
    exit 1
fi

# Verifica se o pip está instalado
if ! command -v pip3 &> /dev/null; then
    echo "pip3 não encontrado. Por favor, instale o pip3."
    exit 1
fi

# Instala dependências
pip3 install -r requirements.txt

echo "Instalação concluída!"