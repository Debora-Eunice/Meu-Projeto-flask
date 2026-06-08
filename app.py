from flask import Flask, render_template, request, jsonify
import random

app = Flask(__name__)

LARGURA_TABULEIRO = 20
ALTURA_TABULEIRO = 20
recorde_maximo = 0

# Banco de dados temporário na memória do servidor
usuarios = {}
usuario_logado = None

estado_jogo = {
    "corpo": [[10, 10], [9, 10], [8, 10]],
    "estrela_x": 15,
    "estrela_y": 10,
    "passos": 0,
    "pontos": 0,
    "recorde": 0,
    "fim_de_jogo": False,
    "tela": "login",  # Telas possíveis: login, cadastro, menu, jogo
    "mensagem": "Faça login para começar! 🐍"
}

@app.route('/')
def index():
    global recorde_maximo
    estado_jogo["recorde"] = recorde_maximo
    return render_template('index.html', jogo=estado_jogo, usuario=usuario_logado)

@app.route('/cadastrar', methods=['POST'])
def cadastrar():
    global usuarios
    dados = request.get_json(silent=True) or request.form
    
    nome = dados.get('nome')
    email = dados.get('email')
    nascimento = dados.get('nascimento')
    nickname = dados.get('nickname')
    senha = dados.get('senha')
    emoji = dados.get('emoji', '🐍')
    
    if not nickname or not senha:
        return jsonify({"erro": "Nickname e senha são obrigatórios!"}), 400
        
    if nickname in usuarios:
        return jsonify({"erro": "Este nickname já está em uso!"}), 400
        
    # Salva o usuário no dicionário
    usuarios[nickname] = {
        "nome": nome,
        "email": email,
        "nascimento": nascimento,
        "nickname": nickname,
        "senha": senha,
        "emoji": emoji
    }
    
    return jsonify({"sucesso": True, "mensagem": "Cadastro realizado! Faça login."})

@app.route('/login', methods=['POST'])
def login():
    global usuarios, usuario_logado, estado_jogo
    dados = request.get_json(silent=True) or request.form
    
    nickname = dados.get('nickname')
    senha = dados.get('senha')
    
    if nickname in usuarios and usuarios[nickname]['senha'] == senha:
        usuario_logado = usuarios[nickname]
        estado_jogo["tela"] = "menu"
        estado_jogo["mensagem"] = f"Bem-vindo de volta, {nickname}! 🍎"
        
        # Retorna o estado do jogo junto com os dados do usuário logado
        resposta = dict(estado_jogo)
        resposta["usuario"] = usuario_logado
        return jsonify(resposta)
    else:
        return jsonify({"erro": "Nickname ou senha incorretos!"}), 401

@app.route('/mudar_tela', methods=['POST'])
def mudar_tela():
    global estado_jogo, usuario_logado
    dados = request.get_json(silent=True) or request.form
    nova_tela = dados.get('tela', 'menu')
    
    estado_jogo["tela"] = nova_tela
    
    # Se o usuário escolheu voltar para o login, desloga a conta atual
    if nova_tela == "login":
        usuario_logado = None
        estado_jogo["mensagem"] = "Faça login para começar! 🐍"
    
    # Se estiver indo jogar, reseta o tabuleiro
    elif nova_tela == "jogo":
        estado_jogo["corpo"] = [[10, 10], [9, 10], [8, 10]]
        estado_jogo["estrela_x"] = random.randint(3, 16)
        estado_jogo["estrela_y"] = random.randint(3, 16)
        estado_jogo["passos"] = 0
        estado_jogo["pontos"] = 0
        estado_jogo["fim_de_jogo"] = False
        estado_jogo["mensagem"] = "Use o teclado para jogar! 🍎"
        
    resposta = dict(estado_jogo)
    resposta["usuario"] = usuario_logado
    return jsonify(resposta)


@app.route('/mover', methods=['POST'])
def mover():
    global estado_jogo, recorde_maximo, usuario_logado
    
    if estado_jogo["fim_de_jogo"] or estado_jogo["tela"] != "jogo":
        resposta = dict(estado_jogo)
        resposta["usuario"] = usuario_logado
        return jsonify(resposta)
        
    dados = request.get_json(silent=True) or request.form
    direcao = dados.get('direcao')
    
    corpo = list(estado_jogo["corpo"])
    cabeca = corpo[0]
    x, y = cabeca[0], cabeca[1]
    
    if direcao == "cima": y -= 1
    elif direcao == "baixo": y += 1
    elif direcao == "esquerda": x -= 1
    elif direcao == "direita": x += 1
    else:
        resposta = dict(estado_jogo)
        resposta["usuario"] = usuario_logado
        return jsonify(resposta)

    if x >= LARGURA_TABULEIRO: x = 0
    elif x < 0: x = LARGURA_TABULEIRO - 1
    if y >= ALTURA_TABULEIRO: y = 0
    elif y < 0: y = ALTURA_TABULEIRO - 1

    nova_cabeca = [x, y]
    
    if nova_cabeca in corpo:
        estado_jogo["fim_de_jogo"] = True
        estado_jogo["mensagem"] = "💥 GAME OVER!"
        resposta = dict(estado_jogo)
        resposta["usuario"] = usuario_logado
        return jsonify(resposta)

    corpo.insert(0, nova_cabeca)
    estado_jogo["passos"] += 1
    
    if x == estado_jogo["estrela_x"] and y == estado_jogo["estrela_y"]:
        estado_jogo["pontos"] += 1
        estado_jogo["mensagem"] = f"🍎 Nhac! Pontos: {estado_jogo['pontos']}!"
        
        if estado_jogo["pontos"] > recorde_maximo:
            recorde_maximo = estado_jogo["pontos"]
            estado_jogo["recorde"] = recorde_maximo
        
        while True:
            novo_est_x = random.randint(0, LARGURA_TABULEIRO - 1)
            novo_est_y = random.randint(0, ALTURA_TABULEIRO - 1)
            if [novo_est_x, novo_est_y] not in corpo:
                estado_jogo["estrela_x"] = novo_est_x
                estado_jogo["estrela_y"] = novo_est_y
                break
    else:
        corpo.pop()

    estado_jogo["corpo"] = corpo
    resposta = dict(estado_jogo)
    resposta["usuario"] = usuario_logado
    return jsonify(resposta)

@app.route('/reiniciar', methods=['POST'])
def reiniciar():
    global estado_jogo, recorde_maximo, usuario_logado
    estado_jogo["corpo"] = [[10, 10], [9, 10], [8, 10]]
    estado_jogo["estrela_x"] = random.randint(3, 16)
    estado_jogo["estrela_y"] = random.randint(3, 16)
    estado_jogo["passos"] = 0
    estado_jogo["pontos"] = 0
    estado_jogo["recorde"] = recorde_maximo
    estado_jogo["fim_de_jogo"] = False
    estado_jogo["mensagem"] = "Jogo reiniciado! Boa sorte! 🐍"
    
    resposta = dict(estado_jogo)
    resposta["usuario"] = usuario_logado
    return jsonify(resposta)

if __name__ == '__main__':
    app.run(debug=True)
