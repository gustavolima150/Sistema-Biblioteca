# Sistema de Gerenciamento de Biblioteca

Projeto acadêmico desenvolvido em Python para a disciplina de Programação Orientada a Objetos (POO), com interface gráfica em CustomTkinter.

## Funcionalidades

- Autenticação de alunos, professores e bibliotecários, com bloqueio após três tentativas incorretas.
- Consulta e pesquisa do acervo.
- Empréstimos, devoluções, cálculo de multas e histórico.
- Cadastro de livros, revistas, DVDs e usuários.
- Área administrativa para consulta de registros e gerenciamento de contas.
- Controle de permissões por perfil.

## Tecnologias

- Python 3
- CustomTkinter
- Pillow
- tkinter.messagebox
- abc, datetime e secrets (biblioteca padrão)

## Estrutura do projeto

| Arquivo | Responsabilidade |
| --- | --- |
| main.py | Inicializa o sistema e carrega os dados demonstrativos. |
| modelo.py | Classes, regras de negócio, autenticação e operações da biblioteca. |
| interface.py | Telas e componentes da interface gráfica. |
| teste_modelo.py | Testes automatizados das regras de negócio. |
| livro.png | Imagem usada na tela de login. |
| requirements.txt | Dependências externas. |

## Como executar

1. Instale Python 3.
2. Clone este repositório:
   ```bash
   git clone https://github.com/gustavolima150/Sistema-Biblioteca.git
   cd Sistema-Biblioteca
   ```
3. (Opcional) Crie e ative um ambiente virtual.
4. Instale as dependências:
   ```bash
   python -m pip install -r requirements.txt
   ```
5. Inicie a aplicação:
   ```bash
   python main.py
   ```

## Contas demonstrativas

As contas abaixo são criadas para demonstração, todas com senha inicial `1234`.

| Perfil | Matrículas |
| --- | --- |
| Bibliotecário | `B001`, `B002` |
| Aluno | `A001`, `A002` |
| Professor | `P001`, `P002` |

**Atenção:** são credenciais de demonstração para um projeto acadêmico. Não utilize este sistema para armazenar dados reais ou senhas pessoais.

## Testes

Execute:
```bash
python teste_modelo.py
```

Os testes verificam abstração, validações, buscas, polimorfismo, permissões, empréstimos, prazos, multas, devoluções, gerenciamento de usuários e inicialização.

## Regras principais

- Alunos podem manter até 2 empréstimos ativos.
- Professores podem manter até 5 empréstimos ativos e têm prazo dobrado.
- Prazos: livros 14 dias, revistas 7 dias e DVDs 3 dias.
- Multas diárias: livros R$ 1,00, revistas R$ 0,50 e DVDs R$ 2,00.
- Após três tentativas incorretas de login, o acesso fica bloqueado até reiniciar a aplicação.

## Persistência dos dados

Os dados são mantidos apenas em memória. Cadastros, alterações, empréstimos e registros são perdidos ao fechar o programa. Não há banco de dados.

## Documentação

O relatório final do projeto descreve o diagrama de classes, os quatro pilares da POO, as telas, os testes, o diário das etapas e o uso de inteligência artificial. O arquivo editável e a versão PDF estão na pasta `documentacao/`.

## Autoria

Projeto desenvolvido por **Gustavo Lima da Silva** e **Paulo Gabryel de Araújo Alves**, no Curso Técnico em Desenvolvimento de Sistemas — 2026.
