import customtkinter as ctk
from tkinter import messagebox
import re
from datetime import date, datetime
from pathlib import Path
from PIL import Image
from modelo import Livro, Revista, DVD, Emprestimo

ctk.set_appearance_mode('dark')
ctk.set_default_color_theme('blue')
FUNDO = '#242424'
MENU = '#2b2b2b'
PAINEL = '#303132'
CAMPO = '#363739'
CINZA = '#3c3d3f'
AZUL = '#20699e'
VERDE = '#82c58b'
VERMELHO = '#e08080'
SUAVE = '#b7b7b7'
ALTURA_CAMPO = 42

def colocar(widget, **posicao):
    widget.pack(**posicao)
    return widget

def quadro(pai, **posicao):
    painel = ctk.CTkFrame(pai, fg_color='transparent')
    return colocar(painel, **posicao) if posicao else painel

def campo(pai, altura=ALTURA_CAMPO, **opcoes):
    return ctk.CTkEntry(pai, height=altura, fg_color=CAMPO, corner_radius=8,
                        border_width=1, font=('Arial', 15), **opcoes)

def limpar_campos(*campos):
    for entrada in campos:
        entrada.delete(0, 'end')

def limpar(pai):
    for widget in pai.winfo_children():
        widget.destroy()

class CampoSelecao(ctk.CTkButton):
    def __init__(self, pai, valores, comando=None, largura=180, altura=ALTURA_CAMPO):
        super().__init__(pai, text=valores[0] if valores else '', command=self.alternar, width=largura,
                         height=altura, corner_radius=8, anchor='w',
                         fg_color=CAMPO, hover_color=CAMPO, font=('Arial', 15))
        self.app = self.winfo_toplevel()
        self.comando = comando
        self.popup = None
        self.opcoes = dict.fromkeys(valores)
        seta = ctk.CTkLabel(self, text='▾', fg_color=CAMPO, width=24, font=('Arial', 17))
        seta.place(relx=1, rely=.5, x=-8, anchor='e')
        seta.bind('<Button-1>', lambda e: self.alternar())

    def get(self):
        return self.cget('text')

    def set(self, valor):
        self.configure(text=valor)

    def atualizar_objetos(self, objetos, vazio='', selecionado=None):
        self.fechar()
        self.opcoes = objetos or ({vazio: None} if vazio else {})
        valores = list(self.opcoes)
        self.set(valores[0] if valores else '')
        for texto, objeto in objetos.items():
            if objeto is selecionado:
                self.set(texto)

    def objeto(self, mensagem=None):
        objeto = self.opcoes.get(self.get())
        if objeto is None and mensagem:
            raise ValueError(mensagem)
        return objeto

    def fechar(self):
        if self.popup is not None:
            self.popup.destroy()
            self.popup = None
        if self.app.seletor_aberto is self:
            self.app.seletor_aberto = None

    def alternar(self):
        if self.popup is not None or not self.opcoes:
            self.fechar()
            return
        self.app.fechar_seletor()
        largura, altura = self.app.winfo_width(), self.app.winfo_height()
        x = self.winfo_rootx() - self.app.winfo_rootx()
        y = self.winfo_rooty() - self.app.winfo_rooty()
        h = self.winfo_height()
        desejado = min(6, len(self.opcoes)) * h + 8
        abaixo = altura - y - h - 4
        acima = y - 4
        para_cima = abaixo < desejado and acima > abaixo
        tamanho = min(desejado, acima if para_cima else abaixo)
        if tamanho <= 0:
            return
        topo = y - tamanho - 2 if para_cima else y + h + 2
        self.popup = ctk.CTkFrame(self.app, fg_color=CAMPO, corner_radius=8, border_width=1)
        self.popup.place(relx=x/largura, rely=topo/altura,
                         relwidth=self.winfo_width()/largura, relheight=tamanho/altura)
        lista = colocar(ctk.CTkScrollableFrame(self.popup, fg_color=CAMPO, corner_radius=6), fill='both', expand=True, padx=3, pady=3)
        for valor in self.opcoes:
            ctk.CTkButton(lista, text=valor, anchor='w', height=34, font=('Arial', 14),
                          fg_color=AZUL if valor == self.get() else CAMPO, hover_color=AZUL,
                          command=lambda v=valor: self.escolher(v)).pack(fill='x', pady=1)
        self.popup.lift()
        self.app.seletor_aberto = self

    def escolher(self, valor):
        self.fechar()
        self.set(valor)
        if self.comando is not None:
            self.comando(valor)

def rotulo(pai, texto, tamanho=14, cor='#f2f2f2', negrito=False, anchor='w', **opcoes):
    peso = 'bold' if negrito else 'normal'
    return ctk.CTkLabel(pai, text=texto, font=('Arial', tamanho, peso), text_color=cor, anchor=anchor, **opcoes)

def dinheiro(valor):
    return f'R$ {valor:.2f}'.replace('.', ',')

def aviso(pai, titulo, texto, erro=False, confirmar=False):
    pai.fechar_seletor()
    if confirmar:
        return messagebox.askyesno(titulo, texto, parent=pai, default='no')
    if erro:
        return messagebox.showerror(titulo, texto, parent=pai)
    return messagebox.showinfo(titulo, texto, parent=pai)

class App(ctk.CTk):
    def __init__(self, sistema):
        super().__init__()
        self.sistema = sistema
        self.title('Sistema de Biblioteca')
        self.geometry('1000x620')
        self.minsize(900, 580)
        self.configure(fg_color=FUNDO)
        self.tela_atual = None
        self.seletor_aberto = None
        self.bind('<Button-1>', self.fechar_seletor, add='+')
        self.bind('<Escape>', lambda e: self.fechar_seletor(), add='+')
        self.bind('<Configure>', self.fechar_ao_redimensionar, add='+')
        self.mostrar('Login')

    def fechar_seletor(self, evento=None):
        seletor = self.seletor_aberto
        if seletor is None:
            return
        if evento is not None:
            widget = str(evento.widget)
            for componente in (seletor, seletor.popup):
                caminho = str(componente)
                if widget == caminho or widget.startswith(caminho + '.'):
                    return
        seletor.fechar()

    def fechar_ao_redimensionar(self, evento):
        if evento.widget is self:
            self.fechar_seletor()

    def mostrar(self, nome, item=None):
        self.fechar_seletor()
        if self.sistema.usuario_logado is None:
            nome = 'Login'
        elif nome not in TELAS or (nome == 'Área do bibliotecário' and self.sistema.usuario_logado.perfil != 'Bibliotecário'):
            nome = 'Acervo'
        if self.tela_atual is not None:
            self.tela_atual.destroy()
        if nome == 'Empréstimo':
            self.tela_atual = TELAS[nome](self, item)
        else:
            self.tela_atual = TELAS[nome](self)
        self.tela_atual.pack(fill='both', expand=True)

    def sair(self):
        self.sistema.logout()
        self.mostrar('Login')

class TelaLogin(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color=FUNDO, corner_radius=0)
        self.app = master
        self.fontes = []
        self.rotulos = []
        self.tamanho = None
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=4, uniform='login')
        self.grid_columnconfigure(1, weight=6, uniform='login')
        self.esquerda = ctk.CTkFrame(self, fg_color=AZUL, corner_radius=23)
        self.esquerda.grid(row=0, column=0, padx=(20, 8), pady=14, sticky='nsew')
        marca = quadro(self.esquerda)
        marca.place(relx=.5, rely=.35, anchor='center')
        imagem = Image.open(Path(__file__).with_name('livro.png'))
        self.icone = ctk.CTkImage(imagem, size=(100, 90))
        self.logo = colocar(ctk.CTkLabel(marca, text='', image=self.icone, height=90), pady=(0, 8))
        self.rotulo_login(marca, 'Biblioteca', 35, 44, 'bold').pack()
        self.rotulo_login(marca, 'sistema de gerenciamento\nde empréstimos', 15, 38).pack()
        direita = quadro(self)
        direita.grid(row=0, column=1, sticky='nsew')
        form = self.formulario = quadro(direita)
        form.place(relx=.5, rely=.42, relwidth=.8, anchor='center')
        self.rotulo_login(form, 'Bem-vindo!', 35, 44, 'bold').pack()
        self.subtitulo = colocar(self.rotulo_login(form, 'Faça login para acessar o sistema.', 15, 28, cor=SUAVE), pady=(0, 26))
        self.rotulo_login(form, 'Matrícula', 16, 28, 'bold').pack(anchor='w')
        self.matricula = colocar(ctk.CTkEntry(form, placeholder_text='Digite sua matrícula', height=49, fg_color=CAMPO, font=self.fonte(16)), fill='x', pady=(5, 18))
        self.rotulo_login(form, 'Senha', 16, 28, 'bold').pack(anchor='w')
        self.senha = colocar(ctk.CTkEntry(form, placeholder_text='Digite sua senha', height=49, fg_color=CAMPO, font=self.fonte(16), show='*'), fill='x', pady=(5, 15))
        self.ver_senha = colocar(ctk.CTkCheckBox(form, text='Mostrar Senha', font=self.fonte(15), command=self.mostrar_senha), anchor='w')
        self.entrar = colocar(ctk.CTkButton(form, text='Entrar', height=50, fg_color=AZUL, font=self.fonte(20, 'bold'), command=self.login), fill='x', pady=(40, 0))
        self.senha.bind('<Return>', lambda event: self.login())
        self.matricula.bind('<Return>', lambda event: self.senha.focus_set())
        self.bind('<Configure>', self.redimensionar)
        if self.app.sistema.bloqueado:
            self.entrar.configure(state='disabled')

    def fonte(self, tamanho, peso='normal'):
        fonte = ctk.CTkFont(family='Arial', size=tamanho, weight=peso)
        self.fontes.append((fonte, tamanho))
        return fonte

    def rotulo_login(self, pai, texto, tamanho, altura, peso='normal', cor='#f2f2f2'):
        rotulo = ctk.CTkLabel(pai, text=texto, height=altura, font=self.fonte(tamanho, peso), text_color=cor)
        self.rotulos.append((rotulo, altura))
        return rotulo

    def redimensionar(self, evento):
        dimensoes = re.match(r'(\d+)x(\d+)', self.app.geometry())
        if dimensoes is None:
            return
        largura, altura = map(int, dimensoes.groups())
        if largura < 100 or altura < 100 or self.tamanho == (largura, altura):
            return
        self.tamanho = (largura, altura)
        escala = min(largura / 1000, altura / 620)
        self.formulario.place_configure(relwidth=min(.82, 800 * escala / largura))
        for fonte, tamanho in self.fontes:
            fonte.configure(size=round(tamanho * escala))
        for rotulo, altura_base in self.rotulos:
            rotulo.configure(height=round(altura_base * escala))
        self.logo.configure(height=round(90 * escala))
        self.icone.configure(size=(round(100 * escala), round(90 * escala)))
        self.esquerda.configure(corner_radius=round(23 * escala))
        self.esquerda.grid(padx=(round(20 * escala), round(8 * escala)), pady=round(14 * escala))
        for campo in (self.matricula, self.senha):
            campo.configure(height=round(49 * escala))
        self.ver_senha.configure(checkbox_width=round(24 * escala), checkbox_height=round(24 * escala), height=round(24 * escala))
        self.entrar.configure(height=round(50 * escala))
        self.logo.pack(pady=(0, round(8 * escala)))
        self.subtitulo.pack(pady=(0, round(26 * escala)))
        self.matricula.pack(pady=(round(5 * escala), round(18 * escala)))
        self.senha.pack(pady=(round(5 * escala), round(15 * escala)))
        self.entrar.pack(pady=(round(40 * escala), 0))

    def mostrar_senha(self):
        self.senha.configure(show='' if self.ver_senha.get() else '*')

    def login(self):
        if self.app.sistema.bloqueado:
            return
        try:
            self.app.sistema.login(self.matricula.get(), self.senha.get())
            self.app.mostrar('Acervo')
        except ValueError as erro:
            aviso(self.app, 'Login', str(erro), erro=True)
            if self.app.sistema.bloqueado:
                self.entrar.configure(state='disabled')

class TelaBase(ctk.CTkFrame):
    altura_botao = ALTURA_CAMPO
    fonte_botao = 15

    def __init__(self, master, titulo):
        super().__init__(master, fg_color=FUNDO, corner_radius=0)
        self.app = master
        self.sistema = master.sistema
        self.usuario = self.sistema.usuario_logado
        self.admin = self.usuario.perfil == 'Bibliotecário'
        menu = colocar(ctk.CTkFrame(self, width=210, fg_color=MENU, corner_radius=0), side='left', fill='y')
        menu.pack_propagate(False)
        rotulo(menu, 'Biblioteca', 28, negrito=True, anchor='center').pack(pady=(24, 24))
        for nome in ('Acervo', 'Empréstimo', 'Devolução', 'Histórico'):
            if nome in TELAS:
                self.botao_menu(menu, nome, titulo).pack(fill='x', padx=14, pady=6)
        inferior = quadro(menu, side='bottom', fill='x', padx=14, pady=16)
        rotulo(inferior, self.usuario.nome, 13, negrito=True, wraplength=180).pack(fill='x')
        perfil = 'Bibliotecário' if self.admin else type(self.usuario).__name__
        rotulo(inferior, 'Perfil: ' + perfil, 13, SUAVE).pack(fill='x')
        opcoes = ['Área do bibliotecário', 'Sair'] if self.admin and 'Área do bibliotecário' in TELAS else ['Sair']
        for nome in opcoes:
            self.botao_menu(inferior, nome, titulo).pack(fill='x', pady=(8, 0))
        self.conteudo = quadro(self, side='left', fill='both', expand=True, padx=22, pady=16)
        rotulo(self.conteudo, titulo, 32, negrito=True, anchor='center').pack(anchor='w', pady=(0, 14))

    def botao_menu(self, pai, nome, titulo):
        acao = self.app.sair if nome == 'Sair' else lambda: self.app.mostrar(nome)
        return ctk.CTkButton(pai, text=nome, height=40, font=('Arial', 16),
                             fg_color=AZUL if nome == titulo else CINZA, command=acao)

    def botao(self, pai, texto, acao, cor=AZUL, largura=140, tamanho=None):
        return ctk.CTkButton(pai, text=texto, command=acao, fg_color=cor, width=largura,
                             height=self.altura_botao, corner_radius=8, font=('Arial', tamanho or self.fonte_botao, 'bold'))

    def campo_rotulado(self, pai, texto, entrada, margem=(4, 10), tamanho=14):
        rotulo(pai, texto, tamanho).pack(anchor='w')
        entrada.pack(fill='x', pady=margem)
        return entrada

    def seletor_rotulado(self, pai, texto, opcoes, comando, margem, tamanho=14, altura=ALTURA_CAMPO):
        seletor = CampoSelecao(pai, opcoes, comando, altura=altura)
        return self.campo_rotulado(pai, texto, seletor, margem, tamanho)

    def filtros(self, pai, titulo, dica, categoria, opcoes, buscar, compacto=False):
        linha = quadro(pai)
        if compacto:
            linha.pack(anchor='nw', padx=16, pady=(12, 10))
        else:
            linha.pack(fill='x', pady=(0, 18))
        linha.grid_columnconfigure(0, weight=1)
        altura = 36 if compacto else ALTURA_CAMPO
        busca = campo(linha, altura, placeholder_text=dica, width=280 if compacto else 140)
        seletor = CampoSelecao(linha, opcoes, lambda v: buscar(),
                               largura=155 if compacto else 190, altura=altura)
        rotulo(linha, titulo).grid(row=0, column=0, sticky='w', pady=(0, 4))
        rotulo(linha, categoria).grid(row=0, column=2, sticky='w', pady=(0, 4))
        busca.grid(row=1, column=0, sticky='ew')
        self.botao(linha, 'Buscar', buscar, largura=95).grid(row=1, column=1, padx=10)
        seletor.grid(row=1, column=2, sticky='ew')
        busca.bind('<Return>', lambda e: buscar())
        return busca, seletor

    def selecionar_usuario(self, pai, comando, para_devolucao=False):
        leitores = {}
        for usuario in self.sistema.usuarios:
            if usuario.perfil != 'Usuário':
                continue
            if usuario.situacao != 'Ativo' and not (para_devolucao and self.sistema.emprestimos_ativos(usuario)):
                continue
            texto = f'{usuario.matricula} - {usuario.nome}'
            if usuario.situacao != 'Ativo':
                texto += f' ({usuario.situacao})'
            leitores[texto] = usuario
        self.seletor_usuario = self.seletor_rotulado(pai, 'Aluno ou professor', [], comando, (3, 8))
        self.seletor_usuario.atualizar_objetos(leitores, 'Nenhum usuário')

    def leitor(self):
        return self.seletor_usuario.objeto() if self.admin else self.usuario

class TelaAcervo(TelaBase):
    def __init__(self, master):
        super().__init__(master, 'Acervo')
        self.busca, self.categoria = self.filtros(
            self.conteudo, 'Buscar item', 'Buscar por título...', 'Categoria',
            ['Todos', 'Livro', 'Revista', 'DVD'], self.atualizar)
        self.lista = colocar(ctk.CTkScrollableFrame(self.conteudo, fg_color=MENU, corner_radius=5), fill='both', expand=True)
        self.total = colocar(rotulo(self.conteudo, '', cor=SUAVE), anchor='w', pady=(6, 0))
        self.atualizar()

    def atualizar(self):
        limpar(self.lista)
        total = 0
        for codigo, titulo, tipo, ano, situacao, _, _ in self.sistema.listar_acervo(self.busca.get()):
            if self.categoria.get() != 'Todos' and self.categoria.get() != tipo:
                continue
            total += 1
            self.lista.grid_columnconfigure(0, weight=1)
            texto = f'{titulo}\n{codigo} | {tipo} | {ano}'
            rotulo(self.lista, texto, justify='left', wraplength=320).grid(row=total, column=0, sticky='w', padx=16, pady=8)
            rotulo(self.lista, situacao, 14, VERDE if situacao == 'Disponível' else VERMELHO).grid(row=total, column=1, padx=20)
            botao = self.botao(self.lista, 'Emprestar' if self.admin else 'Solicitar empréstimo',
                               lambda c=codigo: self.app.mostrar('Empréstimo', c), largura=185 if not self.admin else 140)
            botao.grid(row=total, column=2, padx=16, pady=8)
            if situacao != 'Disponível':
                botao.configure(state='disabled', fg_color=CINZA)
        if total == 0:
            mensagem = 'Nenhum item encontrado.' if self.sistema.acervo else 'Nenhum item cadastrado.'
            rotulo(self.lista, mensagem, 15, SUAVE).grid(row=0, column=0, columnspan=3, sticky='w', padx=16, pady=24)
        self.total.configure(text=f'{total} itens encontrados')

class TelaEmprestimo(TelaBase):
    def __init__(self, master, codigo=None):
        super().__init__(master, 'Empréstimo')
        rotulo(self.conteudo, 'Selecione um item disponível para realizar o empréstimo.', cor=SUAVE).pack(anchor='w', pady=(0, 12))
        painel = colocar(ctk.CTkFrame(self.conteudo, fg_color=MENU), fill='both', expand=True)
        form = quadro(painel, fill='both', expand=True, padx=20, pady=12)
        rotulo(form, 'Novo empréstimo', 20, negrito=True, anchor='center').pack(anchor='w')
        if self.admin:
            self.selecionar_usuario(form, lambda v: self.atualizar())
        self.seletor = self.seletor_rotulado(form, 'Selecione o item', [], lambda v: self.atualizar(), (5, 12), 16)
        itens = {f'{i.codigo} - {i.titulo}': i for i in self.sistema.acervo if i.disponivel}
        self.seletor.atualizar_objetos(itens, 'Nenhum item disponível')
        for texto, item in itens.items():
            if item.codigo == codigo:
                self.seletor.set(texto)
        dados = quadro(form, fill='x')
        dados.grid_columnconfigure((0, 1), weight=1)
        self.valores = []
        for i, texto in enumerate(['Categoria', 'Prazo de empréstimo', 'Data de empréstimo', 'Data prevista de devolução']):
            r, c = divmod(i, 2)
            rotulo(dados, texto, 14, SUAVE).grid(row=r*2, column=c, sticky='w', pady=(5, 0))
            valor = rotulo(dados, '-', 17)
            valor.grid(row=r*2+1, column=c, sticky='w', pady=(0, 10))
            self.valores.append(valor)
        botoes = quadro(form, side='bottom', fill='x', pady=(8, 0))
        self.botao(botoes, 'Cancelar', lambda: self.app.mostrar('Acervo'), CINZA, 180).pack(side='left', padx=(0, 12))
        self.confirmar = colocar(self.botao(botoes, 'Confirmar empréstimo', self.emprestar), side='left', fill='x', expand=True)
        self.limite = colocar(rotulo(form, ''), side='bottom', anchor='w')
        self.situacao = colocar(rotulo(form, ''), side='bottom', anchor='e')
        self.atualizar()

    def atualizar(self):
        item, usuario = self.seletor.objeto(), self.leitor()
        hoje = date.today()
        valores = ['-', '-', hoje.strftime('%d/%m/%Y'), '-']
        pode = False
        if usuario:
            ativos, limite = len(self.sistema.emprestimos_ativos(usuario)), usuario.limite_itens()
            self.limite.configure(text=f'Empréstimos ativos: {ativos} de {limite}')
            pode = ativos < limite
            if item:
                previsao = Emprestimo(item, usuario, hoje)
                valores = [type(item).__name__, f'{(previsao.data_prevista - hoje).days} dias',
                           valores[2], previsao.data_prevista.strftime('%d/%m/%Y')]
        for campo, valor in zip(self.valores, valores):
            campo.configure(text=valor)
        texto, cor = '', SUAVE
        if usuario is None:
            self.limite.configure(text='Nenhum aluno ou professor cadastrado.')
        elif item is None:
            texto = 'Nenhum item disponível'
        else:
            texto = 'Limite disponível' if pode else 'Limite indisponível'
            cor = VERDE if pode else VERMELHO
        self.situacao.configure(text=texto, text_color=cor)
        self.confirmar.configure(state='normal' if pode and item else 'disabled')

    def emprestar(self):
        try:
            item = self.seletor.objeto('Selecione um item.')
            emprestimo = self.sistema.emprestar(item.codigo, usuario=self.leitor())
            aviso(self.app, 'Empréstimo', f'Empréstimo realizado!\nDevolução até {emprestimo.data_prevista:%d/%m/%Y}.')
            self.app.mostrar('Acervo')
        except ValueError as erro:
            aviso(self.app, 'Empréstimo', str(erro), erro=True)

class TelaDevolucao(TelaBase):
    def __init__(self, master):
        super().__init__(master, 'Devolução')
        form = quadro(self.conteudo, fill='both', expand=True, pady=(10, 0))
        if self.admin:
            self.selecionar_usuario(form, lambda v: self.carregar(), para_devolucao=True)
        self.seletor = self.seletor_rotulado(form, 'Selecionar empréstimo', ['Nenhum empréstimo'], lambda v: self.calcular(), (8, 20), 18)
        if self.admin:
            self.data = self.campo_rotulado(form, 'Data de devolução', campo(form), (8, 20), 18)
            self.data.insert(0, date.today().strftime('%d/%m/%Y'))
            self.data.bind('<KeyRelease>', lambda e: self.calcular())
        else:
            rotulo(form, 'Data de devolução', 18).pack(anchor='w')
            rotulo(form, date.today().strftime('%d/%m/%Y'), 16, SUAVE).pack(anchor='w', pady=(8, 20))
        self.multa = colocar(rotulo(form, 'Multa: R$ 0,00', 20), anchor='w', pady=(0, 8))
        self.confirmar = colocar(self.botao(form, 'Confirmar devolução', self.devolver, tamanho=16), fill='x', pady=(12, 0))
        self.carregar()

    def carregar(self):
        usuario = self.leitor()
        ativos = self.sistema.emprestimos_ativos(usuario) if usuario else []
        opcoes = {f'{e.item.codigo} - {e.item.titulo} (Empréstimo em {e.data_emprestimo:%d/%m/%Y})': e for e in ativos}
        self.seletor.atualizar_objetos(opcoes, 'Nenhum empréstimo')
        self.calcular()

    def data_informada(self):
        if not self.admin:
            return date.today()
        try:
            return datetime.strptime(self.data.get(), '%d/%m/%Y').date()
        except ValueError:
            raise ValueError('Informe uma data válida (DD/MM/AAAA).')

    def calcular(self):
        try:
            data = self.data_informada()
            multa = self.seletor.objeto('Selecione um empréstimo ativo.').calcular_multa(data)
            self.multa.configure(text='Multa: ' + dinheiro(multa), text_color=VERMELHO if multa else '#f2f2f2')
            self.confirmar.configure(state='normal')
        except ValueError as erro:
            self.multa.configure(text=str(erro), text_color=SUAVE)
            self.confirmar.configure(state='disabled')

    def devolver(self):
        try:
            data = self.data_informada() if self.admin else None
            multa = self.sistema.devolver(self.seletor.objeto('Selecione um empréstimo ativo.'), data, usuario=self.leitor())
            aviso(self.app, 'Devolução', 'Devolução realizada!\nMulta: ' + dinheiro(multa))
            self.app.mostrar('Histórico')
        except ValueError as erro:
            aviso(self.app, 'Devolução', str(erro), erro=True)

def linha_tabela(pai, linha, dados, larguras, cor_status):
    for coluna, texto in enumerate(dados):
        if linha == 0:
            pai.grid_columnconfigure(coluna, weight=larguras[coluna])
            rotulo(pai, texto, 13, negrito=True, anchor='center').grid(row=0, column=coluna, sticky='w', padx=6, pady=8)
        else:
            cor = cor_status if coluna == len(dados) - 1 else '#f2f2f2'
            ctk.CTkLabel(pai, text=texto, text_color=cor, anchor='w', justify='left', wraplength=larguras[coluna]).grid(row=linha, column=coluna, sticky='w', padx=6, pady=5)

def mensagem_vazia(pai, texto):
    ctk.CTkLabel(pai, text=texto, text_color=SUAVE).grid(row=1, column=0, columnspan=4, sticky='w', padx=10, pady=14)

class TelaHistorico(TelaBase):
    def __init__(self, master):
        super().__init__(master, 'Histórico')
        painel = colocar(ctk.CTkScrollableFrame(self.conteudo, fg_color=CAMPO, corner_radius=8), fill='both', expand=True, pady=(18, 20))
        linha_tabela(painel, 0, ['Item', 'Data do empréstimo', 'Data da devolução', 'Status / Multa'], [2, 1, 1, 1], None)
        historico = self.sistema.historico()
        for linha, e in enumerate(historico, start=1):
            nome = f'{type(e.item).__name__}: {e.item.titulo}'
            if self.admin:
                nome += '\n' + e.nome_usuario + ' (' + e.usuario.matricula + ')'
            devolucao = e.data_devolucao.strftime('%d/%m/%Y') if e.data_devolucao else '-'
            status = e.status()
            multa = e.multa if e.data_devolucao else e.calcular_multa(date.today())
            situacao = ('Finalizado' if status == 'Concluído' else status) + '\n' + dinheiro(multa)
            dados = [nome, e.data_emprestimo.strftime('%d/%m/%Y'), devolucao, situacao]
            linha_tabela(painel, linha, dados, [220, 130, 130, 130], VERMELHO if multa else '#f2f2f2')
        if not historico:
            mensagem_vazia(painel, 'Nenhum empréstimo registrado.')

class TelaBibliotecario(TelaBase):
    altura_botao = 36
    fonte_botao = 14

    def __init__(self, master):
        super().__init__(master, 'Área do bibliotecário')
        navegacao = quadro(self.conteudo, fill='x')
        painel = ctk.CTkFrame(self.conteudo, fg_color=PAINEL, corner_radius=10,
                              background_corner_colors=(PAINEL, FUNDO, FUNDO, FUNDO))
        painel.pack(fill='both', expand=True, pady=(0, 12))
        painel.pack_propagate(False)
        self.abas = {}
        abas = [('Cadastrar item', self.cadastro_item), ('Cadastrar usuário', self.cadastro_usuario), ('Consultar registros', self.consulta), ('Gerenciar usuários', self.gerenciar_usuarios)]
        for nome, criar in abas:
            botao = ctk.CTkButton(navegacao, text=nome, width=145, height=36,
                                  corner_radius=8, font=('Arial', 13, 'bold'),
                                  fg_color=PAINEL, hover=False,
                                  command=lambda n=nome: self.mostrar_aba(n))
            botao.pack(side='left', padx=(0, 4))
            aba = quadro(painel)
            self.abas[nome] = (aba, botao)
            criar(aba)
        self.mostrar_aba('Cadastrar item')

    def mostrar_aba(self, nome):
        self.app.fechar_seletor()
        for titulo, (aba, botao) in self.abas.items():
            aba.pack_forget()
            cor = AZUL if titulo == nome else PAINEL
            botao.configure(fg_color=cor, background_corner_colors=(FUNDO, FUNDO, cor, cor))
        self.abas[nome][0].pack(fill='both', expand=True)
        if nome == 'Gerenciar usuários':
            self.atualizar_usuarios()
        elif nome == 'Consultar registros':
            self.atualizar_registros()

    def cadastro_item(self, aba):
        form = quadro(aba, anchor='nw', padx=24, pady=12)
        form.grid_columnconfigure(0, minsize=115)
        form.grid_columnconfigure(1, weight=1)
        self.titulo_item = campo(form, 36, width=430)
        self.tipo_item = CampoSelecao(form, ['Livro', 'Revista', 'DVD'], self.mudar_tipo, altura=36)
        self.ano = campo(form, 36)
        self.numero_item = campo(form, 36)
        self.descricao = ctk.CTkTextbox(form, height=88, fg_color=CAMPO, border_width=1,
                                        border_color='#57585b', corner_radius=8, font=('Arial', 15))
        campos = [('Título:', self.titulo_item), ('Tipo:', self.tipo_item),
                  ('Ano:', self.ano), ('Edição:', self.numero_item)]
        for linha, (titulo, entrada) in enumerate(campos):
            legenda = rotulo(form, titulo, 16)
            legenda.grid(row=linha, column=0, sticky='w', padx=(0, 20), pady=4)
            entrada.grid(row=linha, column=1, sticky='ew', pady=4)
        self.rotulo_numero = legenda
        self.rotulo_descricao = rotulo(form, 'Autor:', 16)
        self.rotulo_descricao.grid(row=4, column=0, sticky='nw', padx=(0, 20), pady=(8, 4))
        self.descricao.grid(row=4, column=1, sticky='ew', pady=4)
        self.ajuda_item = rotulo(form, '', 13, SUAVE, height=30)
        self.ajuda_item.grid(row=5, column=1, sticky='ew', pady=(0, 4))
        self.botao(form, 'Cadastrar', self.salvar_item, largura=150).grid(row=6, column=1, sticky='e', pady=(8, 4))
        self.mudar_tipo('Livro')

    def mudar_tipo(self, tipo):
        textos = {'Livro': 'Informe o autor do livro.', 'Revista': 'Informe o número da edição.', 'DVD': 'Informe a duração em minutos. Descrição opcional.'}
        self.ajuda_item.configure(text=textos[tipo])
        self.descricao.delete('1.0', 'end')
        self.numero_item.delete(0, 'end')
        self.rotulo_numero.configure(text='Duração (min):' if tipo == 'DVD' else 'Edição:')
        self.rotulo_descricao.configure(text='Autor:' if tipo == 'Livro' else 'Descrição:')
        for componente in (self.rotulo_numero, self.numero_item):
            if tipo == 'Livro':
                componente.grid_remove()
            else:
                componente.grid()
        for componente in (self.rotulo_descricao, self.descricao):
            if tipo == 'Revista':
                componente.grid_remove()
            else:
                componente.grid()
        self.descricao.configure(height=64 if tipo == 'DVD' else 88)

    def salvar_item(self):
        try:
            tipo = self.tipo_item.get()
            codigo = self.sistema.gerar_codigo(tipo)
            titulo = self.titulo_item.get()
            ano = self.ano.get().strip()
            if not ano.isdecimal():
                raise ValueError('Informe o ano em números inteiros.')
            ano = int(ano)
            if tipo == 'Livro':
                item = Livro(codigo, titulo, ano, self.descricao.get('1.0', 'end').strip())
            else:
                numero = self.numero_item.get().strip()
                if not numero.isdecimal():
                    raise ValueError('Informe a edição em números inteiros.' if tipo == 'Revista' else 'Informe a duração em minutos, em números inteiros.')
                if tipo == 'Revista':
                    item = Revista(codigo, titulo, ano, int(numero))
                else:
                    item = DVD(codigo, titulo, ano, int(numero), self.descricao.get('1.0', 'end').strip())
            self.sistema.cadastrar_item(item)
            aviso(self.app, 'Cadastro', f'Item cadastrado! Código: {codigo}')
            limpar_campos(self.titulo_item, self.ano, self.numero_item)
            self.descricao.delete('1.0', 'end')
            self.atualizar_registros()
        except ValueError as erro:
            aviso(self.app, 'Cadastro', str(erro), erro=True)

    def cadastro_usuario(self, aba):
        form = quadro(aba, anchor='nw', padx=24, pady=12)
        self.nome = self.campo_rotulado(form, 'Nome completo', campo(form, 36, width=520))
        self.matricula = self.campo_rotulado(form, 'Matrícula', campo(form, 36))
        self.tipo_usuario = self.seletor_rotulado(form, 'Tipo de usuário:', ['Aluno', 'Professor'], None, (4, 16), altura=36)
        rotulo(form, 'Senha inicial gerada automaticamente pelo sistema.', cor=SUAVE).pack(anchor='w', pady=(0, 12))
        botoes = quadro(form, anchor='e')
        self.botao(botoes, 'Cancelar', self.limpar_usuario, CINZA, 115).pack(side='left', padx=6)
        self.botao(botoes, 'Cadastrar usuário', self.salvar_usuario, largura=175).pack(side='left')

    def limpar_usuario(self):
        limpar_campos(self.nome, self.matricula)
        self.tipo_usuario.set('Aluno')

    def salvar_usuario(self):
        try:
            senha = self.sistema.cadastrar_leitor(self.nome.get(), self.matricula.get(), self.tipo_usuario.get())
            aviso(self.app, 'Cadastro', 'Usuário cadastrado!\nSenha inicial: ' + senha + '\nEntregue ao usuário. Ela não será exibida novamente.')
            self.limpar_usuario()
            self.atualizar_registros()
        except ValueError as erro:
            aviso(self.app, 'Cadastro', str(erro), erro=True)

    def consulta(self, aba):
        self.busca_registro, self.tipo_registro = self.filtros(
            aba, 'Buscar registro', 'Buscar registro...', 'Tipo de registro',
            ['Todos', 'Item', 'Usuário', 'Empréstimo', 'Devolução'],
            self.atualizar_registros, compacto=True)
        self.registros = colocar(ctk.CTkScrollableFrame(aba, fg_color=CAMPO, border_width=1, border_color='#525252'), fill='both', expand=True, padx=16, pady=5)
        self.total_registros = colocar(rotulo(aba, '', 12), anchor='w', padx=10, pady=(4, 10))
        self.atualizar_registros()

    def atualizar_registros(self):
        limpar(self.registros)
        linha_tabela(self.registros, 0, ['Tipo', 'Descrição', 'Data', 'Status'], [1, 3, 1, 1], None)
        registros = self.sistema.listar_registros(self.busca_registro.get(), self.tipo_registro.get())
        cores = {'Ativo': VERDE, 'Concluído': '#80b4dc', 'Atrasado': VERMELHO, 'Excluído': VERMELHO}
        for linha, (tipo, descricao, momento, status) in enumerate(reversed(registros), start=1):
            dados = [tipo, descricao, momento.strftime('%d/%m/%Y %H:%M'), status]
            linha_tabela(self.registros, linha, dados, [120, 240, 120, 120], cores.get(status, SUAVE))
        if not registros:
            mensagem_vazia(self.registros, 'Nenhum registro encontrado.')
        self.total_registros.configure(text=f'{len(registros)} registros encontrados.')

    def gerenciar_usuarios(self, aba):
        form = self.form_gestao = quadro(aba)
        self.sem_usuarios = rotulo(aba, 'Nenhum usuário cadastrado', 16, '#777879', anchor='center')
        self.seletor_gestao = self.seletor_rotulado(form, 'Selecionar usuário', [], lambda v: self.preencher_usuario(), (3, 12), altura=36)
        self.editar_nome = self.campo_rotulado(form, 'Nome completo', campo(form, 36, width=520), (2, 6))
        self.editar_senha = self.campo_rotulado(form, 'Nova senha (opcional)', campo(form, 36, show='*'), (2, 10))
        botoes = quadro(form, fill='x')
        salvar = self.botao(botoes, 'Salvar alterações', lambda: self.gerenciar_conta('salvar'), largura=150)
        self.situacao_gestao = self.botao(botoes, 'Desativar', lambda: self.gerenciar_conta('situacao'), CINZA, 120)
        excluir = self.botao(botoes, 'Excluir conta', lambda: self.gerenciar_conta('excluir'), '#963e3e', 120)
        for botao in (salvar, self.situacao_gestao, excluir):
            botao.pack(side='left', fill='x', expand=True, padx=(0, 6))
        self.info_usuario = colocar(rotulo(form, '', 14, SUAVE), side='bottom', anchor='w', pady=(0, 6))
        self.atualizar_usuarios()

    def atualizar_usuarios(self, selecionar=None):
        leitores = {u.matricula: u for u in self.sistema.consultar_usuarios()}
        usuarios = {}
        for matricula, nome, _, _ in self.sistema.listar_usuarios():
            if matricula in leitores:
                usuario = leitores[matricula]
                usuarios[f'{matricula} - {nome} ({usuario.situacao})'] = usuario
        self.seletor_gestao.atualizar_objetos(usuarios, selecionado=selecionar)
        if not usuarios:
            limpar_campos(self.editar_nome, self.editar_senha)
            self.form_gestao.pack_forget()
            self.sem_usuarios.pack(fill='both', expand=True)
            return
        self.sem_usuarios.pack_forget()
        self.form_gestao.pack(anchor='nw', fill='y', padx=24, pady=12)
        self.preencher_usuario()

    def preencher_usuario(self):
        usuario = self.seletor_gestao.objeto()
        if usuario is None:
            return
        limpar_campos(self.editar_nome, self.editar_senha)
        self.editar_nome.insert(0, usuario.nome)
        pendentes = self.sistema.itens_pendentes(usuario)
        self.info_usuario.configure(text=f'{type(usuario).__name__}  |  {usuario.situacao}  |  {pendentes} empréstimo(s) pendente(s)')
        self.situacao_gestao.configure(text='Desativar' if usuario.situacao == 'Ativo' else 'Ativar')

    def gerenciar_conta(self, acao):
        try:
            usuario = self.seletor_gestao.objeto()
            if usuario is None and acao != 'salvar':
                return
            titulo = 'Gerenciar usuários'
            if acao == 'salvar':
                senha = self.editar_senha.get()
                self.sistema.alterar_usuario(usuario, self.editar_nome.get(), senha)
                texto = 'Alterações salvas.'
                if senha:
                    texto = 'Senha alterada. Use a nova senha ao entrar novamente.\nSaia pelo menu Sair, sem fechar o programa.'
                aviso(self.app, titulo, texto)
            elif acao == 'situacao':
                ativo = usuario.situacao != 'Ativo'
                verbo = 'ativar' if ativo else 'desativar'
                if not aviso(self.app, titulo, f'Deseja {verbo} a conta de {usuario.nome}?', confirmar=True):
                    return
                self.sistema.alterar_situacao(usuario, ativo)
            else:
                pendentes = self.sistema.itens_pendentes(usuario)
                texto = f'Excluir a conta de {usuario.nome}?\n{pendentes} item(ns) ainda emprestado(s). O acesso será removido; o histórico e as devoluções pendentes serão preservados.'
                if not aviso(self.app, 'Excluir conta', texto, confirmar=True):
                    return
                self.sistema.excluir_usuario(usuario, confirmado=True)
                self.atualizar_usuarios()
                aviso(self.app, titulo, 'Conta excluída. Registros preservados.')
                return
            self.atualizar_usuarios(usuario)
        except ValueError as erro:
            aviso(self.app, 'Gerenciar usuários', str(erro), erro=True)


TELAS = {'Login': TelaLogin, 'Acervo': TelaAcervo, 'Empréstimo': TelaEmprestimo,
         'Devolução': TelaDevolucao, 'Histórico': TelaHistorico,
         'Área do bibliotecário': TelaBibliotecario}
