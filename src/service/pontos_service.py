import requests


def gerarponto(origemlat, origemlon, destinolat, destinolon):
    # Monta a URL da API OSRM
    url = f'https://router.project-osrm.org/route/v1/driving/{origemlon},{origemlat};{destinolon},{destinolat}?overview=full&geometries=geojson'

    # Faz a requisição
    response = requests.get(url)

    # Verifica se a requisição foi bem-sucedida
    if response.status_code != 200:
        raise Exception(f"Erro ao obter rota: {response.status_code} - {response.text}")

    data = response.json()

    # Extrai informações da rota
    rota = data['routes'][0]
    coordenadas = rota['geometry']['coordinates']
    distanciaKm = round(rota['distance'] / 1000, 2)

    # Cria DataFrame com os pontos
    pontos = []

    tamanho_prercuso = len(coordenadas)
    for index, (lon, lat) in enumerate(coordenadas):
        if index == 0:
            tipo = "PARTIDA"
        elif index == tamanho_prercuso - 1:
            tipo = "CHEGADA"
        else:
            tipo = "PERCURSO"
        pontos.append({
            'latitude': lat,
            'longitude': lon,
            'ordem': index + 1,
            'tipo': tipo
        })


    return pontos, distanciaKm
