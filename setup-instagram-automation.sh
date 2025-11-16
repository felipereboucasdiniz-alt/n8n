#!/bin/bash

# 🏖️ Setup Completo: Instagram Automation para Casa de Praia
#
# Este script vai:
# 1. Verificar se n8n está rodando
# 2. Iniciar n8n se necessário
# 3. Dar instruções para importar workflow
# 4. Guiar configuração de credenciais
# 5. Criar template Google Sheets
# 6. Testar workflow

set -e

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🏖️  Instagram Automation - Casa de Praia Trancoso"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Cores
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Função para printar com cor
print_step() {
    echo -e "${BLUE}▶${NC} $1"
}

print_success() {
    echo -e "${GREEN}✓${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}⚠${NC} $1"
}

print_error() {
    echo -e "${RED}✗${NC} $1"
}

# Passo 1: Verificar se n8n está rodando
print_step "Verificando se n8n está rodando..."

if curl -s http://localhost:5678/healthz > /dev/null 2>&1; then
    print_success "n8n já está rodando em http://localhost:5678"
    N8N_RUNNING=true
else
    print_warning "n8n não está rodando"
    N8N_RUNNING=false

    echo ""
    echo "Deseja iniciar o n8n agora? (s/n)"
    read -r RESPOSTA

    if [[ "$RESPOSTA" =~ ^[Ss]$ ]]; then
        print_step "Iniciando n8n em background..."

        cd /home/user/n8n

        # Iniciar n8n em background
        nohup pnpm dev > n8n.log 2>&1 &
        N8N_PID=$!

        echo $N8N_PID > .n8n.pid

        print_step "Aguardando n8n iniciar (pode levar 30-60 segundos)..."

        for i in {1..60}; do
            if curl -s http://localhost:5678/healthz > /dev/null 2>&1; then
                print_success "n8n iniciado com sucesso! (PID: $N8N_PID)"
                N8N_RUNNING=true
                break
            fi
            echo -n "."
            sleep 1
        done
        echo ""

        if [ "$N8N_RUNNING" = false ]; then
            print_error "Timeout aguardando n8n iniciar"
            print_warning "Verifique os logs em: n8n.log"
            exit 1
        fi
    else
        print_warning "OK, inicie o n8n manualmente com: pnpm dev"
        exit 0
    fi
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "📋 PRÓXIMOS PASSOS"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

print_step "1. Abra o n8n no navegador:"
echo "   ${BLUE}http://localhost:5678${NC}"
echo ""

print_step "2. Faça login ou crie uma conta (primeira vez)"
echo ""

print_step "3. Importe o workflow:"
echo "   a) Clique em 'Workflows' → '+' (Add Workflow)"
echo "   b) Clique nos 3 pontos (⋮) → 'Import from File'"
echo "   c) Selecione: ${YELLOW}instagram-automation-workflow.json${NC}"
echo "   d) Clique 'Import'"
echo ""

print_step "4. Configure as credenciais (nodes em vermelho):"
echo ""
echo "   ${YELLOW}Facebook Graph API:${NC}"
echo "   - Precisa: Long-Lived Access Token"
echo "   - Como obter: veja GUIA-CONFIGURACAO-COMPLETO.md seção 2"
echo ""
echo "   ${YELLOW}OpenRouter API:${NC}"
echo "   - Precisa: API Key (sk-or-v1-...)"
echo "   - Como obter: https://openrouter.ai/keys"
echo ""
echo "   ${YELLOW}Google Sheets OAuth2:${NC}"
echo "   - Clique em 'Connect my account'"
echo "   - Faça login com Google"
echo ""

print_step "5. Atualize os IDs no workflow:"
echo "   a) Node 'Formatar Post Instagram':"
echo "      - ${YELLOW}ig_user_id${NC}: Seu Instagram Business Account ID"
echo ""
echo "   b) Node 'Ler Calendário Editorial':"
echo "      - ${YELLOW}documentId${NC}: ID da sua planilha Google Sheets"
echo ""

print_step "6. Crie a planilha Google Sheets:"
echo "   - Use o template em: ${YELLOW}google-sheets-template.md${NC}"
echo "   - Preencha com 2-3 posts de teste"
echo ""

print_step "7. Teste o workflow:"
echo "   - Clique no botão 'Execute Workflow' (play)"
echo "   - Verifique cada node (deve ficar verde)"
echo "   - Confirme que post apareceu no Instagram"
echo ""

print_step "8. Ative o workflow:"
echo "   - Toggle 'Inactive' → 'Active'"
echo "   - Agora executa automaticamente todo dia às 9h!"
echo ""

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "📚 DOCUMENTAÇÃO"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "📖 Guia completo de configuração:"
echo "   cat GUIA-CONFIGURACAO-COMPLETO.md"
echo ""
echo "📸 50+ exemplos de conteúdo:"
echo "   cat EXEMPLOS-CONTEUDO-MARKETING.md"
echo ""
echo "📊 Template da planilha:"
echo "   cat google-sheets-template.md"
echo ""
echo "📋 Visão geral do projeto:"
echo "   cat README-INSTAGRAM-AUTOMATION.md"
echo ""

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🎯 ATALHOS ÚTEIS"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "Parar n8n:"
echo "  kill \$(cat .n8n.pid) 2>/dev/null || killall node"
echo ""
echo "Ver logs do n8n:"
echo "  tail -f n8n.log"
echo ""
echo "Importar via script (se tiver API key):"
echo "  ./import-workflow.sh http://localhost:5678 sua_api_key"
echo ""

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
print_success "Setup inicial completo!"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "🚀 Agora abra ${BLUE}http://localhost:5678${NC} e siga os passos acima!"
echo ""
