from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse
from datetime import datetime, timezone, timedelta
import json
import sqlite3
import uuid


BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "atendimentos.db"
PORT = 4173

SOLICITACOES_INICIAIS = [
    (
        "atd-20260520-001",
        "Marcia Aparecida Nunes",
        "(11) 98742-1830",
        "Cadastro/Atualização de dados",
        "Concluído",
        "Atualizar telefone da ficha da família e incluir novo endereço informado após a mudança para a Vila Medeiros.",
        "2026-05-20T13:42:00-03:00",
    ),
    (
        "atd-20260521-002",
        "Carlos Eduardo Martins",
        "(11) 94168-5527",
        "Agendamento",
        "Concluído",
        "Solicitou horário para conversa com a liderança no sábado pela manhã. Confirmado por mensagem.",
        "2026-05-21T18:16:00-03:00",
    ),
    (
        "atd-20260522-003",
        "Neide Ferreira dos Santos",
        "(11) 97631-4098",
        "Dúvida ou orientação",
        "Em andamento",
        "Pediu orientação sobre inscrição em atividade do ministério infantil para duas crianças. Aguardando retorno da responsável.",
        "2026-05-22T12:08:00-03:00",
    ),
    (
        "atd-20260523-004",
        "João Batista Almeida",
        "(11) 95324-7716",
        "Suporte/Atendimento",
        "Pendente",
        "Informou dificuldade para receber os avisos da igreja pelo celular. Verificar se o número está correto na lista.",
        "2026-05-23T20:31:00-03:00",
    ),
    (
        "atd-20260524-005",
        "Renata Cristina Lopes",
        "(11) 99218-6043",
        "Agendamento",
        "Em andamento",
        "Quer reservar uma data para apresentação de criança. Falta confirmar disponibilidade da agenda do mês.",
        "2026-05-24T15:55:00-03:00",
    ),
    (
        "atd-20260525-006",
        "Paulo Henrique Azevedo",
        "(11) 96405-2291",
        "Outro",
        "Concluído",
        "Entregou comprovante referente a doação de cesta básica. Registro feito para controle interno.",
        "2026-05-25T14:27:00-03:00",
    ),
    (
        "atd-20260526-007",
        "Eliane Maria Ribeiro",
        "(11) 99836-1452",
        "Cadastro/Atualização de dados",
        "Concluído",
        "Incluída no cadastro de visitantes frequentes. Informou preferência por contato via WhatsApp.",
        "2026-05-26T21:04:00-03:00",
    ),
    (
        "atd-20260527-008",
        "Roberto Lima da Costa",
        "(11) 93472-8105",
        "Dúvida ou orientação",
        "Pendente",
        "Perguntou sobre horários dos cultos durante a semana e pediu para receber a programação atualizada.",
        "2026-05-27T16:19:00-03:00",
    ),
    (
        "atd-20260528-009",
        "Aline Souza Pereira",
        "(11) 97150-3364",
        "Suporte/Atendimento",
        "Em andamento",
        "Solicitou apoio para localizar registro anterior de atendimento feito em abril. Conferir anotações antigas.",
        "2026-05-28T13:11:00-03:00",
    ),
    (
        "atd-20260529-010",
        "Sergio Antonio Campos",
        "(11) 94583-0972",
        "Agendamento",
        "Concluído",
        "Agendada visita para terça-feira à tarde. Responsável avisado no grupo interno.",
        "2026-05-29T19:48:00-03:00",
    ),
    (
        "atd-20260530-011",
        "Luciana Gomes Batista",
        "(11) 98924-7650",
        "Outro",
        "Pendente",
        "Pediu informação sobre campanha de arrecadação de roupas. Separar lista de itens que ainda estão sendo recebidos.",
        "2026-05-30T17:36:00-03:00",
    ),
    (
        "atd-20260531-012",
        "Wesley Rodrigues Moraes",
        "(11) 93615-4288",
        "Cadastro/Atualização de dados",
        "Em andamento",
        "Solicitou correção do sobrenome no cadastro. Falta conferir grafia no documento apresentado.",
        "2026-05-31T12:22:00-03:00",
    ),
    (
        "atd-20260601-013",
        "Patricia Helena Duarte",
        "(11) 97704-2196",
        "Dúvida ou orientação",
        "Pendente",
        "Busca orientação sobre participação em grupo de mulheres. Encaminhar contato da responsável pelo grupo.",
        "2026-06-01T14:03:00-03:00",
    ),
    (
        "atd-20260601-014",
        "André Luiz Carvalho",
        "(11) 95267-3841",
        "Suporte/Atendimento",
        "Em andamento",
        "Relatou que não conseguiu abrir o aviso enviado no celular. Verificar se o arquivo foi enviado em formato adequado.",
        "2026-06-01T20:17:00-03:00",
    ),
    (
        "atd-20260602-015",
        "Sandra Regina Monteiro",
        "(11) 99106-5738",
        "Agendamento",
        "Pendente",
        "Solicitou retorno para marcar atendimento presencial ainda nesta semana, de preferência após as 18h.",
        "2026-06-02T11:46:00-03:00",
    ),
    (
        "atd-20260602-016",
        "Milton José Fernandes",
        "(11) 94018-6529",
        "Outro",
        "Concluído",
        "Passou para confirmar recebimento de cesta básica pela família indicada no mês anterior.",
        "2026-06-02T15:12:00-03:00",
    ),
]


def conectar():
    conexao = sqlite3.connect(DB_PATH)
    conexao.row_factory = sqlite3.Row
    return conexao


def inicializar_banco():
    with conectar() as conexao:
        conexao.execute(
            """
            CREATE TABLE IF NOT EXISTS atendimentos (
                id TEXT PRIMARY KEY,
                nome TEXT NOT NULL,
                telefone TEXT NOT NULL,
                servico TEXT NOT NULL,
                status TEXT NOT NULL,
                observacoes TEXT,
                data TEXT NOT NULL
            )
            """
        )

        total = conexao.execute("SELECT COUNT(*) FROM atendimentos").fetchone()[0]
        if total == 0:
            conexao.executemany(
                """
                INSERT INTO atendimentos
                (id, nome, telefone, servico, status, observacoes, data)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                SOLICITACOES_INICIAIS,
            )


def listar_atendimentos():
    with conectar() as conexao:
        registros = conexao.execute(
            """
            SELECT id, nome, telefone, servico, status, observacoes, data
            FROM atendimentos
            ORDER BY data DESC
            """
        ).fetchall()

    return [dict(registro) for registro in registros]


def criar_atendimento(dados):
    campos_obrigatorios = ["nome", "telefone", "servico", "status"]
    if any(not str(dados.get(campo, "")).strip() for campo in campos_obrigatorios):
        raise ValueError("Preencha os campos obrigatorios.")

    agora_sp = datetime.now(timezone(timedelta(hours=-3))).isoformat(timespec="seconds")
    atendimento = {
        "id": f"atd-{uuid.uuid4().hex[:12]}",
        "nome": dados["nome"].strip(),
        "telefone": dados["telefone"].strip(),
        "servico": dados["servico"].strip(),
        "status": dados["status"].strip(),
        "observacoes": dados.get("observacoes", "").strip(),
        "data": agora_sp,
    }

    with conectar() as conexao:
        conexao.execute(
            """
            INSERT INTO atendimentos
            (id, nome, telefone, servico, status, observacoes, data)
            VALUES (:id, :nome, :telefone, :servico, :status, :observacoes, :data)
            """,
            atendimento,
        )

    return atendimento


def excluir_atendimento(atendimento_id):
    with conectar() as conexao:
        cursor = conexao.execute(
            "DELETE FROM atendimentos WHERE id = ?",
            (atendimento_id,),
        )

    return cursor.rowcount > 0


class AplicacaoHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=BASE_DIR, **kwargs)

    def enviar_json(self, status, conteudo):
        resposta = json.dumps(conteudo, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(resposta)))
        self.end_headers()
        self.wfile.write(resposta)

    def do_GET(self):
        caminho = urlparse(self.path).path

        if caminho == "/api/atendimentos":
            self.enviar_json(200, listar_atendimentos())
            return

        if caminho == "/":
            self.path = "/index.html"

        super().do_GET()

    def do_POST(self):
        caminho = urlparse(self.path).path

        if caminho != "/api/atendimentos":
            self.enviar_json(404, {"erro": "Rota nao encontrada."})
            return

        tamanho = int(self.headers.get("Content-Length", 0))
        corpo = self.rfile.read(tamanho).decode("utf-8")

        try:
            dados = json.loads(corpo or "{}")
            atendimento = criar_atendimento(dados)
            self.enviar_json(201, atendimento)
        except (json.JSONDecodeError, ValueError) as erro:
            self.enviar_json(400, {"erro": str(erro)})

    def do_DELETE(self):
        caminho = urlparse(self.path).path
        prefixo = "/api/atendimentos/"

        if not caminho.startswith(prefixo):
            self.enviar_json(404, {"erro": "Rota nao encontrada."})
            return

        atendimento_id = unquote(caminho[len(prefixo):])

        if excluir_atendimento(atendimento_id):
            self.enviar_json(200, {"ok": True})
        else:
            self.enviar_json(404, {"erro": "Atendimento nao encontrado."})


if __name__ == "__main__":
    inicializar_banco()
    servidor = ThreadingHTTPServer(("127.0.0.1", PORT), AplicacaoHandler)
    print(f"Aplicacao rodando em http://127.0.0.1:{PORT}")
    servidor.serve_forever()
