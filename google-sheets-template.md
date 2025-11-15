# 📊 Template Google Sheets - Calendário Editorial Instagram

## Estrutura da Planilha

Crie uma planilha no Google Sheets com o nome **"Calendário Editorial Instagram"** e configure as seguintes colunas:

### Colunas (A até L):

| Coluna | Nome | Tipo | Descrição | Exemplo |
|--------|------|------|-----------|---------|
| A | **data_publicacao** | Data | Data agendada para publicação (formato: AAAA-MM-DD) | 2025-11-20 |
| B | **horario_publicacao** | Texto | Horário ideal para publicar | 18:00 |
| C | **pilar_tematico** | Dropdown | Pilar de marketing | Luxo Autêntico Baiano |
| D | **tipo_conteudo** | Dropdown | Tipo de post | Feed Post |
| E | **tema_post** | Texto | Tema/descrição do post | Pôr do sol na piscina infinita com vista para o golfe |
| F | **imagem_url** | URL | Link público da imagem | https://drive.google.com/uc?id=... |
| G | **cta** | Texto | Call-to-action desejado | Link na bio para ver disponibilidade |
| H | **status** | Dropdown | Status do post | agendado / publicado / cancelado |
| I | **id_post_instagram** | Texto | ID do post publicado (preenchido automaticamente) | |
| J | **data_publicacao_real** | Data/Hora | Quando foi realmente publicado (automático) | |
| K | **observacoes** | Texto | Notas internas | Foto tirada na golden hour |
| L | **responsavel** | Texto | Quem criou/agendou | João Silva |

---

## Configuração de Dropdowns

### Coluna C - **pilar_tematico**:
```
Luxo Autêntico Baiano
Natureza Preservada
Experiências Ativas
Cultura e História
Família e Segurança
```

### Coluna D - **tipo_conteudo**:
```
Feed Post
Reel
Story
Carrossel
```

### Coluna H - **status**:
```
agendado
publicado
cancelado
rascunho
```

---

## Como Configurar Dropdowns no Google Sheets:

1. Selecione toda a coluna (ex: coluna C)
2. Menu **Dados** → **Validação de dados**
3. Critérios: **Lista de itens**
4. Digite os valores separados por vírgula ou selecione "Lista de um intervalo"
5. Marque **Mostrar lista suspensa na célula**
6. Clique em **Salvar**

---

## Exemplos de Linhas Preenchidas

### Exemplo 1 - Luxo Autêntico Baiano (Feed Post)
| A | B | C | D | E | F | G | H |
|---|---|---|---|---|---|---|---|
| 2025-11-21 | 18:00 | Luxo Autêntico Baiano | Feed Post | Amanhecer na varanda com café baiano servido em cerâmica artesanal local | https://i.imgur.com/example1.jpg | Reserve sua experiência pelo link da bio | agendado |

### Exemplo 2 - Natureza Preservada (Reel)
| A | B | C | D | E | F | G | H |
|---|---|---|---|---|---|---|---|
| 2025-11-22 | 11:00 | Natureza Preservada | Reel | Caminhada até Praia do Espelho com piscinas naturais e falésias coloridas | https://i.imgur.com/example2.mp4 | Marque quem você traria para esse paraíso | agendado |

### Exemplo 3 - Experiências Ativas (Feed Post)
| A | B | C | D | E | F | G | H |
|---|---|---|---|---|---|---|---|
| 2025-11-23 | 17:00 | Experiências Ativas | Feed Post | Vista do buraco 14 do Terravista Golf Course - um dos mais belos do mundo | https://i.imgur.com/example3.jpg | Link na bio para pacotes golf + hospedagem | agendado |

### Exemplo 4 - Cultura e História (Carrossel)
| A | B | C | D | E | F | G | H |
|---|---|---|---|---|---|---|---|
| 2025-11-24 | 19:00 | Cultura e História | Carrossel | Jantar no Quadrado: Capim Santo, casinhas coloridas e Igreja histórica de 1656 | https://i.imgur.com/example4.jpg | Deslize para ver o roteiro gastronômico completo | agendado |

### Exemplo 5 - Família e Segurança (Feed Post)
| A | B | C | D | E | F | G | H |
|---|---|---|---|---|---|---|---|
| 2025-11-25 | 12:00 | Família e Segurança | Feed Post | Crianças brincando livremente na piscina do condomínio fechado Outeiro das Brisas | https://i.imgur.com/example5.jpg | Segurança 24h para sua família aproveitar com tranquilidade | agendado |

---

## Estratégia de Preenchimento

### Frequência Recomendada (baseada na pesquisa de marketing):
- **3-5 posts no Feed por semana** (terça, quinta, sábado)
- **3-4 Reels semanais** (segunda, quarta, sexta, domingo)
- **Stories diários** (pode usar workflow separado)

### Distribuição de Conteúdo:
- **60-70%** → Propriedade (casa, piscina, suítes, áreas gourmet)
- **20-25%** → Lifestyle e experiências (praias, golf, gastronomia)
- **10-15%** → Destino regional (Trancoso, Praia do Espelho, Quadrado)
- **5-10%** → Conteúdo gerado por hóspedes (UGC)

### Melhores Horários (público brasileiro):
- **Quinta-feira 18h** ⭐ MELHOR HORÁRIO
- **Sexta-feira 18h-21h** ⭐
- **Sábado/Domingo 11h-13h**
- Evite: antes das 6h e depois das 22h

---

## Hospedagem de Imagens

### Opções Recomendadas:

1. **Google Drive** (Mais Fácil):
   - Upload da imagem para Google Drive
   - Clique com botão direito → Compartilhar → "Qualquer pessoa com o link pode visualizar"
   - Copie o ID do arquivo (string após `/d/` e antes de `/view`)
   - Use o formato: `https://drive.google.com/uc?export=view&id=SEU_ID_AQUI`

2. **Imgur** (Recomendado):
   - Crie conta gratuita em https://imgur.com
   - Upload da imagem
   - Copie o link direto (termina em .jpg, .png, etc.)

3. **Cloudinary** (Profissional):
   - Melhor performance e otimização automática
   - Plano gratuito: 25GB de armazenamento

### ⚠️ Importante:
- Use URLs públicas e diretas (não links de "visualizar" do Google Drive sem conversão)
- Imagens devem estar em alta resolução (mínimo 1080x1080 para posts quadrados)
- Formato recomendado: JPG ou PNG
- Tamanho máximo: 8MB por imagem

---

## Template Pronto para Download

**Link para copiar template:**
[Fazer uma cópia desta planilha →](https://docs.google.com/spreadsheets/d/YOUR_TEMPLATE_ID/copy)

### Passos para usar o template:
1. Clique em "Fazer uma cópia"
2. Renomeie para "Calendário Editorial Instagram - Casa Trancoso"
3. Preencha com seus posts agendados
4. Copie o ID da planilha (está na URL após `/d/`)
5. Cole o ID no workflow do n8n

---

## Planejamento Semanal Sugerido

### Semana Modelo - Novembro/Dezembro (Alta Temporada):

| Dia | Horário | Pilar | Tipo | Tema |
|-----|---------|-------|------|------|
| Segunda | 17:00 | Experiências Ativas | Reel | Kitesurf na Praia dos Nativos |
| Terça | 18:00 | Luxo Autêntico Baiano | Feed Post | Pôr do sol na piscina infinita |
| Quarta | 11:00 | Natureza Preservada | Reel | Tour pela Praia do Espelho |
| Quinta | 18:00 ⭐ | Família e Segurança | Feed Post | Área kids do condomínio |
| Sexta | 19:00 | Cultura e História | Carrossel | Gastronomia do Quadrado |
| Sábado | 12:00 | Luxo Autêntico Baiano | Feed Post | Café da manhã na varanda |
| Domingo | 11:00 | Natureza Preservada | Reel | Amanhecer nas falésias |

---

## Dicas de Ouro:

✅ **Agende com 1-2 semanas de antecedência** para ter tempo de criar conteúdo de qualidade

✅ **Alta temporada (dez-mar)**: comunique 4-6 meses antes para capturar reservas

✅ **Use a coluna de observações** para registrar insights (ex: "esse post teve muito engajamento")

✅ **Revise status semanalmente** para garantir que tudo está sendo publicado

✅ **Mantenha backup** das imagens em múltiplos lugares

✅ **Teste links de imagem** antes de agendar (abra a URL no navegador)

---

## Próximos Passos:

1. ✅ Criar planilha com essa estrutura
2. ✅ Configurar dropdowns
3. ✅ Fazer upload de 10-15 imagens de alta qualidade
4. ✅ Preencher primeira semana de posts
5. ✅ Testar manualmente os links de imagem
6. ✅ Conectar planilha ao workflow n8n
