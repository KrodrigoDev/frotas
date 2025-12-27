from src.model.database import insert_row
from datetime import datetime


def insert_viagem(itinerario: str, data_partida: datetime,
                   veiculo_id: int, motorista_id: int, solicitacao_id: int):
    data = {
        'solicitacao_id': solicitacao_id,
        'itinerario': itinerario,
        'data_partida': data_partida,
        'quilometragem_prevista': 10,
        'quilometragem_ida': 10,
        'quilometragem_volta': 10,
        'concluida': False,
        'veiculo_id': veiculo_id,
        'motorista_id': motorista_id
    }
    return insert_row('viagens', data)


def insert_trecho(viagem_id: int, descricao: str, ordem: int, km_previstos: float, rotas: str):
    data = {
        'viagem_id': viagem_id,
        'descricao': descricao,
        'ordem': ordem,
        'km_previstos': km_previstos,
        'rotas': rotas
    }
    return insert_row('trechos', data)