# 🚀 Guia Completo de Configuração - Instagram Automation n8n

## 📋 Índice
1. [Pré-requisitos](#pré-requisitos)
2. [Configuração do Instagram Business Account](#configuração-do-instagram-business-account)
3. [Configuração do Facebook Graph API](#configuração-do-facebook-graph-api)
4. [Configuração do OpenRouter](#configuração-do-openrouter)
5. [Configuração do Google Sheets](#configuração-do-google-sheets)
6. [Importação do Workflow no n8n](#importação-do-workflow-no-n8n)
7. [Teste e Ativação](#teste-e-ativação)
8. [Troubleshooting](#troubleshooting)

---

## 🎯 Pré-requisitos

Antes de começar, você precisará de:

- ✅ **Conta do Instagram** convertida para **Instagram Business Account**
- ✅ **Facebook Page** vinculada à conta do Instagram
- ✅ **Facebook Developer Account** (gratuito)
- ✅ **Conta OpenRouter** (tem modelos gratuitos e pagos)
- ✅ **Conta Google** para Google Sheets
- ✅ **n8n instalado** (self-hosted ou n8n.cloud)
- ✅ **10-15 imagens profissionais** da propriedade em alta resolução

**Tempo estimado de configuração:** 60-90 minutos (fazendo pela primeira vez)

---

## 📱 1. Configuração do Instagram Business Account

### Passo 1.1: Converter para Conta Business

1. Abra o app do **Instagram**
2. Vá para **Perfil** → **Menu (☰)** → **Configurações e privacidade**
3. Selecione **Tipo de conta e ferramentas**
4. Toque em **Mudar para conta profissional**
5. Escolha **Empresa** (não Creator)
6. Selecione categoria: **Imóveis** ou **Aluguel de temporada**
7. Preencha informações de contato (email, telefone, endereço)
8. Conecte à sua **Facebook Page**

### Passo 1.2: Criar/Vincular Facebook Page

Se ainda não tem uma Página do Facebook:

1. Acesse https://www.facebook.com/pages/create
2. Clique em **Criar página**
3. Nome: "Casa de Praia Trancoso - Outeiro das Brisas" (ou similar)
4. Categoria: **Aluguel de temporada** ou **Propriedade de aluguel**
5. Preencha informações básicas
6. Vá para **Configurações** → **Instagram** → **Conectar conta**
7. Faça login com sua conta do Instagram

### Passo 1.3: Obter Instagram Business Account ID

Este ID é crucial para o workflow. Para encontrá-lo:

**Método 1 - Via Facebook Business Suite:**
1. Acesse https://business.facebook.com/
2. Selecione sua Página do Facebook
3. Vá em **Configurações** → **Instagram**
4. O ID aparecerá na URL ou nas configurações da conta

**Método 2 - Via Facebook Graph API Explorer:**
1. Acesse https://developers.facebook.com/tools/explorer/
2. Selecione sua Page no dropdown
3. No campo GET, digite: `me/instagram_business_account`
4. Clique em **Submit**
5. Você verá: `{"instagram_business_account": {"id": "123456789"}}`
6. **Copie esse ID** - você vai precisar dele!

---

## 🔧 2. Configuração do Facebook Graph API

### Passo 2.1: Criar App no Facebook Developers

1. Acesse https://developers.facebook.com/apps/
2. Clique em **Criar app**
3. Tipo de app: **Empresa**
4. Nome do app: "n8n Instagram Automation" (ou similar)
5. Email de contato: seu email
6. Clique em **Criar app**

### Passo 2.2: Adicionar Produto Instagram

1. No dashboard do app, clique em **Adicionar produto**
2. Encontre **Instagram** e clique em **Configurar**
3. No menu lateral, vá para **Instagram** → **Configurações básicas**

### Passo 2.3: Configurar Permissões

1. No menu do app, vá para **Permissões e recursos**
2. Solicite as seguintes permissões (clique em "Solicitar acesso avançado"):

   **Permissões necessárias:**
   - ✅ `instagram_basic` - Acesso básico ao Instagram
   - ✅ `instagram_content_publish` - Publicar conteúdo
   - ✅ `pages_read_engagement` - Ler engajamento da página
   - ✅ `pages_show_list` - Listar páginas

   **Nota:** Para uso pessoal/teste, você pode usar o app em "Modo de desenvolvimento". Para produção (mais de você usando), você precisará fazer "App Review".

### Passo 2.4: Gerar Access Token

**IMPORTANTE:** Você precisa de um **Long-Lived User Access Token** (não Short-Lived).

#### Método Recomendado - Via Graph API Explorer:

1. Acesse https://developers.facebook.com/tools/explorer/
2. No topo direito, selecione seu **App** criado
3. No dropdown **User or Page**, selecione sua **Facebook Page**
4. Em **Permissions**, adicione:
   ```
   instagram_basic
   instagram_content_publish
   pages_read_engagement
   pages_show_list
   ```
5. Clique em **Generate Access Token**
6. Faça login e autorize o app
7. **Copie o token gerado** (vai começar com `EAAA...`)

⚠️ **Este token ainda é Short-Lived (60 dias). Vamos convertê-lo para Long-Lived:**

#### Converter para Long-Lived Token:

**Método 1 - Via API (Recomendado):**

Use esta URL no navegador (substitua os valores):

```
https://graph.facebook.com/v23.0/oauth/access_token?grant_type=fb_exchange_token&client_id=SEU_APP_ID&client_secret=SEU_APP_SECRET&fb_exchange_token=SEU_SHORT_LIVED_TOKEN
```

Onde encontrar cada valor:
- **SEU_APP_ID**: Painel do App → Configurações → Básico → ID do App
- **SEU_APP_SECRET**: Painel do App → Configurações → Básico → Chave Secreta do App
- **SEU_SHORT_LIVED_TOKEN**: Token copiado do Graph Explorer

Resposta será algo como:
```json
{
  "access_token": "EAALongLivedToken...",
  "token_type": "bearer",
  "expires_in": 5183944
}
```

**Este novo token dura ~60 dias e é renovado automaticamente se usado regularmente!**

**Método 2 - Via n8n HTTP Request (Alternativo):**

Você pode criar um workflow no n8n com um HTTP Request node que faz essa conversão automaticamente.

### Passo 2.5: Configurar Credencial no n8n

1. No n8n, vá para **Credentials** (menu lateral)
2. Clique em **+ Add Credential**
3. Busque por **Facebook Graph API**
4. Preencha:
   - **Access Token**: Cole o Long-Lived Token gerado
5. Clique em **Save**
6. Teste a credencial (deve aparecer ✅ verde)

---

## 🤖 3. Configuração do OpenRouter

### Passo 3.1: Criar Conta no OpenRouter

1. Acesse https://openrouter.ai/
2. Clique em **Sign Up** (pode usar Google/GitHub)
3. Faça login na plataforma

### Passo 3.2: Gerar API Key

1. No dashboard, vá para **Keys** (https://openrouter.ai/keys)
2. Clique em **Create Key**
3. Nome: "n8n Instagram Automation"
4. Limite (opcional): defina um limite mensal de gastos (recomendo começar com $10-20/mês)
5. Clique em **Create**
6. **Copie a API Key** (começa com `sk-or-v1-...`)
7. ⚠️ **Guarde em local seguro** - ela só é mostrada uma vez!

### Passo 3.3: Adicionar Créditos

1. Vá para **Credits** (https://openrouter.ai/credits)
2. Clique em **Add Credits**
3. Adicione pelo menos **$5-10** para começar
4. OpenRouter oferece alguns modelos gratuitos também!

### Passo 3.4: Escolher Modelo de AI

O workflow vem configurado com **Claude 3.5 Sonnet** (modelo excelente para marketing), mas você pode escolher outros:

**Modelos Recomendados para Marketing de Instagram:**

| Modelo | Custo | Qualidade | Velocidade | Recomendação |
|--------|-------|-----------|------------|--------------|
| **Claude 3.5 Sonnet** | $$$ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | **MELHOR para captions criativas** |
| GPT-4 Turbo | $$$ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | Ótimo, mais caro |
| GPT-4o Mini | $ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | **MELHOR custo-benefício** |
| Gemini 1.5 Pro | $$ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | Bom equilíbrio |
| Llama 3.3 70B | Gratuito | ⭐⭐⭐ | ⭐⭐⭐⭐ | **Bom para começar sem gastar** |

**Custo estimado:**
- Caption de Instagram = ~200-500 tokens
- Com Claude 3.5 Sonnet: ~$0.003-0.007 por caption
- **100 captions/mês = ~$0.50-0.70** 💰

### Passo 3.5: Configurar Credencial no n8n

1. No n8n, vá para **Credentials**
2. Clique em **+ Add Credential**
3. Busque por **OpenRouter API**
4. Preencha:
   - **API Key**: Cole a chave copiada (`sk-or-v1-...`)
5. Clique em **Save**
6. Teste a credencial

---

## 📊 4. Configuração do Google Sheets

### Passo 4.1: Criar a Planilha

1. Acesse https://sheets.google.com/
2. Clique em **Em branco** para criar nova planilha
3. Renomeie para: **"Calendário Editorial Instagram"**

### Passo 4.2: Configurar Colunas

Use o template fornecido em `google-sheets-template.md`. Crie as colunas:

```
A: data_publicacao
B: horario_publicacao
C: pilar_tematico
D: tipo_conteudo
E: tema_post
F: imagem_url
G: cta
H: status
I: id_post_instagram
J: data_publicacao_real
K: observacoes
L: responsavel
```

### Passo 4.3: Configurar Dropdowns (Validação de Dados)

**Para coluna C (pilar_tematico):**
1. Selecione toda coluna C (clique no cabeçalho "C")
2. Menu **Dados** → **Validação de dados**
3. Critérios: **Lista de itens**
4. Cole: `Luxo Autêntico Baiano, Natureza Preservada, Experiências Ativas, Cultura e História, Família e Segurança`
5. Marque ✅ **Mostrar lista suspensa na célula**
6. Marque ✅ **Rejeitar entrada se os dados forem inválidos**
7. Clique **Salvar**

**Repita para:**
- Coluna D (tipo_conteudo): `Feed Post, Reel, Story, Carrossel`
- Coluna H (status): `agendado, publicado, cancelado, rascunho`

### Passo 4.4: Preencher Exemplos

Adicione 2-3 linhas de exemplo para testar:

| A | B | C | D | E | F | G | H |
|---|---|---|---|---|---|---|---|
| 2025-11-20 | 18:00 | Luxo Autêntico Baiano | Feed Post | Pôr do sol na piscina infinita | https://i.imgur.com/abc123.jpg | Link na bio | agendado |

### Passo 4.5: Obter ID da Planilha

O ID está na URL da planilha:
```
https://docs.google.com/spreadsheets/d/1A2B3C4D5E6F7G8H9I0J/edit
                                       ^^^^^^^^^^^^^^^^^^^^
                                       Esse é o ID
```

**Copie esse ID** - você vai precisar no workflow!

### Passo 4.6: Configurar Credencial Google no n8n

**Método OAuth2 (Recomendado):**

1. No n8n, vá para **Credentials**
2. Clique em **+ Add Credential**
3. Busque por **Google Sheets OAuth2 API**
4. Clique em **Connect my account**
5. Faça login com sua conta Google
6. Autorize o acesso ao Google Sheets
7. Clique em **Save**

**Método Service Account (Alternativo - para uso avançado):**

Se quiser usar Service Account (mais seguro para produção):
1. Siga guia oficial: https://docs.n8n.io/integrations/builtin/credentials/google/oauth-generic/
2. Crie Service Account no Google Cloud Console
3. Baixe JSON de credenciais
4. Cole no n8n

---

## 📥 5. Importação do Workflow no n8n

### Passo 5.1: Importar Workflow

1. Abra o n8n
2. Clique em **Workflows** no menu lateral
3. Clique em **+ Add workflow**
4. No canto superior direito, clique nos **três pontos (⋮)**
5. Selecione **Import from file**
6. Selecione o arquivo `instagram-automation-workflow.json`
7. Clique em **Import**

### Passo 5.2: Configurar IDs e Credenciais

Agora você precisa atualizar alguns valores no workflow. Clique em cada node e atualize:

#### Node: "Ler Calendário Editorial"
- **Document**: Selecione sua planilha ou cole o ID
- **Sheet**: Selecione "Posts" (ou como nomeou a aba)
- **Credential**: Selecione a credencial Google configurada

#### Node: "OpenRouter AI Model"
- **Model**: `anthropic/claude-3.5-sonnet` (ou escolha outro)
- **Temperature**: 0.8 (criatividade alta)
- **Max Tokens**: 500
- **Credential**: Selecione a credencial OpenRouter

#### Node: "Formatar Post Instagram"
- Encontre a linha `ig_user_id`
- Substitua `YOUR_INSTAGRAM_BUSINESS_ACCOUNT_ID` pelo ID copiado no Passo 1.3

#### Node: "Criar Container no Instagram"
- **Credential**: Selecione a credencial Facebook Graph API

#### Node: "Publicar no Instagram"
- **Credential**: Selecione a credencial Facebook Graph API

#### Node: "Atualizar Status na Planilha"
- **Document**: Mesma planilha
- **Credential**: Mesma credencial Google

### Passo 5.3: Salvar Workflow

1. Clique em **Save** (canto superior direito)
2. Nome: "Instagram Automation - Casa Trancoso"
3. Tags: `instagram`, `social-media`, `automation`, `ai`

---

## ✅ 6. Teste e Ativação

### Passo 6.1: Teste Manual (IMPORTANTE!)

**Antes de ativar o schedule, teste manualmente:**

1. Na sua planilha Google Sheets, adicione uma linha de teste:
   ```
   data_publicacao: HOJE (formato: 2025-11-15)
   horario_publicacao: 10:00
   pilar_tematico: Luxo Autêntico Baiano
   tipo_conteudo: Feed Post
   tema_post: Teste - pôr do sol na piscina
   imagem_url: [URL de uma imagem de teste pública]
   cta: Este é um teste do sistema
   status: agendado
   ```

2. No workflow do n8n, clique em **Execute Workflow** (botão play no canto inferior direito)

3. **Observe a execução**:
   - ✅ Verde = sucesso
   - ❌ Vermelho = erro (clique para ver detalhes)

4. **Verifique cada node**:
   - "Ler Calendário Editorial" → deve mostrar os dados da planilha
   - "Filtrar Posts de Hoje" → deve mostrar apenas a linha de teste
   - "Gerar Caption com AI" → deve mostrar a caption gerada
   - "Formatar Post Instagram" → deve mostrar caption + hashtags
   - "Criar Container no Instagram" → deve retornar `{id: "123..."}`
   - "Publicar no Instagram" → deve retornar `{id: "456..."}`
   - "Atualizar Status na Planilha" → deve marcar como "publicado"

5. **Confira no Instagram** se o post foi publicado!

### Passo 6.2: Troubleshooting de Teste

**Erro comum 1:** "Access token invalid"
- ✅ Solução: Regenere o Long-Lived Token e atualize credencial

**Erro comum 2:** "Image URL not accessible"
- ✅ Solução: Verifique se a URL da imagem é pública e direta (.jpg, .png)
- Teste abrindo a URL em aba anônima do navegador

**Erro comum 3:** "Instagram account is not a Business Account"
- ✅ Solução: Volte ao Passo 1.1 e converta para Business

**Erro comum 4:** "Rate limit exceeded"
- ✅ Solução: Instagram permite 50 posts/24h. Aguarde ou use conta de teste.

**Erro comum 5:** "No rows returned from filter"
- ✅ Solução: Confira se a data na planilha está no formato correto (AAAA-MM-DD) e é hoje

### Passo 6.3: Ativar Workflow (Produção)

**Só ative depois de testar com sucesso!**

1. No workflow, clique no toggle **Inactive** (canto superior direito)
2. Mude para **Active**
3. O workflow agora executará automaticamente **todo dia às 9h da manhã**

### Passo 6.4: Monitorar Execuções

1. Vá para **Executions** no menu lateral do n8n
2. Veja histórico de execuções:
   - ✅ Verde = sucesso
   - ⚠️ Amarelo = aviso
   - ❌ Vermelho = erro
3. Clique em qualquer execução para ver detalhes

---

## 🔍 7. Troubleshooting

### Problema: "Token expired"

**Causa:** Access token do Facebook expirou (mesmo Long-Lived expira após ~60 dias de inatividade)

**Solução:**
1. Volte ao Passo 2.4
2. Gere novo Long-Lived Token
3. Atualize credencial no n8n
4. Teste novamente

### Problema: "Cannot read property 'text' of undefined"

**Causa:** AI node não está retornando output esperado

**Solução:**
1. Verifique se a credencial OpenRouter está válida
2. Confirme que tem créditos disponíveis
3. Teste o modelo diretamente em https://openrouter.ai/playground
4. Ajuste o prompt se necessário

### Problema: "Instagram API limit reached"

**Causa:** Ultrapassou limite de 50 posts/24h

**Solução:**
1. Consulte limite atual: `GET /{ig-user-id}/content_publishing_limit`
2. Aguarde 24h ou ajuste frequência de posts
3. Para teste, use Facebook Page de teste

### Problema: "Image format not supported"

**Causa:** Formato ou tamanho da imagem incompatível

**Solução:**
1. Formatos aceitos: JPG, PNG
2. Tamanho máximo: 8MB
3. Resolução mínima: 320x320px
4. Resolução recomendada: 1080x1080px (quadrado) ou 1080x1350px (retrato)

### Problema: "Workflow não executa automaticamente"

**Causa:** Schedule trigger não configurado ou workflow inativo

**Solução:**
1. Verifique se workflow está **Active** (toggle verde)
2. Confirme horário do schedule (node "Agendar Posts Diários")
3. Verifique timezone do servidor n8n
4. Teste manualmente com "Execute Workflow"

### Problema: "Caption muito curta/longa"

**Causa:** Prompt AI precisa de ajuste

**Solução:**
1. Vá para node "Construir Prompt AI"
2. Ajuste parâmetro `user_prompt`:
   - Para captions mais longas: "Máximo 200 palavras"
   - Para captions mais curtas: "Máximo 100 palavras"
3. Ajuste `temperature` no OpenRouter Model:
   - Mais criativo: 0.9-1.0
   - Mais conservador: 0.6-0.7

---

## 📊 Monitoramento e Métricas

### KPIs para Acompanhar:

1. **Taxa de Sucesso de Publicação**
   - Meta: >95% dos posts agendados publicados com sucesso
   - Onde ver: n8n Executions

2. **Custo por Caption (OpenRouter)**
   - Meta: <$0.01 por caption
   - Onde ver: OpenRouter dashboard

3. **Performance no Instagram**
   - Alcance médio por post
   - Engajamento (likes + comments + saves)
   - Taxa de conversão (cliques no link da bio)
   - Onde ver: Instagram Insights

### Dashboard Recomendado:

Use Google Sheets para criar dashboard simples:

| Métrica | Meta | Atual | Status |
|---------|------|-------|--------|
| Posts publicados/semana | 15-20 | 18 | ✅ |
| Taxa de sucesso | >95% | 97% | ✅ |
| Custo AI/mês | <$10 | $6.50 | ✅ |
| Alcance médio | 2000+ | 2450 | ✅ |
| Engagement rate | >4% | 5.2% | ✅ |

---

## 🎓 Próximos Passos

Depois de dominar o básico:

1. **Adicione webhook** para postar via Telegram/WhatsApp
2. **Integre com Unsplash API** para imagens automáticas
3. **Crie workflow de Stories** (separado)
4. **Adicione Reels automation** (requer vídeos)
5. **Implemente A/B testing** de captions
6. **Configure analytics tracking** (UTM parameters)
7. **Adicione resposta automática** a comentários/DMs
8. **Integre com Airbnb API** para sincronizar disponibilidade

---

## 📞 Suporte

**Documentação oficial:**
- n8n: https://docs.n8n.io/
- Facebook Graph API: https://developers.facebook.com/docs/graph-api
- OpenRouter: https://openrouter.ai/docs
- Instagram API: https://developers.facebook.com/docs/instagram-api

**Comunidade:**
- n8n Community: https://community.n8n.io/
- Reddit r/n8n: https://reddit.com/r/n8n

---

## ✨ Checklist Final

Antes de considerar configuração completa:

- [ ] Instagram convertido para Business Account
- [ ] Facebook Page criada e vinculada
- [ ] Instagram Business Account ID copiado
- [ ] Facebook Developer App criado
- [ ] Permissões Instagram solicitadas e aprovadas
- [ ] Long-Lived Access Token gerado
- [ ] OpenRouter conta criada e créditos adicionados
- [ ] Google Sheets criado com estrutura correta
- [ ] Workflow importado no n8n
- [ ] Todas as credenciais configuradas e testadas
- [ ] IDs atualizados no workflow
- [ ] Teste manual executado com sucesso
- [ ] Post de teste apareceu no Instagram
- [ ] Workflow ativado
- [ ] Primeira semana de posts agendada
- [ ] Monitoramento configurado

**Parabéns! Seu Instagram está automatizado! 🎉**

---

## 💡 Dica de Ouro

**Comece pequeno e escale:**
1. Primeira semana: 3-4 posts apenas (testar e ajustar)
2. Segunda semana: 7-10 posts (aumentar gradualmente)
3. Terceira semana: 15-20 posts (ritmo ideal)

**Sempre revise captions geradas pela AI** antes de agendar para garantir qualidade e autenticidade!
