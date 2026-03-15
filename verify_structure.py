import os

APP_FILE = 'app.py'
TEMPLATE_PATH = os.path.join('templates', 'index.html')

required_checks = [
    ('render_template', 'app.py não importa ou usa render_template'),
    ('APP_USER', 'app.py não define autenticação básica (APP_USER)'),
    ('@app.route("/api/users"', 'app.py não define rotas REST /api/users'),
    ('SQLALCHEMY_DATABASE_URI', 'app.py não configura a URL do banco de dados'),
]


def main():
    problems = []

    # check template exists
    if not os.path.exists(TEMPLATE_PATH):
        problems.append(f"arquivo de template ausente: {TEMPLATE_PATH}")

    # read current app.py
    if os.path.exists(APP_FILE):
        text = open(APP_FILE, 'r', encoding='utf-8').read()
        for keyword, message in required_checks:
            if keyword not in text:
                problems.append(message)
    else:
        problems.append('app.py não encontrado')

    if problems:
        print('Problemas detectados:')
        for p in problems:
            print('  -', p)
    else:
        print('Estrutura do projeto está OK! templates e app.py em ordem.')


if __name__ == '__main__':
    main()
