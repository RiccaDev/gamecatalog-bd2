def combinar_relatorio(jogos, medias):
    por_jogo = {item['_id']: item for item in medias}
    resultado = []
    for jogo in jogos:
        avaliacao = por_jogo.get(jogo['id'])
        resultado.append({
            **jogo,
            'media': round(avaliacao['media'], 2) if avaliacao else None,
            'total_avaliacoes': avaliacao['total'] if avaliacao else 0
        })
    return resultado
