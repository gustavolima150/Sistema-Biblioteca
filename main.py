from modelo import Biblioteca, Bibliotecario, Aluno, Professor, Livro, Revista, DVD


def criar_biblioteca(exemplo=True):
    sistema = Biblioteca()
    sistema.usuarios.append(Bibliotecario('Bibliotecário', 'B001', '1234'))
    if exemplo:
        sistema.usuarios.extend([
            Bibliotecario('Bibliotecário 2', 'B002', '1234'),
            Aluno('Aluno 1', 'A001', '1234'),
            Aluno('Aluno 2', 'A002', '1234'),
            Professor('Professor 1', 'P001', '1234'),
            Professor('Professor 2', 'P002', '1234')
        ])
        sistema.acervo.extend([
            Livro('L001', 'Dom Casmurro', 1899, 'Machado de Assis'),
            Livro('L002', '1984', 1949, 'George Orwell'),
            Livro('L003', 'O Pequeno Príncipe', 1943, 'Antoine de Saint-Exupéry'),
            Revista('R001', 'Ciência Hoje', 2024, 405),
            Revista('R002', 'Revista de tecnologia (exemplo)', 2025, 12),
            Revista('R003', 'Revista de história (exemplo)', 2025, 8),
            DVD('D001', 'Interestelar', 2014, 169),
            DVD('D002', 'Central do Brasil', 1998, 113),
            DVD('D003', 'O Menino e o Mundo', 2013, 80)
        ])
    return sistema


if __name__ == '__main__':
    from interface import App
    app = App(criar_biblioteca())
    app.mainloop()
