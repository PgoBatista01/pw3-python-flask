# IMPORTANDO AS BIBLIOTECAS DO FLASK
from flask import render_template, request, redirect, url_for, flash, session

# IMPORTANDO O MARKUPSAFE PARA INCLUIR LINKS NAS MENSAGENS
from markupsafe import Markup

# IMPORTANDO OS MODELOS DO BANCO DE DADOS
from models.database import Game, db, Console, Usuario, Imagem

# IMPORTANDO BIBLIOTECAS PARA CRIPTOGRAFAR E VERIFICAR SENHAS
from werkzeug.security import generate_password_hash, check_password_hash

# IMPORTANDO BIBLIOTECA PARA ACESSAR A API
import urllib.request

# IMPORTANDO BIBLIOTECA PARA TRABALHAR COM JSON
import json

# IMPORTANDO BIBLIOTECA PARA MANIPULAR ARQUIVOS E PASTAS
import os

# IMPORTANDO BIBLIOTECA PARA GERAR NOMES ALEATÓRIOS
import uuid


# ==========================================================
# FUNÇÃO PRINCIPAL PARA INICIALIZAR AS ROTAS
# ==========================================================

def init_app(app):

    # ==========================================================
    # CONFIGURAÇÃO DA PASTA DE UPLOAD
    # ==========================================================

    app.config.setdefault(
        'UPLOAD_FOLDER',
        os.path.join(app.static_folder, 'uploads')
    )

    # CRIANDO A PASTA CASO ELA NÃO EXISTA
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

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
    # MIDDLEWARE DE AUTENTICAÇÃO
    # VERIFICA SE O USUÁRIO ESTÁ LOGADO
    # ==========================================================

    @app.before_request
    def check_auth():

        # ROTAS QUE NÃO PRECISAM DE AUTENTICAÇÃO
        rotaspermitidas = [
            'home',
            'login',
            'cadastro',
            'static'
        ]

        # VERIFICANDO SE A ROTA É PERMITIDA
        if request.endpoint in rotaspermitidas:
            return

        # VERIFICANDO SE O USUÁRIO ESTÁ LOGADO
        if 'usuario_id' not in session:
            return redirect(url_for('login'))

    # ==========================================================
    # ROTA HOME
    # ==========================================================

    @app.route('/')
    def home():

        return render_template('index.html')

    # ==========================================================
    # PAGINA DO CHAT
    # ==========================================================

    @app.route('/chat')
    def chat_page():

        nickname = session.get('usuario_email')
        if not nickname:
            return redirect(url_for('login'))

        return render_template(
            'chat.html',
            nickname=nickname
        )

    # ==========================================================
    # ROTA GAMES
    # ==========================================================

    @app.route('/games')
    def games():

        # CRIANDO VARIÁVEIS DO JOGO
        titulo = 'Portal 2'
        ano = 2011
        categoria = 'Puzzle'

        # LISTA DE JOGADORES
        jogadores = [
            'Marcos',
            'Richard',
            'Miguel',
            'Renato',
            'Pedro'
        ]

        # ENVIANDO OS DADOS PARA O HTML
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
                listaConsoles.append(novoConsole)

                flash(
                    'Console adicionado com sucesso!',
                    'success'
                )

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

            # ADICIONANDO OS DADOS DO FORMULÁRIO À LISTA
            listaGames.append({
                'titulo': request.form.get('titulo'),
                'ano': request.form.get('ano'),
                'categoria': request.form.get('categoria'),
                'plataforma': request.form.get('plataforma')
            })

            # MOSTRANDO MENSAGEM DE SUCESSO
            flash(
                'Jogo cadastrado com sucesso!',
                'success'
            )

            # REDIRECIONANDO PARA A PÁGINA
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

            # SALVANDO AS ALTERAÇÕES
            db.session.commit()

            # MOSTRANDO MENSAGEM DE SUCESSO
            flash(
                'Jogo cadastrado no estoque!',
                'success'
            )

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

            # SALVANDO AS ALTERAÇÕES
            db.session.commit()

            # MOSTRANDO MENSAGEM DE SUCESSO
            flash(
                'Jogo excluído com sucesso!',
                'success'
            )

        else:

            # MOSTRANDO MENSAGEM DE ERRO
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

            # SALVANDO AS ALTERAÇÕES
            db.session.commit()

            # MOSTRANDO MENSAGEM DE SUCESSO
            flash(
                'Console cadastrado com sucesso!',
                'success'
            )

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

            # REDIRECIONANDO PARA O ESTOQUE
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

            # BUSCANDO O USUÁRIO PELO E-MAIL
            usuario = Usuario.query.filter_by(
                email=email
            ).first()

            # VERIFICANDO SE O USUÁRIO JÁ EXISTE
            if usuario:

                # CRIANDO MENSAGEM COM LINK PARA LOGIN
                msgUsuario = Markup(
                    "Usuário já cadastrado. "
                    "Faça o <a href='/login'>login</a>"
                )

                # MOSTRANDO MENSAGEM DE ERRO
                flash(
                    msgUsuario,
                    'danger'
                )

                return redirect(url_for('cadastro'))

            # CRIANDO O HASH DA SENHA
            senha_com_hash = generate_password_hash(
                senha,
                method='scrypt'
            )

            # CRIANDO UM NOVO USUÁRIO
            novo_usuario = Usuario(
                email=email,
                senha=senha_com_hash
            )

            # ADICIONANDO O USUÁRIO AO BANCO
            db.session.add(novo_usuario)

            # SALVANDO O USUÁRIO
            db.session.commit()

            # MOSTRANDO MENSAGEM DE SUCESSO
            msgCad = Markup(
                "Cadastro realizado com sucesso! "
                "Você já pode fazer o <a href='/login'>login</a>"
            )

            flash(
                msgCad,
                'success'
            )

            # REDIRECIONANDO PARA A PÁGINA DE CADASTRO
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

            # VERIFICANDO O USUÁRIO E A SENHA
            if usuario and check_password_hash(
                usuario.senha,
                senha
            ):

                # CRIANDO A SESSÃO DO USUÁRIO
                session['usuario_id'] = usuario.id
                session['usuario_email'] = usuario.email

                # MOSTRANDO MENSAGEM DE SUCESSO
                flash(
                    'Você foi autenticado com sucesso! Bem-vindo!',
                    'success'
                )

                # REDIRECIONANDO PARA A HOME
                return redirect(url_for('home'))

            # MOSTRANDO MENSAGEM SE OS DADOS ESTIVEREM INCORRETOS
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
            with urllib.request.urlopen(url, timeout=10) as resposta:

                # LENDO A RESPOSTA DA API
                dados = resposta.read()

                # CONVERTENDO O JSON PARA UMA LISTA
                listaJogos = json.loads(dados)

        except Exception as erro:

            # MOSTRANDO ERRO CASO A API NÃO FUNCIONE
            return f'ERRO AO ACESSAR A API: {erro}'

        # VERIFICANDO SE FOI SOLICITADO UM JOGO ESPECÍFICO
        if id is not None:

            # PROCURANDO O JOGO PELO ID
            jogoInfo = None

            for jogo in listaJogos:

                if jogo['id'] == id:
                    jogoInfo = jogo
                    break

            # VERIFICANDO SE O JOGO FOI ENCONTRADO
            if jogoInfo:

                return render_template(
                    'gameinfo.html',
                    jogoInfo=jogoInfo
                )

            return f'JOGO COM A ID {id} NÃO FOI ENCONTRADO.'

        # MOSTRANDO TODOS OS JOGOS
        return render_template(
            'apigames.html',
            listaJogos=listaJogos
        )

    # ==========================================================
    # ROTA DE UPLOAD (GALERIA DE FOTOS)
    # ==========================================================

    @app.route('/galeria', methods=['GET', 'POST'])
    def galeria():

        # BUSCANDO AS IMAGENS NO BANCO DE DADOS
        imagens = Imagem.query.all()

        # LISTA DE EXTENSÕES PERMITIDAS
        FILE_TYPES = {
            'png',
            'jpg',
            'jpeg',
            'gif',
            'webp',
            'svg'
        }

        # FUNÇÃO PARA VALIDAR A EXTENSÃO DO ARQUIVO
        def arquivos_permitidos(filename):

            return (
                '.' in filename
                and filename.rsplit('.', 1)[1].lower() in FILE_TYPES
            )

        # VERIFICANDO SE O FORMULÁRIO FOI ENVIADO
        if request.method == 'POST':

            # RECEBENDO O ARQUIVO DO FORMULÁRIO
            file = request.files.get('file')

            # VERIFICANDO SE UM ARQUIVO FOI SELECIONADO
            if not file or not file.filename:

                flash(
                    'Selecione uma imagem para enviar.',
                    'danger'
                )

                return redirect(request.url)

            # VERIFICANDO SE A EXTENSÃO É PERMITIDA
            if not arquivos_permitidos(file.filename):

                flash(
                    'Arquivo não permitido! Envie somente imagens.',
                    'danger'
                )

                return redirect(request.url)

            # GERANDO UM NOME ALEATÓRIO PARA O ARQUIVO
            filename = str(uuid.uuid4())

            # PEGANDO A EXTENSÃO ORIGINAL
            extensao = file.filename.rsplit('.', 1)[1].lower()
            filename_com_extensao = f'{filename}.{extensao}'

            # CRIANDO O REGISTRO DA IMAGEM NO BANCO
            imagem = Imagem(filename_com_extensao)

            # ADICIONANDO A IMAGEM AO BANCO
            db.session.add(imagem)

            # SALVANDO AS ALTERAÇÕES
            db.session.commit()

            # SALVANDO O ARQUIVO NA PASTA UPLOADS
            file.save(
                os.path.join(
                    app.config['UPLOAD_FOLDER'],
                    filename_com_extensao
                )
            )

            # MOSTRANDO MENSAGEM DE SUCESSO
            flash(
                'Imagem enviada com sucesso!',
                'success'
            )

            # REDIRECIONANDO PARA A GALERIA
            return redirect(url_for('galeria'))

        # MOSTRANDO A GALERIA
        return render_template(
            'galeria.html',
            imagens=imagens
        )

    # ==========================================================
    # ROTA DE LOGOUT
    # ==========================================================

    @app.route('/logout', methods=['GET', 'POST'])
    def logout():

        # ENCERRANDO A SESSÃO DO USUÁRIO
        session.clear()

        # MOSTRANDO MENSAGEM DE SUCESSO
        flash(
            'Você saiu da sua conta.',
            'success'
        )

        # REDIRECIONANDO PARA A HOME
        return redirect(url_for('home'))