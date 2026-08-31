from flask import render_template, request, redirect, url_for, flash, session

# IMPORTANDO O MARKUPSAFE (PERMITE INCLUIR LINKS NAS FLASH MESSAGES)
from markupsafe import Markup

# IMPORTANDO OS MODELOS DO BANCO DE DADOS
from models.database import Game, db, Console, Usuario

# IMPORTANDO BIBLIOTECA PARA CRIPTOGRAFAR E VERIFICAR SENHAS
from werkzeug.security import generate_password_hash, check_password_hash

# IMPORTANDO BIBLIOTECA PARA ACESSAR A API
import urllib.request

# IMPORTANDO BIBLIOTECA PARA TRABALHAR COM JSON
import json


# ==========================================================
# FUNÇÃO PRINCIPAL PARA INICIALIZAR AS ROTAS
# ==========================================================

def init_app(app):

    # ==========================================================
    # LISTA DE CONSOLES
    # ==========================================================

    listaConsoles = [
        'Playstation 5',
        'Xbox One',
        'Super Nintendo',
        'Atari',
        '3DS'
    ]

    # ==========================================================
    # LISTA DE JOGOS
    # ==========================================================

    listaGames = [
        {
            'titulo': 'CS-GO',
            'ano': 2012,
            'categoria': 'FPS-Online',
            'plataforma': 'PC (Windows)'
        }
    ]

    # ==========================================================
    # FUNÇÃO DE MIDDLEWARE
    # VERIFICA SE O USUÁRIO ESTÁ AUTENTICADO
    # ==========================================================

    @app.before_request
    def check_auth():

        # CRIANDO UMA LISTA DE ROTAS QUE NÃO PRECISAM DE AUTENTICAÇÃO
        rotaspermitidas = [
            'home',
            'login',
            'cadastro',
            'static'
        ]

        # VERIFICANDO SE A ROTA ATUAL ESTÁ NA LISTA DE ROTAS PERMITIDAS
        if request.endpoint in rotaspermitidas:
            return

        # SE O USUÁRIO NÃO ESTIVER LOGADO, SERÁ REDIRECIONADO PARA O LOGIN
        if 'usuario_id' not in session:
            return redirect(url_for('login'))

    # ==========================================================
    # ROTA HOME
    # ==========================================================

    @app.route('/')
    def home():

        return render_template('index.html')

    # ==========================================================
    # ROTA GAMES
    # ==========================================================

    @app.route('/games')
    def games():

        # CRIANDO VARIÁVEIS PARA A ROTA DE GAMES
        titulo = "Portal 2"
        ano = 2011
        categoria = "Puzzle"

        # LISTA DE JOGADORES
        jogadores = [
            'Marcos',
            'Richard',
            'Miguel',
            'Renato',
            'Pedro'
        ]

        # ENVIANDO AS VARIÁVEIS PARA O HTML
        return render_template(
            'games.html',
            titulo=titulo,
            ano=ano,
            categoria=categoria,
            jogadores=jogadores
        )

    # ==========================================================
    # ROTA CONSOLES
    # ==========================================================

    @app.route('/consoles', methods=['GET', 'POST'])
    def consoles():

        # CRIANDO UM OBJETO CONSOLE
        console = {
            'Nome': 'Playstation 2',
            'Fabricante': 'Sony',
            'Ano': 2000
        }

        # VERIFICANDO SE O FORMULÁRIO FOI ENVIADO
        if request.method == 'POST':

            # PEGANDO O NOME DO NOVO CONSOLE
            novoConsole = request.form.get('novoConsole')

            # VERIFICANDO SE O CAMPO FOI PREENCHIDO
            if novoConsole:

                # ADICIONANDO O CONSOLE NA LISTA
                listaConsoles.append(novoConsole)

        # ENVIANDO OS DADOS PARA O HTML
        return render_template(
            'consoles.html',
            console=console,
            listaConsoles=listaConsoles
        )

    # ==========================================================
    # ROTA CADASTRO DE GAMES
    # ==========================================================

    @app.route('/cadgames', methods=['GET', 'POST'])
    def cadgames():

        # VERIFICANDO SE O FORMULÁRIO FOI ENVIADO
        if request.method == 'POST':

            # ADICIONANDO OS DADOS DO FORMULÁRIO NA LISTA
            listaGames.append({
                'titulo': request.form.get('titulo'),
                'ano': request.form.get('ano'),
                'categoria': request.form.get('categoria'),
                'plataforma': request.form.get('plataforma')
            })

            # REDIRECIONANDO PARA A PÁGINA NOVAMENTE
            return redirect(url_for('cadgames'))

        # ENVIANDO A LISTA DE JOGOS PARA O HTML
        return render_template(
            'cadgames.html',
            listaGames=listaGames
        )

    # ==========================================================
    # ROTA DO ESTOQUE DE JOGOS
    # ==========================================================

    @app.route('/estoque', methods=['GET', 'POST'])
    def estoque():

        # VERIFICANDO SE O FORMULÁRIO FOI ENVIADO
        if request.method == 'POST':

            # PEGANDO OS DADOS DO FORMULÁRIO
            dados = request.form.to_dict()

            # CRIANDO UM NOVO JOGO
            newgame = Game(
                dados['titulo'],
                dados['ano'],
                dados['categoria'],
                dados['plataforma'],
                dados['preco'],
                dados['quantidade']
            )

            # ADICIONANDO O JOGO AO BANCO
            db.session.add(newgame)

            # CONFIRMANDO A ALTERAÇÃO NO BANCO
            db.session.commit()

            # REDIRECIONANDO PARA O ESTOQUE
            return redirect(url_for('estoque'))

        # BUSCANDO TODOS OS JOGOS NO BANCO
        games = Game.query.all()

        # ENVIANDO OS JOGOS PARA O HTML
        return render_template(
            'estoque.html',
            games=games
        )

    # ==========================================================
    # ROTA PARA EXCLUIR JOGO DO ESTOQUE
    # ==========================================================

    @app.route('/estoque/delete/<int:id>')
    def excluir_game(id):

        # BUSCANDO O JOGO PELO ID
        game = Game.query.get(id)

        # VERIFICANDO SE O JOGO EXISTE
        if game:

            # EXCLUINDO O JOGO
            db.session.delete(game)

            # CONFIRMANDO A EXCLUSÃO
            db.session.commit()

            # MOSTRANDO MENSAGEM DE SUCESSO
            flash(
                'Jogo excluído com sucesso!',
                'success'
            )

        else:

            # MOSTRANDO MENSAGEM CASO O JOGO NÃO EXISTA
            flash(
                'Jogo não encontrado!',
                'danger'
            )

        # VOLTANDO PARA O ESTOQUE
        return redirect(url_for('estoque'))

    # ==========================================================
    # ROTA DO ESTOQUE DE CONSOLES
    # ==========================================================

    @app.route('/estoque_consoles', methods=['GET', 'POST'])
    def estoque_consoles():

        # VERIFICANDO SE O FORMULÁRIO FOI ENVIADO
        if request.method == 'POST':

            # PEGANDO OS DADOS DO FORMULÁRIO
            dados = request.form.to_dict()

            # CRIANDO UM NOVO CONSOLE
            newconsole = Console(
                dados['nome'],
                dados['fabricante'],
                dados['ano'],
                dados['preco']
            )

            # ADICIONANDO O CONSOLE AO BANCO
            db.session.add(newconsole)

            # CONFIRMANDO A ALTERAÇÃO
            db.session.commit()

            # REDIRECIONANDO PARA A PÁGINA
            return redirect(url_for('estoque_consoles'))

        # BUSCANDO TODOS OS CONSOLES
        consoles = Console.query.all()

        # ENVIANDO OS CONSOLES PARA O HTML
        return render_template(
            'estoque_console.html',
            consoles=consoles
        )

    # ==========================================================
    # ROTA PARA EDITAR JOGO
    # ==========================================================

    @app.route('/estoque/editar/<int:id>', methods=['GET', 'POST'])
    def editar(id):

        # BUSCANDO O JOGO NO BANCO PELO ID
        game = Game.query.get(id)

        # VERIFICANDO SE O JOGO EXISTE
        if not game:

            flash(
                'Jogo não encontrado!',
                'danger'
            )

            return redirect(url_for('estoque'))

        # VERIFICANDO SE O FORMULÁRIO FOI ENVIADO
        if request.method == 'POST':

            # PEGANDO OS DADOS DO FORMULÁRIO
            dados_form = request.form.to_dict()

            # ALTERANDO OS DADOS DO JOGO
            game.titulo = dados_form['titulo']
            game.ano = dados_form['ano']
            game.categoria = dados_form['categoria']
            game.plataforma = dados_form['plataforma']
            game.preco = dados_form['preco']
            game.quantidade = dados_form['quantidade']

            # SALVANDO AS ALTERAÇÕES
            db.session.commit()

            # MOSTRANDO MENSAGEM DE SUCESSO
            flash(
                'Jogo alterado com sucesso!',
                'success'
            )

            # VOLTANDO PARA O ESTOQUE
            return redirect(url_for('estoque'))

        # ENVIANDO O JOGO PARA A PÁGINA DE EDIÇÃO
        return render_template(
            'editGame.html',
            game=game
        )

    # ==========================================================
    # ROTA DE CADASTRO DE USUÁRIO
    # ==========================================================

    @app.route('/cadastro', methods=['GET', 'POST'])
    def cadastro():

        # VERIFICANDO SE O FORMULÁRIO FOI ENVIADO
        if request.method == 'POST':

            # PEGANDO OS DADOS DO FORMULÁRIO
            email = request.form['email']
            senha = request.form['senha']

            # VERIFICANDO SE O USUÁRIO JÁ EXISTE
            usuario = Usuario.query.filter_by(
                email=email
            ).first()

            # VERIFICANDO SE O USUÁRIO FOI ENCONTRADO
            if usuario:

                # CRIANDO MENSAGEM COM LINK PARA LOGIN
                msgUsuario = Markup(
                    "Usuário já cadastrado. "
                    "Faça o <a href='/login'>login</a>"
                )

                # MOSTRANDO MENSAGEM
                flash(
                    msgUsuario,
                    'danger'
                )

                return redirect(url_for('cadastro'))

            # GERANDO O HASH DA SENHA
            senha_com_hash = generate_password_hash(
                senha,
                method='scrypt'
            )

            # CRIANDO NOVO USUÁRIO
            novo_usuario = Usuario(
                email=email,
                senha=senha_com_hash
            )

            # ADICIONANDO O USUÁRIO AO BANCO
            db.session.add(novo_usuario)

            # SALVANDO O USUÁRIO
            db.session.commit()

            # MENSAGEM DE SUCESSO
            msgCad = Markup(
                "Cadastro realizado com sucesso! "
                "Você já pode fazer o <a href='/login'>login</a>"
            )

            flash(
                msgCad,
                'success'
            )

            return redirect(url_for('cadastro'))

        # MOSTRANDO A PÁGINA DE CADASTRO
        return render_template('cadastro.html')

    # ==========================================================
    # ROTA DE LOGIN
    # ==========================================================

    @app.route('/login', methods=['GET', 'POST'])
    def login():

        # VERIFICANDO SE O FORMULÁRIO FOI ENVIADO
        if request.method == 'POST':

            # PEGANDO OS DADOS DO FORMULÁRIO
            email = request.form['email']
            senha = request.form['senha']

            # BUSCANDO O USUÁRIO PELO E-MAIL
            usuario = Usuario.query.filter_by(
                email=email
            ).first()

            # VERIFICANDO USUÁRIO E SENHA
            if usuario and check_password_hash(
                usuario.senha,
                senha
            ):

                # CRIANDO A SESSÃO DO USUÁRIO
                session['usuario_id'] = usuario.id
                session['usuario_email'] = usuario.email

                # MENSAGEM DE SUCESSO
                flash(
                    'Você foi autenticado com sucesso! Bem-vindo!',
                    'success'
                )

                # REDIRECIONANDO PARA A HOME
                return redirect(url_for('home'))

            else:

                # MENSAGEM DE ERRO
                flash(
                    'E-mail ou senha incorretos.',
                    'danger'
                )

                return redirect(url_for('login'))

        # MOSTRANDO A PÁGINA DE LOGIN
        return render_template('login.html')

    # ==========================================================
    # ROTA PARA CONSUMIR A API DE GAMES
    # ==========================================================

    @app.route('/apigames', methods=['GET'])
    @app.route('/apigames/<int:id>', methods=['GET'])
    def apigames(id=None):

        # URL DA API
        url = 'https://www.freetogame.com/api/games'

        try:

            # FAZENDO A REQUISIÇÃO PARA A API
            req = urllib.request.urlopen(url)

            # LENDO A RESPOSTA DA API
            dados = req.read()

            # CONVERTENDO JSON PARA LISTA DE DICIONÁRIOS
            listaJogos = json.loads(dados)

        except Exception as erro:

            # MOSTRANDO ERRO CASO A API NÃO FUNCIONE
            return f'ERRO AO ACESSAR A API: {erro}'

        # ======================================================
        # BUSCANDO UM JOGO ESPECÍFICO PELO ID
        # ======================================================

        if id is not None:

            # CRIANDO VARIÁVEL PARA GUARDAR O JOGO
            jogoInfo = None

            # PERCORRENDO A LISTA DE JOGOS
            for jogo in listaJogos:

                # VERIFICANDO O ID DO JOGO
                if jogo['id'] == id:

                    # GUARDANDO O JOGO ENCONTRADO
                    jogoInfo = jogo

                    # INTERROMPENDO O FOR
                    break

            # VERIFICANDO SE O JOGO FOI ENCONTRADO
            if jogoInfo:

                return render_template(
                    'jogoInfo.html',
                    jogoInfo=jogoInfo
                )

            else:

                return f'GAME COM A ID {id} NÃO FOI ENCONTRADO.'

        # ======================================================
        # MOSTRANDO TODOS OS JOGOS
        # ======================================================

        return render_template(
            'apigames.html',
            listaJogos=listaJogos
        )

    # ==========================================================
    # ROTA DE LOGOUT
    # ==========================================================

    @app.route('/logout', methods=['GET', 'POST'])
    def logout():

        # DESTRUINDO A SESSÃO
        session.clear()

        # MOSTRANDO MENSAGEM
        flash(
            'Você saiu da sua conta.',
            'success'
        )

        # REDIRECIONANDO PARA A HOME
        return redirect(url_for('home'))