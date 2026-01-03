from flask import Flask, render_template,redirect,url_for,request,flash
from flask_login import LoginManager,login_user,login_required,logout_user,current_user
from db import db
from models import Usuario,Ferramenta,Alugueis
import hashlib
import os
from werkzeug.utils import secure_filename
import qrcode
import io
import base64
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'construsmart'
lm = LoginManager(app)
lm.login_view = 'login'
app.config['SQLALCHEMY_DATABASE_URI'] ="sqlite:///database.db"
db.init_app(app)
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'static', 'uploads')
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

def hash(txt):
   hash_obj = hashlib.sha256(txt.encode('utf-8'))
   return hash_obj.hexdigest()

@lm.user_loader
def user_loader(id):
    usuario = db.session.query(Usuario).filter_by(id=id).first()
    return usuario

@app.route("/")       
def home():
    return render_template("template_pag/index.html") 

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'GET':
     return render_template("Login/login.html") 
    elif request.method == 'POST':
       email = request.form['Emailfor']
       senha = request.form['pass']
    
    user = db.session.query(Usuario).filter_by(email=email ,senha_hash=hash(senha)).first()
    if not user :
        return 'usuario nao encontrado'
       

    login_user(user)
    return redirect (url_for('aluguel'))
    


@app.route("/cadastro",methods=['GET','POST'])
def cadastro():
   if request.method == 'GET':
    return render_template("Login/cadastro.html") 
   elif request.method == 'POST':
       nome = request.form['nomefor']
       Email= request.form['Emailfor']
       endereco = request.form['enderecofor']
       senha = request.form['pass']
       telefone = request.form['telefonefor'] 

       novo_usuario = Usuario(nome=nome,email=Email,endereco=endereco,senha_hash=hash(senha),telefone=telefone)
       db.session.add(novo_usuario)
       db.session.commit() 

       login_user(novo_usuario)

       return redirect(url_for('login'))


@app.route('/logout')
@login_required
def logout():
  logout_user()
  return redirect(url_for('aluguel'))

# Rota para a página "sobre"
@app.route("/sobre")
def sobre():
    return render_template("template_pag/about.html")

# Rota para a página "Ferramentas"
@app.route("/ferramentas")
def ferramentas():
    return render_template("template_pag/ferramentas.html")


# Rota para a página "contato"
@app.route("/contato")
def contato():
    return render_template("template_pag/contact.html")

# Rota para a página "aluguel"
@app.route("/aluguel", methods=['GET','POST'])
@login_required
def aluguel():
   if request.method == 'GET':
    return render_template("template_pag/aluguel.html")
 
   elif request.method == 'POST':
      nome_ferramenta = request.form['titulo']
      descricao = request.form['descricao']
      categoria = request.form['categoria']
      preço_diaria = request.form['preco_dia']
      localizacao = request.form['localizacao']
      

     # Upload da imagem
   imagem_file = request.files["imagem"]
   if imagem_file and imagem_file.filename != "":
            filename = secure_filename(imagem_file.filename)
            imagem_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            imagem_file.save(imagem_path)
            imagem = filename
   else:
            imagem = "default.png"  # caso não seja enviada nenhuma

   nova_ferramenta = Ferramenta(usuario_id=current_user.id ,nome=nome_ferramenta,descricao=descricao,categoria=categoria,preco_diaria=float(preço_diaria),localizacao=localizacao,imagem=imagem) 


   db.session.add(nova_ferramenta)
   db.session.commit() 
    
   flash('Sua ferramenta foi cadastrada e está disponível para aluguel!') 


   return redirect(url_for('ferramentas'))

# Rota para a página "marcenaria"
@app.route("/marcenaria")
def marcenaria():
    marcenaria = Ferramenta.query.filter_by(categoria='marcenaria').all()
    return render_template("template_pag/marcenaria.html",ferramentas=marcenaria)  

# Rota para a página "construçao"
@app.route("/construcao")
def construcao():
     construcao = Ferramenta.query.filter_by(categoria='construcao').all()
     return render_template("template_pag/construcao.html", ferramentas=construcao)  

# Rota para a página "soldagem"
@app.route("/soldagem")
def soldagem():
     soldagem = Ferramenta.query.filter_by(categoria='soldagem').all()
     return render_template("template_pag/soldagem.html",ferramentas=soldagem)


# Rota para a página "jardinagem"
@app.route("/jardinagem")
def jardinagem():
     jardinagem = Ferramenta.query.filter_by(categoria='jardinagem').all()
     return render_template("template_pag/jardinagem.html", ferramentas=jardinagem)


 # Rota para a página "eletrica"
@app.route("/eletrica")
def eletrica():
     eletrica = Ferramenta.query.filter_by(categoria='eletrica').all()
     return render_template("template_pag/eletrica.html",ferramentas=eletrica)


 # Rota para a página "corte"
@app.route("/corte")
def corte():
     corte = Ferramenta.query.filter_by(categoria='corte').all()
     return render_template("template_pag/corte.html",ferramentas=corte)

#rota que recebe o id da ferramenta.
@app.route('/alugar/<int:ferramenta_id>', methods=['GET', 'POST'])
@login_required
def alugar_ferramenta(ferramenta_id):
    ferramenta = Ferramenta.query.get_or_404(ferramenta_id)

    if request.method == 'POST':
        dias = int(request.form.get('dias'))

        valor_total = ferramenta.preco_diaria * dias
        taxa_site = valor_total * 0.10
        valor_locador = valor_total - taxa_site

        aluguel = Alugueis(
            ferramenta_id=ferramenta.id,
            locatario_id=current_user.id,
            locador_id=ferramenta.usuario_id,
            dias=dias,
            valor_total=valor_total,
            taxa_site=taxa_site,
            valor_locador=valor_locador,
            pago=False
        )

        db.session.add(aluguel)
        db.session.commit()

        return redirect(url_for('confirmar_aluguel', aluguel_id=aluguel.id))

    return render_template("template_pag/alugar.html", ferramenta=ferramenta)


@app.route('/confirmar-aluguel/<int:aluguel_id>')
@login_required
def confirmar_aluguel(aluguel_id):
    aluguel = Alugueis.query.get_or_404(aluguel_id)
    ferramenta = Ferramenta.query.get_or_404(aluguel.ferramenta_id)

    return render_template("template_pag/confirmar_aluguel.html",
                           ferramenta=ferramenta,
                           aluguel=aluguel)


@app.route('/pagamento/<int:aluguel_id>', methods=['GET', 'POST'])
@login_required
def pagamento(aluguel_id):
    aluguel = Alugueis.query.get_or_404(aluguel_id)
    ferramenta = Ferramenta.query.get_or_404(aluguel.ferramenta_id)

    if request.method == 'POST':
        # Simula confirmação de pagamento
        aluguel.pago = True
        db.session.commit()
        flash('Pagamento confirmado com sucesso! Contato do locador liberado.', 'success')
        return redirect(url_for('contato_locador', aluguel_id=aluguel.id))

    # Gera string para QR (simulado). Você pode personalizar o texto.
    pix_text = f"PIX SIMULADO | Aluguel #{aluguel.id} | R${aluguel.valor_total:.2f} | Ferramenta: {ferramenta.nome}"

    # Gerar QR Code em memória e converter para base64 para usar em <img>
    buffer = io.BytesIO()
    img = qrcode.make(pix_text)
    img.save(buffer, format="PNG")
    qr_code_b64 = base64.b64encode(buffer.getvalue()).decode()

    return render_template(
        "template_pag/pagamento.html",
        aluguel=aluguel,
        ferramenta=ferramenta,
        qr_code=qr_code_b64
    )
#rota que libera o contato com o locador apenas se for pago 
@app.route('/contato_locador/<int:aluguel_id>')
@login_required
def contato_locador(aluguel_id):
    aluguel = Alugueis.query.get_or_404(aluguel_id)
    if not aluguel.pago:
        flash('Pagamento não confirmado. Você só verá o contato após o pagamento.', 'danger')
        return redirect(url_for('home'))

    ferramenta = Ferramenta.query.get_or_404(aluguel.ferramenta_id)
    locador = Usuario.query.get_or_404(ferramenta.usuario_id)

    return render_template('template_pag/contato_locador.html', locador=locador, ferramenta=ferramenta,aluguel=aluguel)

#rota de confirmaçao de recebimento da ferramenta
@app.route('/confirmar_recebimento/<int:aluguel_id>', methods=['GET', 'POST'])
@login_required
def confirmar_recebimento(aluguel_id):
    aluguel = Alugueis.query.get_or_404(aluguel_id)
    ferramenta = Ferramenta.query.get_or_404(aluguel.ferramenta_id)

    # só permite se já pagou
    if not aluguel.pago:
        flash("Você só pode confirmar o recebimento após o pagamento.", "danger")
        return redirect(url_for('home'))

    if request.method == 'POST':
        comentarios = request.form.get('comentarios')
        foto = request.files.get('foto')

        nome_arquivo = None
        if foto:
            nome_arquivo = secure_filename(f"recebimento_{aluguel.id}.jpg")
            caminho = os.path.join(app.config['UPLOAD_FOLDER'], nome_arquivo)
            foto.save(caminho)

        aluguel.recebido = True
        aluguel.comentarios_recebimento = comentarios
        aluguel.foto_recebimento = nome_arquivo
        aluguel.data_recebimento = datetime.utcnow()

        db.session.commit()

        flash("Recebimento confirmado! Seu feedback foi enviado.", "success")
        return redirect(url_for('contato_locador', aluguel_id=aluguel.id))

    return render_template("template_pag/confirmar_recebimento.html", aluguel=aluguel,ferramenta=ferramenta,)

if __name__ == "__main__":
    with app.app_context():
     db.create_all()
    app.run(debug=True)
