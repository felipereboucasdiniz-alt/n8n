# 🚀 Como Implementar o Workflow na sua Instância n8n

Você tem **3 opções** para implementar, escolha a mais conveniente:

---

## ⚡ Opção 1: Setup Automático Guiado (MAIS FÁCIL)

Execute o script que faz tudo para você:

```bash
cd /home/user/n8n
./setup-instagram-automation.sh
```

**O que este script faz:**
- ✅ Verifica se n8n está rodando
- ✅ Inicia n8n automaticamente (se necessário)
- ✅ Mostra passo a passo visual do que fazer
- ✅ Links diretos para todas as configurações

**Tempo:** 5 minutos + 60 minutos de configuração das credenciais

---

## 🎨 Opção 2: Importação Manual (RECOMENDADO)

**Passo 1:** Iniciar n8n (se não estiver rodando)
```bash
cd /home/user/n8n
pnpm dev
```

**Passo 2:** Abrir navegador
```
http://localhost:5678
```

**Passo 3:** Importar workflow
1. Workflows → "+" → Import from File
2. Selecione: `instagram-automation-workflow.json`
3. Clique "Import"

**Passo 4:** Seguir guia completo
```bash
cat GUIA-CONFIGURACAO-COMPLETO.md
```

**Tempo:** 60-90 minutos (primeira vez)

---

## 🤖 Opção 3: Via API (AVANÇADO)

Se você já tem n8n rodando e uma API key configurada:

```bash
cd /home/user/n8n
./import-workflow.sh http://localhost:5678 sua_api_key
```

**Como obter API key:**
1. Abra n8n: http://localhost:5678
2. Vá em Settings → API
3. Gere uma nova API key
4. Use no comando acima

**Tempo:** 5 minutos

---

## 🎯 Qual Opção Escolher?

| Situação | Opção Recomendada |
|----------|-------------------|
| Primeira vez com n8n | **Opção 1** (Setup Guiado) |
| Já uso n8n, quero controle | **Opção 2** (Manual) |
| Tenho experiência, quero rapidez | **Opção 3** (API) |

---

## 📋 Checklist Pré-Implementação

Antes de começar, tenha pronto:

- [ ] Instagram convertido para Business Account
- [ ] Facebook Page criada e vinculada
- [ ] Instagram Business Account ID (veja guia seção 1.3)
- [ ] Facebook Developer App criado (veja guia seção 2)
- [ ] Long-Lived Access Token gerado (veja guia seção 2.4)
- [ ] Conta OpenRouter com créditos (veja guia seção 3)
- [ ] OpenRouter API Key
- [ ] Conta Google para Sheets

**⚠️ IMPORTANTE:** Se você ainda não tem essas credenciais, siga primeiro o **GUIA-CONFIGURACAO-COMPLETO.md** seções 1-4 antes de importar o workflow.

---

## 🔧 Comandos Úteis

### Iniciar n8n
```bash
cd /home/user/n8n
pnpm dev
```

### Parar n8n
```bash
# Se iniciou com o script
kill $(cat .n8n.pid)

# Ou force kill
killall node
```

### Ver logs
```bash
tail -f n8n.log
```

### Verificar se n8n está rodando
```bash
curl http://localhost:5678/healthz
```

---

## 🆘 Problemas Comuns

### "pnpm dev" não funciona
```bash
# Instale dependências primeiro
pnpm install

# Depois tente novamente
pnpm dev
```

### "Porta 5678 já está em uso"
```bash
# Descubra o processo
lsof -i :5678

# Mate o processo
kill -9 <PID>

# Ou use porta diferente
export N8N_PORT=5679
pnpm dev
```

### "Workflow não aparece após importar"
- Recarregue a página (F5)
- Verifique se não houve erro no console
- Tente importar novamente

### "Nodes aparecem em vermelho"
- Normal! Isso significa que faltam credenciais
- Clique em cada node vermelho e configure
- Veja guia seção 5 (Configuração de IDs e Credenciais)

---

## 📞 Precisa de Ajuda?

1. **Leia o troubleshooting:** `GUIA-CONFIGURACAO-COMPLETO.md` seção 7
2. **Veja exemplos:** `EXEMPLOS-CONTEUDO-MARKETING.md`
3. **Revise documentação:** `README-INSTAGRAM-AUTOMATION.md`

---

## 🎉 Próximos Passos Após Implementar

1. ✅ Configure todas as credenciais
2. ✅ Atualize IDs necessários
3. ✅ Crie Google Sheets com template
4. ✅ Preencha 2-3 posts de teste
5. ✅ Execute workflow manualmente
6. ✅ Verifique se funcionou
7. ✅ Ative o workflow
8. ✅ Monitore primeiras execuções

**Boa sorte! 🚀**
