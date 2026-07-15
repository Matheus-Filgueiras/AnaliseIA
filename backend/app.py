"""
TalentSync AI - Backend de Análise de Currículo
-------------------------------------------------
API Flask que recebe o texto de um currículo e devolve uma análise
(nota, pontos fortes, pontos a melhorar e habilidades detectadas).

Para rodar:
    pip install -r requirements.txt
    python app.py

O servidor sobe em http://localhost:5000
"""

import re
from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # libera acesso do frontend (arquivo HTML aberto localmente ou em outra porta)


# --------------------------------------------------------------------------
# Base de conhecimento usada pela análise
# --------------------------------------------------------------------------

# Categorias de competências técnicas, cada uma com um peso e uma lista de
# termos que contam como "presença" daquela competência no currículo.
SKILL_CATEGORIES = {
    "Linguagens de Programação": {
        "peso": 20,
        "termos": ["python", "javascript", "java", "typescript", "c#", "c++",
                   "php", "ruby", "go", "kotlin", "swift"],
    },
    "Desenvolvimento Web": {
        "peso": 15,
        "termos": ["html", "css", "react", "vue", "angular", "next.js",
                   "node.js", "django", "flask", "api rest", "rest api"],
    },
    "Dados e IA": {
        "peso": 20,
        "termos": ["sql", "machine learning", "inteligência artificial",
                   "pandas", "numpy", "power bi", "excel avançado",
                   "data science", "análise de dados"],
    },
    "Cloud e DevOps": {
        "peso": 15,
        "termos": ["aws", "azure", "gcp", "docker", "kubernetes", "ci/cd",
                   "git", "github", "linux"],
    },
    "Idiomas": {
        "peso": 10,
        "termos": ["inglês", "espanhol", "fluente", "avançado", "intermediário"],
    },
}

# Palavras que indicam histórico profissional / experiência
EXPERIENCE_TERMS = ["experiência", "atuei", "trabalhei", "responsável por",
                     "liderei", "gerenciei", "desenvolvi", "implementei",
                     "estágio", "júnior", "pleno", "sênior"]

# Palavras que indicam formação acadêmica
EDUCATION_TERMS = ["graduação", "formação", "bacharelado", "faculdade", "universidade",
                    "pós-graduação", "mestrado", "doutorado", "técnico",
                    "curso", "certificação", "certificado"]

# Indícios de dados de contato (importante para recrutadores conseguirem chamar)
CONTACT_PATTERNS = {
    "email": r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+",
    "telefone": r"(\(?\d{2}\)?\s?)?(\d{4,5}-?\d{4})",
    "linkedin": r"linkedin\.com/in/[a-zA-Z0-9_-]+",
}


def contem_termo(texto: str, termo: str) -> bool:
    """Verifica se o termo aparece no texto como palavra/expressão isolada,
    evitando falsos positivos (ex: 'java' dentro de 'javascript')."""
    padrao = r"(?<![a-zà-ú0-9#+.]){}(?![a-zà-ú0-9#+])".format(re.escape(termo))
    return re.search(padrao, texto, re.IGNORECASE) is not None


def detectar_skills(texto: str):
    """Varre o texto e retorna quais competências de cada categoria foram encontradas."""
    encontrados = {}
    for categoria, info in SKILL_CATEGORIES.items():
        termos_encontrados = [t for t in info["termos"] if contem_termo(texto, t)]
        if termos_encontrados:
            encontrados[categoria] = termos_encontrados
    return encontrados


def calcular_nota(texto: str):
    """Calcula a nota (0-100) e monta o feedback com base no conteúdo do currículo."""
    pontos_fortes = []
    pontos_a_melhorar = []
    nota = 0

    # 1. Competências técnicas por categoria
    skills_encontradas = detectar_skills(texto)
    for categoria, info in SKILL_CATEGORIES.items():
        if categoria in skills_encontradas:
            nota += info["peso"]
            termos = ", ".join(skills_encontradas[categoria][:4])
            pontos_fortes.append(f"{categoria}: identificado(s) {termos}.")
        else:
            pontos_a_melhorar.append(f"Nenhum termo de \"{categoria}\" encontrado.")

    # 2. Experiência profissional
    qtd_experiencia = sum(1 for termo in EXPERIENCE_TERMS if contem_termo(texto, termo))
    if qtd_experiencia >= 3:
        nota += 15
        pontos_fortes.append("Histórico profissional bem descrito, com verbos de ação.")
    elif qtd_experiencia >= 1:
        nota += 8
        pontos_a_melhorar.append("Descreva a experiência com mais detalhes e resultados.")
    else:
        pontos_a_melhorar.append("Nenhuma experiência profissional foi identificada.")

    # 3. Formação / certificações
    qtd_educacao = sum(1 for termo in EDUCATION_TERMS if contem_termo(texto, termo))
    if qtd_educacao >= 1:
        nota += 10
        pontos_fortes.append("Formação acadêmica ou certificações mencionadas.")
    else:
        pontos_a_melhorar.append("Adicione formação acadêmica ou cursos/certificações.")

    # 4. Dados de contato
    contatos_encontrados = [nome for nome, padrao in CONTACT_PATTERNS.items()
                             if re.search(padrao, texto, re.IGNORECASE)]
    if len(contatos_encontrados) >= 2:
        nota += 10
        pontos_fortes.append("Dados de contato completos (fácil de ser encontrado).")
    elif len(contatos_encontrados) == 1:
        nota += 5
        pontos_a_melhorar.append("Inclua mais formas de contato (e-mail, telefone, LinkedIn).")
    else:
        pontos_a_melhorar.append("Nenhum dado de contato encontrado (e-mail, telefone, LinkedIn).")

    # 5. Tamanho do texto (currículo muito curto raramente é competitivo)
    qtd_palavras = len(texto.split())
    if qtd_palavras < 50:
        pontos_a_melhorar.append("Currículo muito curto — detalhe mais suas experiências.")
    elif qtd_palavras > 600:
        pontos_a_melhorar.append("Currículo muito extenso — tente ser mais objetivo (1-2 páginas).")

    nota = max(0, min(100, nota))

    if nota >= 85:
        classificacao = "Excelente"
    elif nota >= 60:
        classificacao = "Bom"
    elif nota >= 35:
        classificacao = "Regular"
    else:
        classificacao = "Precisa de atenção"

    return {
        "nota": nota,
        "classificacao": classificacao,
        "pontos_fortes": pontos_fortes or ["Nenhum ponto forte identificado ainda."],
        "pontos_a_melhorar": pontos_a_melhorar,
        "skills_detectadas": skills_encontradas,
        "qtd_palavras": qtd_palavras,
    }


@app.route("/analyze", methods=["POST"])
def analyze():
    data = request.get_json(silent=True) or {}
    texto_original = data.get("text", "")

    if not texto_original or not texto_original.strip():
        return jsonify({"erro": "Envie o texto do currículo no campo 'text'."}), 400

    texto = texto_original.lower()
    resultado = calcular_nota(texto)
    return jsonify(resultado)


@app.route("/health", methods=["GET"])
def health():
    """Rota simples para o frontend checar se o servidor está no ar."""
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    app.run(debug=True, port=5000)
