#!/bin/bash

# 🚀 Script de Importação Automática do Workflow Instagram
#
# Uso: ./import-workflow.sh [N8N_URL] [API_KEY]
# Exemplo: ./import-workflow.sh http://localhost:5678 n8n_api_xxxxx

set -e

N8N_URL="${1:-http://localhost:5678}"
API_KEY="${2}"

echo "🎯 Importando workflow no n8n..."
echo "URL: $N8N_URL"

# Verificar se n8n está acessível
if ! curl -s "$N8N_URL/healthz" > /dev/null 2>&1; then
    echo "❌ Erro: n8n não está acessível em $N8N_URL"
    echo "💡 Inicie o n8n primeiro com: pnpm dev"
    exit 1
fi

echo "✅ n8n está rodando!"

# Importar workflow via API
if [ -z "$API_KEY" ]; then
    echo ""
    echo "⚠️  ATENÇÃO: Importação via API requer autenticação"
    echo ""
    echo "📋 Opções:"
    echo "1. Use a interface web (recomendado):"
    echo "   - Abra: $N8N_URL"
    echo "   - Workflows → Add → Import from file"
    echo "   - Selecione: instagram-automation-workflow.json"
    echo ""
    echo "2. Gere uma API key:"
    echo "   - $N8N_URL/settings/api"
    echo "   - Execute: ./import-workflow.sh $N8N_URL sua_api_key"
    echo ""
    exit 0
fi

# Importar via API (requer API key)
echo "📤 Importando workflow via API..."

WORKFLOW_JSON=$(cat instagram-automation-workflow.json)

RESPONSE=$(curl -s -X POST "$N8N_URL/api/v1/workflows" \
    -H "X-N8N-API-KEY: $API_KEY" \
    -H "Content-Type: application/json" \
    -d "$WORKFLOW_JSON")

if echo "$RESPONSE" | grep -q '"id"'; then
    WORKFLOW_ID=$(echo "$RESPONSE" | grep -o '"id":"[^"]*"' | cut -d'"' -f4)
    echo "✅ Workflow importado com sucesso!"
    echo "🆔 ID: $WORKFLOW_ID"
    echo "🔗 URL: $N8N_URL/workflow/$WORKFLOW_ID"
    echo ""
    echo "📋 Próximos passos:"
    echo "1. Abra o workflow no navegador"
    echo "2. Configure as credenciais (vermelhos)"
    echo "3. Atualize os IDs necessários"
    echo "4. Teste manualmente"
    echo "5. Ative o workflow"
else
    echo "❌ Erro ao importar workflow"
    echo "Resposta: $RESPONSE"
    exit 1
fi
