from datetime import date, timedelta
from modelo import ItemAcervo, Livro, Revista, DVD, Usuario, Aluno, Professor, Bibliotecario, Biblioteca


def esperar_erro(acao, tipo=ValueError):
    try:
        acao()
    except tipo:
        return
    raise AssertionError('A operação deveria ter sido recusada.')


def testar_modelo():
    hoje = date.today()
    livro = Livro('L1', 'Dom Casmurro', 1899, 'Machado de Assis')
    revista = Revista('R1', 'Ciência Hoje', 2024, 1)
    dvd = DVD('D1', 'Central do Brasil', 1998, 113)
    livro2 = Livro('L2', 'O Cortiço', 1890, 'Aluísio Azevedo')
    livro3 = Livro('L3', 'Memórias Póstumas', 1881, 'Machado de Assis')
    dvd2 = DVD('D2', 'O Menino e o Mundo', 2013, 80)
    aluno = Aluno('Aluno', 'A1', '1234')
    professor = Professor('Professor', 'P1', '1234')
    bibliotecario = Bibliotecario('Bibliotecário', 'B1', '1234')
    sistema = Biblioteca([livro, revista, dvd, livro2, livro3, dvd2], [aluno, professor, bibliotecario])

    esperar_erro(lambda: ItemAcervo('X', 'Teste', 2024), TypeError)
    esperar_erro(lambda: Usuario('Teste', 'X', '1234'), TypeError)
    esperar_erro(lambda: setattr(livro, 'titulo', ''))
    esperar_erro(lambda: setattr(livro, 'disponivel', 'sim'))
    esperar_erro(lambda: Revista('X', 'Teste', 2024, 0))
    esperar_erro(lambda: DVD('X', 'Teste', 2024, -1))
    assert livro.disponivel
    print('OK - Abstração e validações')

    linhas = sistema.listar_acervo()
    assert [linha[5] for linha in linhas[:3]] == [14, 7, 3]
    assert [linha[6] for linha in linhas[:3]] == [1.0, 0.5, 2.0]
    assert sistema.buscar_itens('casmurro') == [livro]
    assert sistema.buscar_itens('inexistente') == []
    print('OK - Busca e polimorfismo do acervo')

    esperar_erro(lambda: sistema.emprestar('L1'))
    esperar_erro(lambda: sistema.login('A1', 'errada'))
    assert sistema.login('A1', '1234') == aluno
    assert sistema.tentativas == 0
    esperar_erro(lambda: sistema.cadastrar_item(livro))
    esperar_erro(sistema.listar_usuarios)
    primeiro = sistema.emprestar('L1', hoje - timedelta(days=17))
    segundo = sistema.emprestar('R1', hoje)
    assert primeiro.data_prevista == hoje - timedelta(days=3)
    assert segundo.data_prevista == hoje + timedelta(days=7)
    assert not livro.disponivel
    esperar_erro(lambda: sistema.emprestar('L1'))
    esperar_erro(lambda: sistema.emprestar('D1'))
    print('OK - Login, permissões, disponibilidade e limite do aluno')

    assert primeiro.calcular_multa(primeiro.data_prevista) == 0
    assert primeiro.calcular_multa(primeiro.data_prevista - timedelta(days=1)) == 0
    assert primeiro.calcular_multa(primeiro.data_prevista + timedelta(days=3)) == 3
    assert segundo.calcular_multa(segundo.data_prevista + timedelta(days=3)) == 1.5
    esperar_erro(lambda: sistema.devolver(primeiro, hoje - timedelta(days=1)))
    assert not livro.disponivel
    esperar_erro(lambda: sistema.devolver(primeiro, primeiro.data_prevista + timedelta(days=4)))
    assert sistema.devolver(primeiro) == 3
    assert primeiro.data_devolucao == hoje
    assert livro.disponivel and primeiro.multa == 3
    esperar_erro(lambda: sistema.devolver(primeiro, hoje))
    sistema.logout()
    print('OK - Multas, datas e devoluções')

    sistema.login('P1', '1234')
    esperar_erro(lambda: sistema.devolver(segundo, hoje))
    esperar_erro(lambda: sistema.emprestar('R1'))
    emprestimo_dvd = sistema.emprestar('D1', hoje)
    assert emprestimo_dvd.data_prevista == hoje + timedelta(days=6)
    assert emprestimo_dvd.calcular_multa(emprestimo_dvd.data_prevista + timedelta(days=2)) == 4
    assert sistema.emprestar('L1', hoje).data_prevista == hoje + timedelta(days=28)
    sistema.emprestar('L2', hoje)
    sistema.emprestar('L3', hoje)
    sistema.emprestar('D2', hoje)
    esperar_erro(lambda: sistema.emprestar('R1'))
    assert len(sistema.emprestimos_ativos()) == 5
    sistema.logout()
    sistema.login('A1', '1234')
    sistema.devolver(segundo)
    sistema.logout()
    sistema.login('P1', '1234')
    esperar_erro(lambda: sistema.emprestar('R1'))
    sistema.devolver(emprestimo_dvd)
    assert sistema.emprestar('R1', hoje).data_prevista == hoje + timedelta(days=14)
    sistema.logout()
    print('OK - Limite e prazos do professor; empréstimos separados por usuário')

    sistema.login('B1', '1234')
    assert [linha[3] for linha in sistema.listar_usuarios()] == [2, 5, 0]
    novo = Livro('L4', 'Livro novo', 2024, 'Autor')
    sistema.cadastrar_item(novo)
    sistema.cadastrar_usuario(Aluno('Novo aluno', 'A2', '5678'))
    esperar_erro(lambda: sistema.cadastrar_item(novo))
    esperar_erro(lambda: sistema.cadastrar_usuario(aluno))
    esperar_erro(lambda: sistema.emprestar('L4'))
    assert sistema.gerar_codigo('Livro') == 'L001'
    senha = sistema.cadastrar_leitor('Novo professor', 'P2', 'Professor')
    assert len(senha) == 6
    registro = sistema.listar_registros('Novo professor', 'Usuário')
    assert len(registro) == 1 and senha not in registro[0][1]
    emprestimo_admin = sistema.emprestar('L4', hoje, usuario=aluno)
    assert emprestimo_admin.usuario == aluno
    assert emprestimo_admin in sistema.historico()
    assert sistema.devolver(emprestimo_admin, hoje, usuario=aluno) == 0
    assert sistema.listar_registros('Livro novo', 'Empréstimo')[0][3] == 'Concluído'
    sistema.logout()
    assert sistema.login('P2', senha).nome == 'Novo professor'
    assert sistema.historico() == []
    esperar_erro(sistema.listar_registros)
    esperar_erro(lambda: sistema.emprestimos_ativos(aluno))
    sistema.logout()
    assert sistema.login('A2', '5678').nome == 'Novo aluno'
    assert sistema.buscar_item('L4') == novo
    sistema.logout()
    print('OK - Cadastros, duplicidades e polimorfismo dos usuários')

    for i in range(3):
        esperar_erro(lambda: sistema.login('A1', 'errada'))
    assert sistema.bloqueado
    esperar_erro(lambda: sistema.login('A1', '1234'))
    print('OK - Bloqueio após três tentativas')



def testar_gerenciamento():
    hoje = date.today()
    admin = Bibliotecario('Bibliotecário', 'B1', '1234')
    aluno = Aluno('Aluno', 'A1', '1234')
    professor = Professor('Professor', 'P1', '1234')
    dvd = DVD('D1', 'Filme', 2024, 90, 'Descrição do filme')
    livro = Livro('L1', 'Livro', 2024, 'Autor')
    revista = Revista('R1', 'Revista', 2024, 1)
    outro_admin = Bibliotecario('Outro bibliotecário', 'B2', '1234')
    sistema = Biblioteca([dvd, livro, revista], [admin, aluno, professor, outro_admin])
    assert dvd.duracao == 90 and dvd.descricao == 'Descrição do filme'
    esperar_erro(lambda: DVD('D2', 'Filme', 2024, 0))
    esperar_erro(lambda: DVD('D2', 'Filme', 2024, '90'))
    sistema.login('A1', '1234')
    esperar_erro(sistema.consultar_usuarios)
    esperar_erro(lambda: sistema.alterar_usuario(professor, 'Outro nome', 'nova'))
    esperar_erro(lambda: sistema.alterar_situacao(professor, False))
    esperar_erro(lambda: sistema.excluir_usuario(professor, True))
    esperar_erro(lambda: sistema.emprestar('D1', hoje + timedelta(days=1)))
    emprestimo = sistema.emprestar('D1', hoje - timedelta(days=5))
    assert emprestimo.calcular_multa(hoje) == 4
    esperar_erro(lambda: sistema.devolver(emprestimo, hoje))
    assert sistema.devolver(emprestimo) == 4
    assert emprestimo.data_devolucao == hoje and dvd.disponivel
    pendente = sistema.emprestar('L1', hoje - timedelta(days=16))
    sistema.logout()
    sistema.login('P1', '1234')
    outro = sistema.emprestar('R1')
    esperar_erro(lambda: sistema.devolver(pendente))
    esperar_erro(lambda: sistema.devolver(outro, hoje))
    assert sistema.devolver(outro) == 0
    sistema.logout()
    sistema.login('B1', '1234')
    assert sistema.consultar_usuarios() == [aluno, professor]
    for bibliotecario in (admin, outro_admin):
        esperar_erro(lambda: sistema.alterar_usuario(bibliotecario, 'Outro nome', 'nova'))
        esperar_erro(lambda: sistema.alterar_situacao(bibliotecario, False))
        esperar_erro(lambda: sistema.excluir_usuario(bibliotecario, True))
        assert bibliotecario.autenticar('1234')
    vazio = Biblioteca([], [admin, outro_admin])
    vazio.login('B1', '1234')
    assert vazio.consultar_usuarios() == []
    esperar_erro(lambda: sistema.alterar_usuario(aluno, '', 'nova'))
    esperar_erro(lambda: sistema.alterar_usuario(aluno, 'Novo nome', '  '))
    assert aluno.nome == 'Aluno' and aluno.autenticar('1234')
    sistema.alterar_usuario(aluno, 'Novo nome', 'nova123')
    assert aluno.nome == 'Novo nome' and aluno.autenticar('nova123') and not aluno.autenticar('1234')
    assert pendente.nome_usuario == 'Aluno'
    assert all('nova123' not in r[1] for r in sistema.listar_registros())
    sistema.alterar_situacao(aluno, False)
    assert aluno.situacao == 'Inativo' and not aluno.autenticar('nova123')
    esperar_erro(lambda: sistema.emprestar('D1', usuario=aluno))
    sistema.logout()
    esperar_erro(lambda: sistema.login('A1', 'nova123'))
    sistema.login('B1', '1234')
    sistema.alterar_situacao(aluno, True)
    sistema.logout()
    assert sistema.login('A1', 'nova123') == aluno
    sistema.logout()
    sistema.login('B1', '1234')
    assert sistema.itens_pendentes(aluno) == 1
    esperar_erro(lambda: sistema.excluir_usuario(aluno))
    assert aluno.situacao == 'Ativo' and not livro.disponivel
    sistema.excluir_usuario(aluno, confirmado=True)
    assert aluno.situacao == 'Excluído' and not aluno.autenticar('nova123')
    assert aluno not in sistema.consultar_usuarios()
    assert pendente in sistema.historico() and not livro.disponivel
    assert sistema.emprestimos_ativos(aluno) == [pendente]
    esperar_erro(lambda: sistema.alterar_situacao(aluno, True))
    esperar_erro(lambda: sistema.alterar_usuario(aluno, 'Outro', 'nova'))
    esperar_erro(lambda: sistema.emprestar('D1', usuario=aluno))
    esperar_erro(lambda: sistema.cadastrar_usuario(Aluno('Outro', 'A1', '1234')))
    esperar_erro(lambda: sistema.devolver(pendente, '31/02/2026', usuario=aluno))
    esperar_erro(lambda: sistema.devolver(pendente, pendente.data_emprestimo - timedelta(days=1), usuario=aluno))
    assert not livro.disponivel and pendente.data_devolucao is None
    assert sistema.devolver(pendente, hoje + timedelta(days=3), usuario=aluno) == 5
    assert livro.disponivel and pendente.multa == 5
    assert sistema.listar_registros('Usuário excluído', 'Usuário')[0][3] == 'Excluído'
    sistema.excluir_usuario(professor, confirmado=True)
    assert professor not in sistema.consultar_usuarios() and outro in sistema.historico()
    sistema.logout()
    esperar_erro(lambda: sistema.login('A1', 'nova123'))
    print('OK - DVD, datas automáticas, permissões, multas e gerenciamento de contas')


def testar_inicializacao():
    from main import criar_biblioteca
    sistema = criar_biblioteca()
    for classe in (Aluno, Professor, Bibliotecario):
        assert sum(isinstance(u, classe) for u in sistema.usuarios) == 2
    for classe in (Livro, Revista, DVD):
        assert sum(isinstance(i, classe) for i in sistema.acervo) == 3
    assert len(sistema.usuarios) == 6 and len(sistema.acervo) == 9
    assert all(i.disponivel for i in sistema.acervo)
    assert not sistema.emprestimos and not sistema.registros
    for matricula in ('A001', 'A002', 'P001', 'P002', 'B001', 'B002'):
        assert sistema.login(matricula, '1234').matricula == matricula
        sistema.logout()
    sistema.login('A001', '1234')
    emprestimo = sistema.emprestar('L001')
    assert sistema.devolver(emprestimo) == 0
    novo = criar_biblioteca()
    assert len(novo.usuarios) == 6 and len(novo.acervo) == 9
    assert not novo.emprestimos and not novo.registros
    vazio = criar_biblioteca(False)
    assert len(vazio.usuarios) == 1 and not vazio.acervo and not vazio.registros
    vazio.login('B001', '1234')
    vazio.cadastrar_item(Livro('L001', 'Livro teste', 2020, 'Autor teste'))
    senha = vazio.cadastrar_leitor('Leitor teste', 'A001', 'Aluno')
    vazio.logout()
    vazio.login('A001', senha)
    assert vazio.devolver(vazio.emprestar('L001')) == 0
    print('OK - Inicialização com seis usuários, nove itens e cadastros em memória')


def testar_alteracao_senha():
    sistema = Biblioteca([], [Bibliotecario('Admin', 'B1', '1234')])
    for tipo, matricula in [('Aluno', 'A1'), ('Professor', 'P1')]:
        sistema.login('B1', '1234')
        inicial = sistema.cadastrar_leitor(tipo, matricula, tipo)
        usuario = sistema.consultar_usuarios()[-1]
        nova = inicial + 'abc'
        sistema.alterar_usuario(usuario, tipo, '  ' + nova + '  ')
        sistema.logout()
        esperar_erro(lambda: sistema.login(matricula, inicial))
        assert sistema.login(matricula, nova) is usuario
        sistema.logout()
        assert sistema.login(matricula, ' ' + nova + ' ') is usuario
        sistema.logout()
        sistema.login('B1', '1234')
        sistema.alterar_usuario(usuario, tipo + ' atualizado', '')
        esperar_erro(lambda: sistema.alterar_usuario(usuario, tipo, '   '))
        sistema.logout()
        assert sistema.login(matricula, nova) is usuario
        sistema.logout()
    print('OK - Alteração de senha, senha anterior recusada e novo login dos dois perfis')


if __name__ == '__main__':
    testar_modelo()
    testar_gerenciamento()
    testar_inicializacao()
    testar_alteracao_senha()
    print('Todos os testes passaram.')
