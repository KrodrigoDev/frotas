import pandas as pd
from src.model.database import get_engine

def read_table_motorista() -> pd.DataFrame:
    query = '''
    select u.nome, u.cpf, m.* from motoristas 
    m join usuarios u on m.usuario_id = u.id;
    '''
    engine = get_engine()

    return pd.read_sql(query, engine)
