from abc import ABC, abstractmethod
from datetime import date, datetime, timedelta
from secrets import randbelow


class ItemAcervo(ABC):
    def __init__(self, codigo, titulo, ano):
        if not str(codigo).strip():
            raise ValueError('Informe o código do item.')
        if not isinstance(ano, int) or ano < 1 or ano > date.today().year:
            raise ValueError('Ano inválido.')
        self.codigo = str(codigo).strip()
        self.titulo = titulo
        self.ano = ano
        self.disponivel = True

    @property
    def titulo(self):
        return self.__titulo

    @titulo.setter
    def titulo(self, titulo):
        if not isinstance(titulo, str) or not titulo.strip():
            raise ValueError('Informe o título.')
        self.__titulo = titulo.strip()

    @property
    def disponivel(self):
        return self.__disponivel

    @disponivel.setter
    def disponivel(self, disponivel):
        if not isinstance(disponivel, bool):
            raise ValueError('Disponibilidade inválida.')
        self.__disponivel = disponivel

    @abstractmethod
    def prazo_emprestimo(self):
        pass

    @abstractmethod
    def multa_por_dia(self):
        pass


class Livro(ItemAcervo):
    def __init__(self, codigo, titulo, ano, autor):
        super().__init__(codigo, titulo, ano)
        if not autor.strip():
            raise ValueError('Informe o autor.')
        self.autor = autor.strip()

    def prazo_emprestimo(self):
        return 14

    def multa_por_dia(self):
        return 1.0


class Revista(ItemAcervo):
    def __init__(self, codigo, titulo, ano, edicao):
        super().__init__(codigo, titulo, ano)
        if not isinstance(edicao, int) or edicao <= 0:
            raise ValueError('A edição deve ser um número positivo.')
        self.edicao = edicao

    def prazo_emprestimo(self):
        return 7

    def multa_por_dia(self):
        return 0.5


class DVD(ItemAcervo):
    def __init__(self, codigo, titulo, ano, duracao, descricao=''):
        super().__init__(codigo, titulo, ano)
        if not isinstance(duracao, int) or duracao <= 0:
            raise ValueError('A duração deve ser positiva.')
        self.duracao = duracao
        self.descricao = descricao.strip()

    def prazo_emprestimo(self):
        return 3

    def multa_por_dia(self):
        return 2.0


class Usuario(ABC):
    perfil = 'Usuário'

    def __init__(self, nome, matricula, senha):
        if not nome.strip() or not str(matricula).strip() or not senha.strip():
            raise ValueError('Preencha nome, matrícula e senha.')
        self.nome = nome.strip()
        self.matricula = str(matricula).strip()
        self.__senha = senha.strip()
        self.situacao = 'Ativo'

    def autenticar(self, senha):
        return self.situacao == 'Ativo' and isinstance(senha, str) and self.__senha == senha.strip()

    def alterar_senha(self, senha):
        if not isinstance(senha, str) or not senha.strip():
            raise ValueError('Informe uma nova senha válida.')
        if self.situacao == 'Excluído':
            raise ValueError('Conta excluída.')
        self.__senha = senha.strip()

    def excluir(self):
        self.situacao = 'Excluído'
        self.__senha = None

    @abstractmethod
    def limite_itens(self):
        pass

    def fator_prazo(self):
        return 1


class Aluno(Usuario):
    def __init__(self, nome, matricula, senha):
        super().__init__(nome, matricula, senha)

    def limite_itens(self):
        return 2


class Professor(Usuario):
    def __init__(self, nome, matricula, senha):
        super().__init__(nome, matricula, senha)

    def limite_itens(self):
        return 5

    def fator_prazo(self):
        return 2


class Bibliotecario(Usuario):
    perfil = 'Bibliotecário'

    def limite_itens(self):
        return 0


class Emprestimo:
    def __init__(self, item, usuario, data_emprestimo):
        if type(data_emprestimo) is not date:
            raise ValueError('Data de empréstimo inválida.')
        self.item = item
        self.usuario = usuario
        self.nome_usuario = usuario.nome
        self.data_emprestimo = data_emprestimo
        dias = item.prazo_emprestimo() * usuario.fator_prazo()
        self.data_prevista = data_emprestimo + timedelta(days=dias)
        self.data_devolucao = None
        self.multa = 0.0

    def calcular_multa(self, data_devolucao):
        if type(data_devolucao) is not date:
            raise ValueError('Data de devolução inválida.')
        if data_devolucao < self.data_emprestimo:
            raise ValueError('A devolução não pode ocorrer antes do empréstimo.')
        atraso = (data_devolucao - self.data_prevista).days
        if atraso <= 0:
            return 0.0
        return atraso * self.item.multa_por_dia()


    def status(self):
        if self.data_devolucao is not None:
            return 'Concluído'
        if date.today() > self.data_prevista:
            return 'Atrasado'
        return 'Em andamento'


class Biblioteca:
    def __init__(self, acervo=None, usuarios=None):
        self.acervo = [] if acervo is None else list(acervo)
        self.usuarios = [] if usuarios is None else list(usuarios)
        self.emprestimos = []
        self.usuario_logado = None
        self.tentativas = 0
        self.bloqueado = False
        self.registros = []
        for item in self.acervo:
            self.registrar('Item', 'Item cadastrado: ' + item.titulo, item)
        for usuario in self.usuarios:
            self.registrar('Usuário', 'Usuário cadastrado: ' + usuario.nome, usuario)

    def login(self, matricula, senha):
        if self.bloqueado:
            raise ValueError('Login bloqueado. Reinicie o sistema.')
        for usuario in self.usuarios:
            if usuario.matricula == matricula.strip() and usuario.autenticar(senha):
                self.usuario_logado = usuario
                self.tentativas = 0
                return usuario
        self.usuario_logado = None
        self.tentativas += 1
        if self.tentativas == 3:
            self.bloqueado = True
            raise ValueError('Login bloqueado após 3 tentativas.')
        raise ValueError(f'Matrícula ou senha incorreta. Restam {3 - self.tentativas} tentativa(s).')

    def logout(self):
        self.usuario_logado = None

    def verificar_acesso(self, perfil):
        if (self.usuario_logado is None or self.usuario_logado.perfil != perfil
                or self.usuario_logado.situacao != 'Ativo'):
            raise ValueError('Acesso não permitido.')

    def cadastrar_item(self, item):
        self.verificar_acesso('Bibliotecário')
        for cadastrado in self.acervo:
            if cadastrado.codigo == item.codigo:
                raise ValueError('Código já cadastrado.')
        self.acervo.append(item)
        self.registrar('Item', 'Item cadastrado: ' + item.titulo, item)

    def cadastrar_usuario(self, usuario):
        self.verificar_acesso('Bibliotecário')
        for cadastrado in self.usuarios:
            if cadastrado.matricula == usuario.matricula:
                raise ValueError('Matrícula já cadastrada.')
        self.usuarios.append(usuario)
        self.registrar('Usuário', 'Usuário cadastrado: ' + usuario.nome, usuario)

    def buscar_itens(self, titulo=''):
        resultado = []
        for item in self.acervo:
            if titulo.strip().lower() in item.titulo.lower():
                resultado.append(item)
        return resultado

    def listar_acervo(self, titulo=''):
        linhas = []
        for item in self.buscar_itens(titulo):
            situacao = 'Disponível' if item.disponivel else 'Emprestado'
            linhas.append((item.codigo, item.titulo, type(item).__name__, item.ano,
                           situacao, item.prazo_emprestimo(), item.multa_por_dia()))
        return linhas

    def listar_usuarios(self):
        self.verificar_acesso('Bibliotecário')
        linhas = []
        for usuario in self.usuarios:
            if usuario.situacao != 'Excluído':
                linhas.append((usuario.matricula, usuario.nome, type(usuario).__name__,
                               usuario.limite_itens()))
        return linhas

    def consultar_usuarios(self):
        self.verificar_acesso('Bibliotecário')
        return [u for u in self.usuarios if u.perfil == 'Usuário' and u.situacao != 'Excluído']

    def verificar_usuario(self, usuario):
        self.verificar_acesso('Bibliotecário')
        if usuario not in self.usuarios or usuario.situacao == 'Excluído':
            raise ValueError('Usuário não encontrado.')
        if usuario.perfil != 'Usuário':
            raise ValueError('Contas de bibliotecários não podem ser gerenciadas.')

    def alterar_usuario(self, usuario, nome, senha=''):
        self.verificar_usuario(usuario)
        if not isinstance(nome, str) or not nome.strip():
            raise ValueError('Informe o nome do usuário.')
        if not isinstance(senha, str) or (senha and not senha.strip()):
            raise ValueError('Informe uma nova senha válida.')
        if senha:
            usuario.alterar_senha(senha)
        usuario.nome = nome.strip()
        self.registrar('Usuário', 'Usuário atualizado: ' + usuario.nome, usuario)

    def alterar_situacao(self, usuario, ativo):
        self.verificar_usuario(usuario)
        if not isinstance(ativo, bool):
            raise ValueError('Situação inválida.')
        situacao = 'Ativo' if ativo else 'Inativo'
        if usuario.situacao != situacao:
            usuario.situacao = situacao
            self.registrar('Usuário', f'Usuário {situacao.lower()}: {usuario.nome}', usuario)

    def itens_pendentes(self, usuario):
        self.verificar_usuario(usuario)
        return len([e for e in self.emprestimos if e.usuario == usuario and e.data_devolucao is None])

    def excluir_usuario(self, usuario, confirmado=False):
        self.verificar_usuario(usuario)
        pendentes = self.itens_pendentes(usuario)
        if pendentes and not confirmado:
            raise ValueError(f'Conta com {pendentes} item(ns) emprestado(s). Confirme a exclusão.')
        usuario.excluir()
        self.registrar('Usuário', 'Usuário excluído: ' + usuario.nome, usuario)

    def buscar_item(self, codigo):
        for item in self.acervo:
            if item.codigo == codigo:
                return item
        raise ValueError('Item não encontrado.')

    def usuario_emprestimo(self, usuario=None):
        if self.usuario_logado is None or self.usuario_logado.situacao != 'Ativo':
            raise ValueError('Faça login primeiro.')
        if self.usuario_logado.perfil == 'Bibliotecário':
            if usuario not in self.usuarios or usuario.perfil != 'Usuário':
                raise ValueError('Selecione um aluno ou professor.')
            return usuario
        if usuario is not None and usuario != self.usuario_logado:
            raise ValueError('Acesso não permitido.')
        return self.usuario_logado

    def emprestimos_ativos(self, usuario=None):
        usuario = self.usuario_emprestimo(usuario)
        ativos = []
        for emprestimo in self.emprestimos:
            if emprestimo.usuario == usuario and emprestimo.data_devolucao is None:
                ativos.append(emprestimo)
        return ativos

    def emprestar(self, codigo, data_emprestimo=None, usuario=None):
        usuario = self.usuario_emprestimo(usuario)
        if usuario.situacao != 'Ativo':
            raise ValueError('O usuário não está ativo.')
        item = self.buscar_item(codigo)
        if not item.disponivel:
            raise ValueError('O item já está emprestado.')
        if len(self.emprestimos_ativos(usuario)) >= usuario.limite_itens():
            raise ValueError('Limite de empréstimos atingido.')
        if data_emprestimo is None:
            data_emprestimo = date.today()
        if type(data_emprestimo) is not date or data_emprestimo > date.today():
            raise ValueError('Data de empréstimo inválida.')
        emprestimo = Emprestimo(item, usuario, data_emprestimo)
        self.emprestimos.append(emprestimo)
        item.disponivel = False
        self.registrar('Empréstimo', f'Empréstimo: {item.titulo} - {usuario.nome}', emprestimo)
        return emprestimo

    def devolver(self, emprestimo, data_devolucao=None, usuario=None):
        if emprestimo not in self.emprestimos_ativos(usuario):
            raise ValueError('Empréstimo não encontrado ou já devolvido.')
        if self.usuario_logado.perfil != 'Bibliotecário' and data_devolucao is not None:
            raise ValueError('Somente o bibliotecário pode definir a data de devolução.')
        if data_devolucao is None:
            data_devolucao = date.today()
        multa = emprestimo.calcular_multa(data_devolucao)
        emprestimo.multa = multa
        emprestimo.data_devolucao = data_devolucao
        emprestimo.item.disponivel = True
        self.registrar('Devolução', f'Devolução: {emprestimo.item.titulo} - {emprestimo.nome_usuario}', emprestimo)
        return multa

    def historico(self):
        if self.usuario_logado is None or self.usuario_logado.situacao != 'Ativo':
            raise ValueError('Faça login primeiro.')
        resultado = []
        for emprestimo in self.emprestimos:
            if self.usuario_logado.perfil == 'Bibliotecário' or emprestimo.usuario == self.usuario_logado:
                resultado.append(emprestimo)
        return resultado

    def gerar_codigo(self, tipo):
        self.verificar_acesso('Bibliotecário')
        numero = 1
        codigos = []
        for item in self.acervo:
            codigos.append(item.codigo)
        while f'{tipo[0]}{numero:03d}' in codigos:
            numero += 1
        return f'{tipo[0]}{numero:03d}'

    def cadastrar_leitor(self, nome, matricula, tipo):
        self.verificar_acesso('Bibliotecário')
        senha = str(100000 + randbelow(900000))
        if tipo == 'Aluno':
            usuario = Aluno(nome, matricula, senha)
        elif tipo == 'Professor':
            usuario = Professor(nome, matricula, senha)
        else:
            raise ValueError('Tipo de usuário inválido.')
        self.cadastrar_usuario(usuario)
        return senha

    def registrar(self, tipo, descricao, objeto):
        self.registros.append((tipo, descricao, datetime.now(), objeto))

    def listar_registros(self, busca='', tipo='Todos'):
        self.verificar_acesso('Bibliotecário')
        resultado = []
        for categoria, descricao, momento, objeto in self.registros:
            if tipo != 'Todos' and tipo != categoria:
                continue
            if busca.lower().strip() not in descricao.lower():
                continue
            status = 'Ativo'
            if categoria in ('Empréstimo', 'Devolução'):
                status = objeto.status()
            elif categoria == 'Usuário':
                status = objeto.situacao
            resultado.append((categoria, descricao, momento, status))
        return resultado
