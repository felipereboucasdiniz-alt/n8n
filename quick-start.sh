#!/bin/bash

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🚀 QUICK START: Instagram Automation"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "Este script vai iniciar o n8n para você."
echo "Depois, você importa o workflow pela interface web."
echo ""
echo "Pressione ENTER para começar..."
read

echo ""
echo "📦 Verificando dependências..."
cd /home/user/n8n

if [ ! -d "node_modules" ]; then
    echo "⚙️  Instalando dependências (pode levar alguns minutos)..."
    pnpm install
fi

echo ""
echo "🚀 Iniciando n8n..."
echo "   (Isso pode levar 30-60 segundos)"
echo ""

# Iniciar n8n em background
nohup pnpm dev > n8n-output.log 2>&1 &
N8N_PID=$!
echo $N8N_PID > .n8n.pid

echo "   PID do n8n: $N8N_PID"
echo "   Logs em: n8n-output.log"
echo ""

# Aguardar n8n iniciar
echo "⏳ Aguardando n8n iniciar..."
for i in {1..90}; do
    if curl -s http://localhost:5678/healthz > /dev/null 2>&1; then
        echo ""
        echo "✅ n8n iniciado com sucesso!"
        echo ""
        break
    fi
    echo -n "."
    sleep 1
done

if ! curl -s http://localhost:5678/healthz > /dev/null 2>&1; then
    echo ""
    echo "❌ Timeout aguardando n8n. Veja os logs:"
    echo "   tail -20 n8n-output.log"
    exit 1
fi

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "✅ N8N ESTÁ RODANDO!"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "🌐 URL: http://localhost:5678"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "📋 PRÓXIMOS PASSOS:"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "1️⃣  Abra seu navegador em:"
echo "    http://localhost:5678"
echo ""
echo "2️⃣  Faça login (ou crie conta se for primeira vez)"
echo ""
echo "3️⃣  Importar o workflow:"
echo "    • Clique 'Workflows' → '+' botão"
echo "    • Clique nos 3 pontos (⋮) → 'Import from File'"
echo "    • Selecione: instagram-automation-workflow.json"
echo "    • Clique 'Import'"
echo ""
echo "4️⃣  Configure credenciais (nodes em vermelho):"
echo "    • Facebook Graph API"
echo "    • OpenRouter API"
echo "    • Google Sheets OAuth2"
echo ""
echo "    📖 Guia completo:"
echo "    cat GUIA-CONFIGURACAO-COMPLETO.md | less"
echo ""
echo "5️⃣  Teste manualmente (botão play)"
echo ""
echo "6️⃣  Ative o workflow!"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🛠️  COMANDOS ÚTEIS:"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "Ver logs do n8n:"
echo "  tail -f n8n-output.log"
echo ""
echo "Parar n8n:"
echo "  kill \$(cat .n8n.pid)"
echo ""
echo "Verificar se está rodando:"
echo "  curl http://localhost:5678/healthz"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "🎉 PRONTO! Agora abra http://localhost:5678 no navegador!"
echo ""
