from db import db
from flask_login import UserMixin
from datetime import datetime

class Usuario(UserMixin, db.Model):
    __tablename__ = 'usuarios'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    nome = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    senha_hash = db.Column(db.String(255), nullable=False)
    telefone = db.Column(db.String(20))
    endereco = db.Column(db.String(255))
    tipo_usuario = db.Column(db.String(50), default='locatario')

    ferramentas = db.relationship("Ferramenta", backref="dono", lazy=True)
    avaliacoes = db.relationship("Avaliacao", backref="avaliador", lazy=True)


class Ferramenta(db.Model):
    __tablename__ = 'ferramentas'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    nome = db.Column(db.String(150), nullable=False)
    descricao = db.Column(db.Text, nullable=False)
    preco_diaria = db.Column(db.Float, nullable=False)
    disponivel = db.Column(db.Boolean, default=True)
    imagem = db.Column(db.String(255))
    categoria = db.Column(db.String(150), nullable=False)
    localizacao = db.Column(db.String(100), nullable=False)

    alugueis = db.relationship("Alugueis", backref="ferramenta", lazy=True)


class Alugueis(db.Model):
    __tablename__ = 'alugueis'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    ferramenta_id = db.Column(db.Integer, db.ForeignKey('ferramentas.id'), nullable=False)
    locador_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    locatario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)

    data_inicio = db.Column(db.Date)
    data_fim = db.Column(db.Date)

    valor_total = db.Column(db.Float, nullable=False)
    taxa_site = db.Column(db.Float, nullable=False)
    pago = db.Column(db.Boolean, default=False)
    dias = db.Column(db.Integer, nullable=False)
    valor_locador = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(50), default='pendente')

    recebido = db.Column(db.Boolean, default=False)
    comentario = db.Column(db.Text)
    foto_recebimento = db.Column(db.String(200))
    data_recebimento = db.Column(db.DateTime, default=None)

    avaliacoes = db.relationship("Avaliacao", backref="aluguel", lazy=True)


class Avaliacao(db.Model):
    __tablename__ = 'avaliacoes'

    id = db.Column(db.Integer, primary_key=True)
    aluguel_id = db.Column(db.Integer, db.ForeignKey('alugueis.id'), nullable=False)
    avaliador_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    nota = db.Column(db.Integer, nullable=False)
    comentario = db.Column(db.Text)
