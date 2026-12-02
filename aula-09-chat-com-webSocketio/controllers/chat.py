
from flask import request
from flask_socketio import emit


def init_app(socketio):

    # USUARIO SE CONECTOU
    @socketio.on("connect")
    def handle_connect():
        print(f"O usuario com o ID: {request.sid} se conectou.")

    # USUARIO SE DESCONECTOU
    @socketio.on("disconnect")
    def handle_disconnect():
        print(f"O usuario com o ID: {request.sid} se desconectou.")

    # USUARIO ENTROU NO CHAT
    @socketio.on("join")
    def handle_join(data):
        print(f"O usuario {data['nickname']} entrou no chat.")
        emit("join", data, broadcast=True)

    # ENVIO DE MENSAGENS
    @socketio.on("msg")
    def handle_msg(data):
        print(data)
        emit("showmsg", data, broadcast=True)
