from datetime import datetime, time
from src.model.database import read_table, insert_row


def dados_existentes(tabela):
    return read_table(tabela).empty


def inserir():
    tabelas_iniciais = ['status', 'setores', 'perfis']

    for tabela in tabelas_iniciais:
        if dados_existentes(tabela):
            insert_row(tabela, {
                'descricao': 'STI' if tabela == 'setores' else 'Dev - Módulo Frotas',
            })

            print(f'Inserção realizada na tabela {tabela}!')

    # somen
    if dados_existentes('solicitacoes') and not dados_existentes('usuarios'):
        df_usuarios = read_table('usuarios')
        df_status = read_table(tabelas_iniciais[0])

        usuario_id = int(df_usuarios.iloc[0]['id'])
        status_id = int(df_status.iloc[0]['id'])

        insert_row(table_name='solicitacoes', data={
            'usuario_id': usuario_id,
            'setor_lotacao': 'Dev - Módulo Frotas',
            'hora_ida': datetime.now(),
            'data_ida': datetime.now(),
            'data_volta': datetime.now(),
            'hora_volta': datetime.now(),
            'destino': 'Viagens Módulo Frotas',
            'motivo': 'Usada como base para todos os cadastros do módulo frotas.',
            'passageiros': 1,
            'status_id': status_id
        })

        print(f'Inserção realizada na tabela solicitacoes!')


if __name__ == '__main__':
    inserir()
