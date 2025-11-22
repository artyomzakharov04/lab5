from flask import Flask, render_template, redirect, url_for, request
from flask_login import UserMixin, current_user, logout_user, login_required, LoginManager, login_user

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret-key'

# Настройка Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

class User(UserMixin):
    def __init__(self, id, email, password, name):
        self.id = id
        self.email = email
        self.password = password
        self.name = name

    def check_password(self, password):
        return self.password == password

# БД для теста
users_db = {
    1: User(1, 'test@mail.ru', '123', 'Тестовый пользователь')
}

# Счетчик
next_user_id = 2

def get_user_by_email(email):
    for user in users_db.values():
        if user.email == email:
            return user
    return None

@login_manager.user_loader
def load_user(user_id):
    return users_db.get(int(user_id))

@app.route('/')
def index():
    if not current_user.is_authenticated:
        return redirect(url_for('login'))
    
    lab_info = {
        'title': 'Название лабораторной работы',
        'description': 'Описание лабораторной работы'
    }
    return render_template('index.html', lab_info=lab_info)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        if not email or not password:
            return render_template('login.html', error="Все поля обязательны для заполнения")
        
        user = get_user_by_email(email)
        if not user:
            return render_template('login.html', error="Пользователь с таким email не найден")
        
        if not user.check_password(password):
            return render_template('login.html', error="Неверный пароль")
        
        login_user(user)
        return redirect(url_for('index'))
    
    return render_template('login.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    global next_user_id
    
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        
        if not name or not email or not password:
            return render_template('signup.html', error="Все поля обязательны для заполнения")
        
        existing_user = get_user_by_email(email)
        
        if existing_user:
            return render_template('signup.html', error="Пользователь с таким email уже существует")
        
        new_user = User(next_user_id, email, password, name)
        users_db[next_user_id] = new_user
        next_user_id += 1
        
        return redirect(url_for('login'))
    
    return render_template('signup.html')

if __name__ == '__main__':
    app.run(debug=True)