from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_login import LoginManager, login_user, logout_user, login_required, UserMixin, current_user

app = Flask(__name__)
app.secret_key = 'sua_chave_secreta_muito_segura_aqui'

# SQLite database
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///usuarios.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
bcrypt = Bcrypt(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Faça login para acessar esta página.'

# Modelo de usuário
class Usuario(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False, unique=True)
    data_nascimento = db.Column(db.String(20))
    senha_hash = db.Column(db.String(128), nullable=False)

    def check_password(self, password):
        return bcrypt.check_password_hash(self.senha_hash, password)

# Modelo de produto (opcional - para futuro)
class Produto(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(200), nullable=False)
    preco = db.Column(db.Float, nullable=False)
    imagem = db.Column(db.String(200))
    descricao = db.Column(db.Text)
    categoria = db.Column(db.String(100))

@login_manager.user_loader
def load_user(user_id):
    return Usuario.query.get(int(user_id))

# Context processor para passar informações para todos os templates
@app.context_processor
def inject_user():
    return dict(current_user=current_user)

@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('home'))
    return redirect(url_for('login'))

@app.route('/home')
@login_required
def home():
    return render_template('home.html', nome=current_user.nome, current_page='home')

@app.route('/produtos')
@login_required
def produtos():
    return render_template('produtos.html', current_page='produtos')

@app.route('/colecoes')
@login_required
def colecoes():
    return render_template('colecoes.html', current_page='colecoes')

@app.route('/carrinho')
@login_required
def carrinho():
    return render_template('carrinho.html', current_page='carrinho')

@app.route('/cadastro', methods=['GET', 'POST'])
def cadastro():
    if request.method == 'POST':
        nome = request.form['nome']
        data_nascimento = request.form['data_nascimento']
        senha = request.form['senha']

        # Verifica se já existe usuário
        usuario_existente = Usuario.query.filter_by(nome=nome).first()
        if usuario_existente:
            flash('Nome de usuário já existe!')
            return redirect(url_for('cadastro'))

        # Validação básica da senha
        if len(senha) < 4:
            flash('A senha deve ter pelo menos 4 caracteres!')
            return redirect(url_for('cadastro'))

        try:
            senha_hash = bcrypt.generate_password_hash(senha).decode('utf-8')
            novo_usuario = Usuario(
                nome=nome,
                data_nascimento=data_nascimento,
                senha_hash=senha_hash
            )
            db.session.add(novo_usuario)
            db.session.commit()
            flash('Cadastro realizado com sucesso!')
            return redirect(url_for('login'))
        except Exception as e:
            db.session.rollback()
            flash('Erro ao realizar cadastro. Tente novamente.')
            return redirect(url_for('cadastro'))

    return render_template('cadastro.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('home'))
        
    if request.method == 'POST':
        nome = request.form['nome']
        senha = request.form['senha']

        usuario = Usuario.query.filter_by(nome=nome).first()
        if usuario and usuario.check_password(senha):
            login_user(usuario)
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('home'))
        else:
            flash('Nome ou senha incorretos.')

    return render_template('index.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Você foi desconectado com sucesso!')
    return redirect(url_for('login'))

# API para buscar produtos (opcional)
@app.route('/api/produtos')
@login_required
def api_produtos():
    produtos = [
        {"id": 1, "nome": "Tênis Nike Air Force 1", "preco": 399.99, "imagem": "tenis1.png"},
        {"id": 2, "nome": "Tênis Nike Air Force 1 All Black", "preco": 550.00, "imagem": "tenis2.png"},
        {"id": 3, "nome": "Tênis Court Vision Low", "preco": 628.90, "imagem": "tenis3.png"},
        {"id": 4, "nome": "Sneakers Vans Speed", "preco": 480.00, "imagem": "tenis4.png"},
        {"id": 5, "nome": "Air Jordan 1 Mid Feminino", "preco": 300.00, "imagem": "tenis5.png"},
        {"id": 6, "nome": "Puma RS-X3 Puzzle", "preco": 599.90, "imagem": "tenis6.png"},
        {"id": 7, "nome": "New Balance 574", "preco": 799.99, "imagem": "tenis7.png"},
        {"id": 8, "nome": "Adidas Campus 00s", "preco": 289.00, "imagem": "tenis8.png"}
    ]
    return jsonify(produtos)

# Função para criar as tabelas
def create_tables():
    with app.app_context():
        db.create_all()
        print("Tabelas criadas com sucesso!")

if __name__ == '__main__':
    create_tables()
    app.run(debug=True)
