from flask import Flask, render_template, request, jsonify
from datetime import datetime
import sqlite3
import os

app = Flask(__name__)
DB_PATH = os.path.join(os.path.dirname(__file__), "data", "unibot.db")

ISSUES = {
    "outlook": {
        "title": "Outlook não abre / não sincroniza",
        "short": "Outlook",
        "icon": "✉️",
        "sector": "DTI - Microsoft 365",
        "priority": "Média",
        "solution": [
            "Feche o Outlook completamente.",
            "Abra o Gerenciador de Tarefas e finalize processos OUTLOOK.EXE, se existirem.",
            "Confirme se a internet está funcionando.",
            "Abra o Outlook novamente.",
            "Se persistir, reinicie o computador.",
            "Se continuar, abra chamado para o DTI validar perfil, caixa e licença."
        ]
    },
    "teams": {
        "title": "Teams não entra / fica carregando",
        "short": "Teams",
        "icon": "💬",
        "sector": "DTI - Microsoft 365",
        "priority": "Média",
        "solution": [
            "Feche o Teams completamente.",
            "Tente acessar pelo navegador em teams.microsoft.com.",
            "Confirme se está usando o e-mail institucional correto.",
            "Verifique se a senha está funcionando em outros serviços.",
            "Se o erro persistir, abra chamado para validação da conta."
        ]
    },
    "senha": {
        "title": "Senha esquecida, expirada ou bloqueada",
        "short": "Senha",
        "icon": "🔐",
        "sector": "DTI - Contas e Acessos",
        "priority": "Alta",
        "solution": [
            "Confira se o usuário/e-mail foi digitado corretamente.",
            "Verifique se o Caps Lock está ativado.",
            "Tente acessar novamente em outro navegador.",
            "Caso apareça conta bloqueada, senha expirada ou credencial inválida, abra chamado para reset."
        ]
    },
    "wifi": {
        "title": "Wi-Fi ou internet sem conexão",
        "short": "Wi‑Fi",
        "icon": "📶",
        "sector": "DTI - Redes",
        "priority": "Alta",
        "solution": [
            "Desative e ative o Wi-Fi do equipamento.",
            "Esqueça a rede e conecte novamente.",
            "Confirme se está conectado à rede correta.",
            "Reinicie o equipamento.",
            "Se outros usuários também estiverem sem rede, abra chamado como possível incidente."
        ]
    },
    "impressora": {
        "title": "Impressora não imprime",
        "short": "Impressora",
        "icon": "🖨️",
        "sector": "DTI - Impressão",
        "priority": "Média",
        "solution": [
            "Verifique se a impressora está ligada.",
            "Confirme se há papel e toner.",
            "Selecione a impressora correta.",
            "Reinicie a impressora.",
            "Tente imprimir uma página de teste.",
            "Se persistir, abra chamado para verificação técnica."
        ]
    },
    "projetor": {
        "title": "Projetor, TV ou HDMI não funciona",
        "short": "Projetor/TV",
        "icon": "📽️",
        "sector": "DTI - Audiovisual",
        "priority": "Alta",
        "solution": [
            "Confira se o cabo HDMI/VGA está bem conectado.",
            "Pressione Windows + P e selecione 'Duplicar'.",
            "Verifique se a TV/projetor está na entrada correta.",
            "Reinicie o notebook, se possível.",
            "Se for aula em andamento, abra chamado para atendimento presencial."
        ]
    },
    "computador": {
        "title": "Computador lento ou travando",
        "short": "Computador",
        "icon": "💻",
        "sector": "DTI - Suporte Técnico",
        "priority": "Média",
        "solution": [
            "Reinicie o computador.",
            "Feche programas desnecessários.",
            "Verifique se há muitos arquivos ou abas abertas.",
            "Confirme se há espaço disponível em disco.",
            "Se for recorrente, abra chamado para análise de desempenho."
        ]
    },
    "sistema": {
        "title": "Portal, sistema ou site com erro",
        "short": "Sistemas",
        "icon": "🧩",
        "sector": "DTI - Sistemas Institucionais",
        "priority": "Média",
        "solution": [
            "Atualize a página.",
            "Limpe cache e cookies do navegador.",
            "Teste em guia anônima.",
            "Teste em outro navegador.",
            "Anote a mensagem de erro.",
            "Se continuar, abra chamado com print e descrição do erro."
        ]
    },
    "outros": {
        "title": "Outros / Solicitação geral",
        "short": "Outros",
        "icon": "✨",
        "sector": "DTI - Triagem",
        "priority": "Média",
        "solution": [
            "Descreva o problema ou solicitação com objetividade.",
            "Informe o local, setor, sala ou laboratório.",
            "Inclua prints ou mensagens de erro quando possível.",
            "O DTI fará a triagem e direcionará para o setor responsável."
        ]
    }
}

def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT NOT NULL,
            name TEXT NOT NULL,
            phone TEXT NOT NULL,
            location TEXT,
            sector TEXT NOT NULL,
            priority TEXT NOT NULL,
            issue_key TEXT NOT NULL,
            issue_title TEXT NOT NULL,
            description TEXT NOT NULL,
            status TEXT NOT NULL
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS resolved (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT NOT NULL,
            issue_key TEXT NOT NULL,
            issue_title TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

@app.before_request
def before_request():
    init_db()

@app.route("/")
def index():
    return render_template("index.html", issues=ISSUES)

@app.route("/api/ticket", methods=["POST"])
def create_ticket():
    payload = request.get_json(force=True)
    issue_key = payload.get("issue_key", "").strip()
    issue = ISSUES.get(issue_key)
    if not issue:
        return jsonify({"ok": False, "error": "Tipo de erro inválido."}), 400

    name = payload.get("name", "").strip()
    phone = payload.get("phone", "").strip()
    location = payload.get("location", "").strip()
    description = payload.get("description", "").strip()

    if not name or not phone:
        return jsonify({"ok": False, "error": "Informe nome e telefone para abrir o chamado."}), 400

    if not description:
        description = "Usuário tentou a solução orientada pelo UniBot, mas informou que o problema não foi resolvido."

    created_at = datetime.now().strftime("%d/%m/%Y %H:%M:%S")

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO tickets
        (created_at, name, phone, location, sector, priority, issue_key, issue_title, description, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        created_at, name, phone, location, issue["sector"], issue["priority"], issue_key,
        issue["title"], description, "Aberto"
    ))
    ticket_id = cur.lastrowid
    conn.commit()
    conn.close()

    with open(os.path.join(os.path.dirname(__file__), "data", "solicitacoes.txt"), "a", encoding="utf-8") as f:
        f.write(f"{created_at} | Chamado #{ticket_id} | {name} | {phone} | {location} | {issue['sector']} | {issue['priority']} | {issue['title']} | {description}\n")

    return jsonify({
        "ok": True,
        "ticket_id": ticket_id,
        "sector": issue["sector"],
        "priority": issue["priority"],
        "message": f"Chamado #{ticket_id} aberto com sucesso."
    })

@app.route("/api/resolved", methods=["POST"])
def mark_resolved():
    payload = request.get_json(force=True)
    issue_key = payload.get("issue_key", "").strip()
    issue = ISSUES.get(issue_key)
    if not issue:
        return jsonify({"ok": False}), 400

    created_at = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("INSERT INTO resolved (created_at, issue_key, issue_title) VALUES (?, ?, ?)", (created_at, issue_key, issue["title"]))
    conn.commit()
    conn.close()

    with open(os.path.join(os.path.dirname(__file__), "data", "resolvidos.txt"), "a", encoding="utf-8") as f:
        f.write(f"{created_at} | Resolvido pelo UniBot | {issue['title']}\n")

    return jsonify({"ok": True, "message": "Perfeito. O atendimento foi registrado como resolvido pelo UniBot."})

@app.route("/dashboard")
def dashboard():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM tickets")
    total_tickets = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM resolved")
    total_resolved = cur.fetchone()[0]
    cur.execute("SELECT id, created_at, name, phone, location, sector, priority, issue_title, status FROM tickets ORDER BY id DESC LIMIT 30")
    tickets = cur.fetchall()
    cur.execute("SELECT sector, COUNT(*) FROM tickets GROUP BY sector ORDER BY COUNT(*) DESC")
    by_sector = cur.fetchall()
    conn.close()
    return render_template("dashboard.html", total_tickets=total_tickets, total_resolved=total_resolved, tickets=tickets, by_sector=by_sector)

if __name__ == "__main__":
    init_db()
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
