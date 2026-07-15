# TalentSync AI — Analisador de Currículo

Projeto completo com **backend em Python (Flask)** e **frontend em HTML/CSS/JS**,
pronto para abrir no Visual Studio Code.

```
talentsync-ai/
├── backend/
│   ├── app.py            → API que analisa o currículo
│   └── requirements.txt  → dependências do Python
├── frontend/
│   └── index.html        → interface (abrir no navegador)
└── README.md
```

## Como rodar (passo a passo)

### 1. Abra a pasta no VS Code
`File > Open Folder...` e selecione a pasta `talentsync-ai`.

### 2. Rode o backend

No terminal do VS Code (`Terminal > New Terminal`):

```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate

pip install -r requirements.txt
python app.py
```

Se tudo der certo, o terminal vai mostrar algo como:

```
 * Running on http://127.0.0.1:5000
```

Deixe esse terminal aberto — é o servidor rodando.

### 3. Abra o frontend

Com o backend rodando, abra o arquivo `frontend/index.html`:

- Clique com o botão direito no arquivo dentro do VS Code e escolha
  **"Open with Live Server"** (extensão recomendada — instale a extensão
  *Live Server* pela aba de Extensões do VS Code), **ou**
- Dê duplo clique no arquivo para abrir direto no navegador.

A página mostra um indicador no rodapé do formulário: se aparecer
**"servidor local conectado"** em verde, está tudo funcionando.

### 4. Use

Cole o texto de um currículo na caixa e clique em **INICIAR ANÁLISE**.
O resultado aparece como um "relatório de varredura" com nota, pontos
fortes, pontos a melhorar e as competências técnicas identificadas.

## O que foi melhorado em relação à primeira versão

- **Backend**: lógica de pontuação por categorias (linguagens, web, dados/IA,
  cloud, idiomas), detecção de experiência, formação e dados de contato
  (e-mail/telefone/LinkedIn via regex), tratamento de erros (texto vazio,
  JSON inválido) e rota `/health` para o frontend checar a conexão.
- **Frontend**: layout autoral (tema de "scanner de documento"), estados de
  carregamento, tratamento de erro visível quando o backend está offline
  (a versão anterior falhava silenciosamente), contador de palavras/caracteres
  em tempo real e um relatório de resultado mais completo (nota, classificação,
  pontos fortes, pontos a melhorar e chips de competências).

## Próximos passos possíveis

- Trocar a lógica por uma chamada real a um modelo de linguagem (ex: API da
  Anthropic ou OpenAI) para uma análise mais profunda e com sugestões em texto livre.
- Adicionar upload de PDF/DOCX (com extração de texto no backend).
- Persistir histórico de análises em um banco de dados (SQLite, por exemplo).
