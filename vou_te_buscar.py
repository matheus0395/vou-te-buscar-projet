import sys
from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QLineEdit, QPushButton, QVBoxLayout, 
    QHBoxLayout, QComboBox, QTextEdit, QMessageBox, QListWidget, QCheckBox,
    QDialog, QScrollArea
)
from PyQt5.QtCore import Qt, QTimer, QSize, QDateTime
import re 
import random 

motoristas_info = {
    "Executivo": {"preco": "R$ 90,00", "motoristas": ["Mariana", "Ketlyn", "Andressa", "Juliana", "Gabriela", "Larissa", "Roberta", "Pâmela", "Kely", "Jaciara", "Isabela"], "carro": "Mercedes Classe A", "cor": "Preta"},
    "Popular": {"preco": "R$ 15,00", "motoristas": ["Denize", "Julha", "Fernanda", "Izis", "Andressa", "Letícia", "Karol",  "Joana", "Rafaela", "Thais"], "carro": "Fiat Uno", "cor": "Branco"},
    "Luxo": {"preco": "R$ 60,00", "motoristas": ["Ricardo", "Amanda", "Beatriz", "Eduarda", "Helena", "monike", "Vitória", "Sara"], "carro": "BMW Série 5", "cor": "Prata"}
}

lugares_sao_paulo = [
    "Avenida Paulista", "Parque Ibirapuera", "Mercado Municipal", "Pinacoteca",
    "Estação da Luz", "Mascaranhas", "Rua 25 de Março", "Bairro da Liberdade",
    "Morumbi Shopping", "Aeroporto de Congonhas", "Vila Madalena", "Tatuapé",
    "Santana", "Jardins", "Faria Lima", "Itaim Bibi", "Brooklin Novo", 
    "Moema", "Aclimação", "Barra Funda", "Bela Vista", "Brás", "Cambuci", 
    "Casa Verde", "Lapa", "Mooca", "Pari", "Penha", "Perdizes", "Pinheiros", 
    "República", "Saúde", "Sé", "Vila Mariana", "Vila Leopoldina", "Consolação"
]

RESPOSTAS_TEMPO = [
    "O trânsito está tranquilo neste trecho, chego em 3 minutos.",
    "Peguei um engarrafamento leve, mas a previsão ainda é de 5 minutos, estou no caminho!",
    "Sem problemas com o trânsito por enquanto. Chegando em 4 minutos.",
    "Está um pouco lento na Marginal, mas mantenho a previsão de 3 a 5 minutos. Já estou perto.",
    "Estou bem perto! O fluxo melhorou, menos de 5 minutos, pode ficar tranquilo(a)."
]

RESPOSTAS_CONFIRMACAO = [
    "Entendido! Ok, pode deixar.",
    "Certo. Mensagem recebida. Sem problemas.",
    "Ok! Obrigado por avisar.",
    "Perfeito, farei a alteração.",
    "Confirmado! Estou ciente."
]

historico_corridas = []

def obter_taxa_devolucao(item_descricao: str) -> str:
    item_lower = item_descricao.lower()
    if any(keyword in item_lower for keyword in ["celular", "carteira", "documentos", "notebook", "mochila"]):
        return "R$ 20,00"
    elif any(keyword in item_lower for keyword in ["guarda-chuva", "casaco", "chave", "sacola"]):
        return "R$ 10,00"
    else:
        return "R$ 50,00"

def obter_resposta_motorista(pergunta: str, motorista_nome: str) -> str:
    pergunta_lower = pergunta.lower().strip()
    
    if any(keyword in pergunta_lower for keyword in ["minutos", "chega", "demora", "trânsito", "aonde", "onde"]):
        return random.choice(RESPOSTAS_TEMPO)
        
    if any(keyword in pergunta_lower for keyword in ["ok", "certo", "beleza", "confirma", "pode", "estou"]):
        return random.choice(RESPOSTAS_CONFIRMACAO)
        
    return random.choice(RESPOSTAS_CONFIRMACAO)

def validar_email(email):
    return re.match(r"[^@]+@[^@]+\.[^@]+", email)

def validar_cpf(cpf):
    return re.match(r"^\d{11}$", cpf)

class EscapeTextEdit(QTextEdit):
    def __init__(self, fallback_widget):
        super().__init__()
        self.fallback_widget = fallback_widget

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Escape:
            self.clearFocus()
            self.fallback_widget.setFocus()
        else:
            super().keyPressEvent(event)
            
class LicenseWindow(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Contrato de Licença de Usuário Final")
        self.setFixedSize(QSize(500, 400)) 
        self.parent_window = parent

        layout = QVBoxLayout()
        label_titulo = QLabel("Por favor, leia e concorde com os Termos de Serviço:")
        label_titulo.setAccessibleName("Título: Termos de Serviço e Contrato de Licença")
        layout.addWidget(label_titulo)

        texto_contrato = (
            "TERMOS DE SERVIÇO - APLICATIVO VOU TE BUSCAR\n\n"
            "1. Aceitação dos Termos: Ao usar este aplicativo, você concorda com "
            "estes Termos de Serviço e com a Política de Privacidade. Caso não "
            "concorde com qualquer termo, você não deve utilizar o serviço.\n\n"
            "2. Uso e Licença: Concedemos a você uma licença limitada, não exclusiva "
            "e não transferível para usar o aplicativo para fins pessoais de transporte.\n\n"
            "3. Privacidade: Coletamos e usamos dados de localização, nome, CPF e e-mail "
            "exclusivamente para a prestação do serviço e segurança da plataforma, "
            "conforme nossa Política de Privacidade.\n\n"
            "4. Cancelamento: O usuário pode cancelar a corrida a qualquer momento, mas "
            "pode estar sujeito a taxas de cancelamento se o motorista já estiver muito próximo.\n\n"
            "5. Responsabilidade: O aplicativo não se responsabiliza por itens perdidos, "
            "mas fará o possível para auxiliar na recuperação.\n\n"
            "Ao marcar a caixa abaixo, você declara ter lido e aceito todos os termos."
        )
        
        self.text_area = QTextEdit()
        self.text_area.setText(texto_contrato)
        self.text_area.setReadOnly(True)
        self.text_area.setAccessibleName("Caixa de texto contendo o Contrato de Licença do Aplicativo.")
        self.text_area.setAccessibleDescription("Pressione Tab para sair do campo de texto do contrato.")
        
        layout.addWidget(self.text_area)
        
        self.checkbox_aceite = QCheckBox("Concordo com os Termos e Políticas acima.")
        self.checkbox_aceite.setAccessibleName("Caixa de seleção: Concordo com os Termos e Políticas acima.")
        self.checkbox_aceite.stateChanged.connect(self.atualizar_estado_botao)
        layout.addWidget(self.checkbox_aceite)

        botoes_layout = QHBoxLayout()
        self.botao_prosseguir = QPushButton("Prosseguir para o Login")
        self.botao_prosseguir.setEnabled(False) 
        self.botao_sair = QPushButton("Sair do Aplicativo")
        
        self.botao_prosseguir.setAccessibleName("Botão Prosseguir para a tela de Login")
        self.botao_sair.setAccessibleName("Botão Sair e Fechar o Aplicativo")
        
        self.botao_prosseguir.clicked.connect(self.aceitar_e_prosseguir)
        self.botao_sair.clicked.connect(self.sair_aplicativo)
        
        botoes_layout.addWidget(self.botao_prosseguir)
        botoes_layout.addWidget(self.botao_sair)
        
        layout.addLayout(botoes_layout)
        self.setLayout(layout)
        
        self.setTabOrder(self.text_area, self.checkbox_aceite)
        self.setTabOrder(self.checkbox_aceite, self.botao_prosseguir)
        self.setTabOrder(self.botao_prosseguir, self.botao_sair)
        self.setTabOrder(self.botao_sair, self.text_area)

        self.text_area.setFocus() 

    def atualizar_estado_botao(self):
        self.botao_prosseguir.setEnabled(self.checkbox_aceite.isChecked())
        if self.checkbox_aceite.isChecked():
            self.botao_prosseguir.setFocus() 

    def aceitar_e_prosseguir(self):
        self.accept() 

    def sair_aplicativo(self):
        self.reject() 

class InstallerWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Instalador - Vou Te Buscar")
        self.login = None
        self.main_app = None 

        layout = QVBoxLayout()
        self.label = QLabel("Bem-vindo ao instalador do aplicativo Vou Te Buscar.")
        self.botao_avancar = QPushButton("Avançar para Termos de Serviço")
        self.botao_voltar = QPushButton("Sair")
        self.label.setAccessibleName("Informação: Bem-vindo ao instalador")
        self.botao_avancar.setAccessibleName("Botão Avançar para Termos de Serviço")
        self.botao_voltar.setAccessibleName("Botão Sair do Aplicativo")
        
        self.botao_avancar.clicked.connect(self.abrir_contrato) 
        self.botao_voltar.clicked.connect(self.fechar_aplicativo)
        
        layout.addWidget(self.label)
        layout.addWidget(self.botao_avancar)
        layout.addWidget(self.botao_voltar)
        self.setLayout(layout)
        self.botao_avancar.setFocus()
        
    def abrir_contrato(self):
        self.license_window = LicenseWindow(self)
        if self.license_window.exec_() == QDialog.Accepted:
            self.abrir_login()
        else:
            self.fechar_aplicativo()

    def abrir_login(self):
        self.login = LoginWindow(self)
        self.login.show()
        self.hide() 
        
    def fechar_aplicativo(self):
        QApplication.quit()


class LoginWindow(QWidget):
    def __init__(self, instalador):
        super().__init__()
        self.instalador = instalador
        self.main_app = None
        
        self.setWindowTitle("Vou Te Buscar - Login")
        layout = QVBoxLayout()
        self.nome = QLineEdit()
        self.cpf = QLineEdit()
        self.email = QLineEdit()
        self.endereco = QLineEdit()
        self.botao_login = QPushButton("Entrar")
        self.botao_voltar = QPushButton("Voltar") 
        
        self.nome.setPlaceholderText("Nome completo")
        self.cpf.setPlaceholderText("CPF (apenas números)")
        self.email.setPlaceholderText("Email")
        self.endereco.setPlaceholderText("Endereço")
        
        self.nome.setAccessibleName("Campo de nome completo")
        self.cpf.setAccessibleName("Campo de CPF")
        self.email.setAccessibleName("Campo de email")
        self.endereco.setAccessibleName("Campo de endereço")
        self.botao_login.setAccessibleName("Botão Entrar")
        self.botao_voltar.setAccessibleName("Botão Voltar para a Tela de Termos de Serviço")
        
        layout.addWidget(self.nome)
        layout.addWidget(self.cpf)
        layout.addWidget(self.email)
        layout.addWidget(self.endereco)
        layout.addWidget(self.botao_login)
        layout.addWidget(self.botao_voltar)
        
        self.botao_login.clicked.connect(self.validar_login)
        self.botao_voltar.clicked.connect(self.voltar_instalador)
        
        self.setLayout(layout)
        
        self.endereco.returnPressed.connect(self.validar_login) 

        self.setTabOrder(self.nome, self.cpf)
        self.setTabOrder(self.cpf, self.email)
        self.setTabOrder(self.email, self.endereco)
        self.setTabOrder(self.endereco, self.botao_login)
        self.setTabOrder(self.botao_login, self.botao_voltar)
        
    def validar_login(self):
        nome = self.nome.text().strip()
        
        cpf_input = self.cpf.text()
        cpf = re.sub(r'[\s\.-]', '', cpf_input).strip()
        
        email = self.email.text().strip()
        endereco = self.endereco.text().strip()
        
        try:
            if not nome or not cpf_input or not email or not endereco:
                QMessageBox.warning(self, "Erro de Validação", "Todos os campos devem ser preenchidos.")
                
                if not nome: self.nome.setFocus()
                elif not cpf_input: self.cpf.setFocus()
                elif not email: self.email.setFocus()
                else: self.endereco.setFocus()
                return
            
            if not validar_cpf(cpf):
                QMessageBox.warning(self, "Erro de Validação", "CPF inválido. Use apenas 11 dígitos numéricos, sem caracteres especiais.")
                self.cpf.setFocus() 
                return
                
            if not validar_email(email):
                QMessageBox.warning(self, "Erro de Validação", "E-mail inválido. Verifique o formato (ex: nome@dominio.com).")
                self.email.setFocus() 
                return
                
            self.main_app = MainWindow(self.instalador)
            self.main_app.show()
            
            QTimer.singleShot(250, self.close)
            
        except Exception as e:
            QMessageBox.critical(self, "Erro Crítico de Login", f"Ocorreu um erro inesperado ao tentar entrar: {e}. Por favor, preencha todos os campos corretamente.")
            self.nome.setFocus()

        
    def voltar_instalador(self):
        self.close()
        self.instalador.show() 
        self.instalador.abrir_contrato() 


class MainWindow(QWidget):
    def __init__(self, instalador):
        super().__init__()
        self.instalador = instalador
        self.setWindowTitle("Vou Te Buscar - Solicitar Corrida")
        layout = QVBoxLayout()
        
        self.corrida_em_andamento = False

        self.botao_corrida = QPushButton("Solicitar Corrida")
        self.botao_cancelar = QPushButton("Cancelar Corrida") 
        self.botao_cancelar.setEnabled(False) 

        botoes_acao_layout = QHBoxLayout()
        botoes_acao_layout.addWidget(self.botao_corrida)
        botoes_acao_layout.addWidget(self.botao_cancelar)

        self.label_categoria = QLabel("1. Escolha a Categoria e Preço:")
        self.categoria = QComboBox() 
        self.label_preco = QLabel("Preço da Corrida: R$ 0,00") 
        self.label_motorista = QLabel("2. Motoristas disponíveis:")
        self.motorista = QComboBox()
        self.label_pagamento = QLabel("3. Formas de pagamento:")
        self.pagamento = QComboBox()
        
        self.label_historico = QLabel("Histórico de Corridas")
        self.historico = QListWidget()
        self.botao_limpar_historico = QPushButton("Limpar Histórico")
        self.botao_limpar_historico.setAccessibleName("Botão para apagar todo o histórico de corridas registradas.")
        self.botao_limpar_historico.clicked.connect(self.limpar_historico)

        self.label_destino = QLabel("4. Pesquisar Local de Destino em São Paulo:")
        self.campo_destino = QLineEdit()
        self.lista_lugares = QListWidget() 

        self.label_mensagem = QLabel("5. Enviar Mensagem/Dúvida para o Motorista:")
        self.campo_mensagem = QLineEdit() 
        self.botao_enviar_msg = QPushButton("Enviar Mensagem")
        self.botao_enviar_msg.setEnabled(False)
        
        self.status_motorista = QLabel("Aguardando solicitação de corrida...") 
        self.status_motorista.setFocusPolicy(Qt.TabFocus) 
        self.status_motorista.setAccessibleName("Caixa de Status e Resposta do Motorista") 
        self.status_motorista.setAccessibleDescription("Exibe o status da corrida e as mensagens de texto do motorista. Use Tab para ler a última mensagem.")

        self.label_feedback = QLabel("Feedback:")
        self.botao_feedback = QPushButton("Enviar Feedback")
        self.feedback = EscapeTextEdit(self.botao_feedback) 
        
        self.feedback.setAccessibleName("o campo de edição pro usuário mandar o feedback escreva o seu feedback edição")
        
        self.label_item = QLabel("Item Perdido (Descreva o item e sua localização no carro):")
        
        self.botao_item = QPushButton("Enviar Reporte de Item Perdido")
        self.botao_item.setAccessibleName("Botão Enviar Reporte de Item Perdido")
        
        self.item_perdido = EscapeTextEdit(self.botao_item)
        self.item_perdido.setAccessibleName("Campo de edição de item perdido. Descreva o item esquecido e onde ele estava no carro.")
        
        self.botao_sair = QPushButton("Sair")


        categoria_items = [f"{cat} - {data['preco']}" for cat, data in motoristas_info.items()]
        self.categoria.addItems(categoria_items)
        
        self.pagamento.addItems(["Dinheiro", "Pix", "Cartão"]) 

        self.categoria.setAccessibleName("Seletor de categorias de carros caixa de combinação")
        self.motorista.setAccessibleName("Motoristas caixa de combinação")
        self.pagamento.setAccessibleName("Seletor de categoria de formas de pagamento caixa de combinação")

        self.item_perdido.setPlaceholderText("Ex: Um celular Samsung preto, estava no banco de trás, ao lado direito.")
        self.campo_destino.setPlaceholderText("Ex: Avenida Paulista")
        self.lista_lugares.addItems(lugares_sao_paulo)

        self.botao_corrida.setAccessibleName("Botão Solicitar Corrida")
        self.botao_cancelar.setAccessibleName("Botão Cancelar Corrida Ativa") 
        self.botao_enviar_msg.setAccessibleName("Botão Enviar Mensagem de Texto para o Motorista")
        self.campo_mensagem.setAccessibleName("Campo de texto para mensagem ou dúvida ao motorista")
        self.campo_destino.setAccessibleName("Campo de pesquisa de local de destino")
        self.lista_lugares.setAccessibleName("Lista de resultados da pesquisa de lugares de São Paulo")

        layout.addLayout(botoes_acao_layout) 
        layout.addWidget(self.label_categoria)
        layout.addWidget(self.categoria)
        layout.addWidget(self.label_preco)
        layout.addWidget(self.label_motorista)
        layout.addWidget(self.motorista)
        layout.addWidget(self.label_pagamento)
        layout.addWidget(self.pagamento)
        
        layout.addWidget(self.label_destino)
        layout.addWidget(self.campo_destino)
        layout.addWidget(self.lista_lugares)
        
        layout.addWidget(self.label_mensagem)
        layout.addWidget(self.campo_mensagem)
        layout.addWidget(self.botao_enviar_msg) 
        layout.addWidget(self.status_motorista) 
        
        layout.addWidget(self.label_historico)
        layout.addWidget(self.historico)
        layout.addWidget(self.botao_limpar_historico)
        
        layout.addWidget(self.label_item)
        layout.addWidget(self.item_perdido)
        layout.addWidget(self.botao_item)
        
        layout.addWidget(self.label_feedback)
        layout.addWidget(self.feedback)
        layout.addWidget(self.botao_feedback)
        
        layout.addWidget(self.botao_sair)

        self.setLayout(layout)

        self.setTabOrder(self.botao_corrida, self.botao_cancelar) 
        self.setTabOrder(self.botao_cancelar, self.categoria)
        self.setTabOrder(self.categoria, self.motorista)
        self.setTabOrder(self.motorista, self.pagamento)
        self.setTabOrder(self.pagamento, self.campo_destino)       
        self.setTabOrder(self.campo_destino, self.lista_lugares)   
        self.setTabOrder(self.lista_lugares, self.campo_mensagem)  
        self.setTabOrder(self.campo_mensagem, self.botao_enviar_msg)
        self.setTabOrder(self.botao_enviar_msg, self.status_motorista)
        self.setTabOrder(self.status_motorista, self.historico) 
        self.setTabOrder(self.historico, self.botao_limpar_historico)
        self.setTabOrder(self.botao_limpar_historico, self.item_perdido) 
        self.setTabOrder(self.item_perdido, self.botao_item) 
        self.setTabOrder(self.botao_item, self.feedback)
        self.setTabOrder(self.feedback, self.botao_feedback)
        self.setTabOrder(self.botao_feedback, self.botao_sair)
        self.setTabOrder(self.botao_sair, self.botao_corrida) 

        self.categoria.currentTextChanged.connect(self.atualizar_motoristas)
        self.categoria.currentTextChanged.connect(self.atualizar_preco) 
        self.campo_destino.textChanged.connect(self.filtrar_lugares) 
        
        self.botao_corrida.clicked.connect(self.solicitar_corrida)
        self.botao_cancelar.clicked.connect(self.cancelar_corrida) 
        
        self.campo_mensagem.returnPressed.connect(self.enviar_mensagem) 
        self.botao_enviar_msg.clicked.connect(self.enviar_mensagem)     
        
        self.botao_feedback.clicked.connect(self.enviar_feedback)
        self.botao_item.clicked.connect(self.reportar_item)

        self.botao_sair.clicked.connect(self.fechar_aplicativo)

        self.atualizar_motoristas()
        self.atualizar_preco() 

    def _get_current_categoria_name(self):
        full_text = self.categoria.currentText()
        if ' - ' in full_text:
            return full_text.split(' - ')[0].strip()
        return full_text 

    def atualizar_motoristas(self):
        categoria = self._get_current_categoria_name()
        self.motorista.clear()
        if categoria in motoristas_info: 
            self.motorista.addItems(motoristas_info[categoria]['motoristas'])

    def atualizar_preco(self):
        categoria_nome = self._get_current_categoria_name()
        if categoria_nome in motoristas_info:
            preco = motoristas_info[categoria_nome]['preco']
            self.label_preco.setText(f"Preço da Corrida: {preco}")
            self.label_preco.setAccessibleName(f"O preço da categoria {categoria_nome} é {preco}")

    def filtrar_lugares(self):
        termo = self.campo_destino.text().lower().strip()
        self.lista_lugares.clear()
        
        resultados = [l for l in lugares_sao_paulo if termo in l.lower()]
        
        if resultados:
            self.lista_lugares.addItems(resultados)
        elif not termo:
            self.lista_lugares.addItems(lugares_sao_paulo)
        else:
            self.lista_lugares.addItem("Nenhum lugar encontrado em São Paulo.")

    def solicitar_corrida(self):
        categoria_selecionada = self._get_current_categoria_name()
        motorista_nome = self.motorista.currentText()
        forma = self.pagamento.currentText()
        
        if self.corrida_em_andamento:
             QMessageBox.warning(self, "Alerta", "Uma corrida já está em andamento. Cancele-a antes de solicitar uma nova.")
             self.botao_cancelar.setFocus()
             return

        info_categoria = motoristas_info.get(categoria_selecionada, {})
        carro = info_categoria.get('carro', 'Modelo Não Informado')
        cor = info_categoria.get('cor', 'Cor Não Informada')
        
        mensagem_motorista = random.choice(RESPOSTAS_TEMPO)
        
        self.corrida_em_andamento = True
        self.botao_corrida.setEnabled(False)
        self.botao_cancelar.setEnabled(True)
        self.botao_enviar_msg.setEnabled(True)
        
        agora = QDateTime.currentDateTime()
        data_hora_formatada = agora.toString("dd/MM/yyyy HH:mm:ss")
        
        historico_corridas.append({"data_hora": agora, "motorista": motorista_nome, "categoria": categoria_selecionada, "carro": carro, "cor": cor})
        
        self.historico.addItem(f"[{data_hora_formatada}] Categoria: {categoria_selecionada} c/ {motorista_nome} (Carro: {cor} {carro})")
        
        status_text_exibido = f"Corrida solicitada! Seu motorista ({motorista_nome}) chegou em um carro {cor} ({carro}). Ele diz: \"{mensagem_motorista}\""
        self.status_motorista.setText(status_text_exibido)
        self.status_motorista.setFocus() 
        
        QMessageBox.information(
            self, 
            "Corrida Solicitada", 
            f"Corrida solicitada com {motorista_nome} ({categoria_selecionada}). Veículo: {cor} {carro}."
        )
        
        self.campo_mensagem.setFocus()

    def cancelar_corrida(self):
        if not self.corrida_em_andamento:
            QMessageBox.information(self, "Cancelar Corrida", "Nenhuma corrida ativa para cancelar.")
            return

        motorista_info = historico_corridas[-1] if historico_corridas else {"motorista": self.motorista.currentText(), "categoria": "Desconhecida"}
        nome_motorista = motorista_info.get("motorista", self.motorista.currentText())
        categoria = motorista_info.get("categoria", "Desconhecida")
        
        self.corrida_em_andamento = False
        self.botao_corrida.setEnabled(True)
        self.botao_cancelar.setEnabled(False)
        self.botao_enviar_msg.setEnabled(False)

        self.status_motorista.setText(f"Corrida {categoria} com {nome_motorista} cancelada pelo usuário. Solicite uma nova corrida.")
        
        agora = QDateTime.currentDateTime()
        data_hora_formatada = agora.toString("dd/MM/yyyy HH:mm:ss")
        self.historico.addItem(f"[{data_hora_formatada}] CANCELADA: Corrida {categoria} com {nome_motorista}")
        
        QMessageBox.information(
            self, 
            "Corrida Cancelada", 
            f"A corrida com {nome_motorista} foi cancelada. Agora você pode solicitar uma nova ou mudar de categoria."
        )
        
        self.botao_corrida.setFocus()

    def enviar_mensagem(self):
        if not self.corrida_em_andamento:
            QMessageBox.warning(self, "Mensagem", "Você só pode enviar mensagens durante uma corrida ativa.")
            self.botao_corrida.setFocus()
            return

        msg_usuario = self.campo_mensagem.text().strip()
        nome_motorista = self.motorista.currentText()
        
        if not msg_usuario:
            QMessageBox.warning(self, "Mensagem", "O campo de mensagem não pode estar vazio.")
            self.campo_mensagem.setFocus()
            return
        
        try:
            mensagem_motorista = obter_resposta_motorista(msg_usuario, nome_motorista)
        except:
            QMessageBox.critical(self, "Erro na Comunicação", "Ocorreu um erro inesperado ao processar a resposta. Tente novamente.")
            self.campo_mensagem.setFocus()
            return
        
        status_text = f"Você perguntou: {msg_usuario}. {nome_motorista} responde: \"{mensagem_motorista}\""
        self.status_motorista.setText(status_text)
        
        self.status_motorista.setFocus()
        
        self.campo_mensagem.clear()
        QTimer.singleShot(100, self.campo_mensagem.setFocus)
        
        self.historico.addItem(f"MSG para {nome_motorista}: {msg_usuario} | Resp: {mensagem_motorista}")

    def enviar_feedback(self):
        fb = self.feedback.toPlainText()
        if fb:
            new_title = "Feedback Recebido e Processado"
            new_message = (
                "Seu feedback foi recebido com sucesso por nossa equipe de qualidade. "
                "Agradecemos sua contribuição, pois ela é fundamental para a melhoria contínua "
                "dos nossos serviços e para a plataforma. O número de protocolo do seu registro é: "
                f"FB-{random.randint(10000, 99999)}."
            )
            QMessageBox.information(self, new_title, new_message)
            self.feedback.clear()
        else:
            QMessageBox.warning(self, "Feedback", "Por favor, escreva seu feedback antes de enviar.")

    def reportar_item(self):
        item_descricao = self.item_perdido.toPlainText().strip()
        
        if not item_descricao:
            QMessageBox.warning(self, "Item Perdido", "Por favor, descreva o item que você perdeu antes de enviar o reporte.")
            self.item_perdido.setFocus()
            return
        
        taxa = obter_taxa_devolucao(item_descricao)
        
        resposta = (
            f"Reporte de Item Perdido Recebido. Item descrito: '{item_descricao[:40]}...'.\n\n"
            f"Foi identificada uma Taxa de Devolução de **{taxa}**, que deverá ser paga "
            f"ao motorista no momento da entrega do item. Entraremos em contato com o motorista "
            f"para confirmar se o item foi encontrado e agendar a devolução."
        )
        
        QMessageBox.information(self, "Item Perdido - Próximos Passos", resposta)
        
        self.historico.addItem(f"ITEM PERDIDO: Reportado - {item_descricao[:30]}... (Taxa: {taxa})")
        self.item_perdido.clear()
        self.botao_item.setFocus()
        
    def limpar_historico(self):
        if not historico_corridas:
            QMessageBox.information(self, "Limpar Histórico", "O histórico de corridas já está vazio.")
            return

        reply = QMessageBox.question(
            self, 'Limpar Histórico',
            "Tem certeza que deseja apagar permanentemente todo o histórico de corridas registradas?",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No)

        if reply == QMessageBox.Yes:
            historico_corridas.clear()
            self.historico.clear()
            QMessageBox.information(self, "Histórico Limpo", "O histórico de corridas foi apagado com sucesso.")
            self.botao_limpar_historico.setFocus()

    def fechar_aplicativo(self):
        self.close()
        self.instalador.fechar_aplicativo()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    installer = InstallerWindow()
    installer.show()
    sys.exit(app.exec_())