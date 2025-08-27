from app import app, db, Usuario, bcrypt

def init_database():
    with app.app_context():
        # Criar todas as tabelas
        db.create_all()
        
        # Criar um usuário de teste (opcional)
        if not Usuario.query.filter_by(nome='admin').first():
            senha_hash = bcrypt.generate_password_hash('123456').decode('utf-8')
            admin = Usuario(
                nome='admin',
                data_nascimento='1990-01-01',
                senha_hash=senha_hash
            )
            db.session.add(admin)
            db.session.commit()
            print("Usuário admin criado com sucesso!")
            print("Login: admin | Senha: 123456")
        
        print("Banco de dados inicializado com sucesso!")

if __name__ == '__main__':
    init_database()
