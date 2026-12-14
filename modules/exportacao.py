from io import BytesIO
import pandas as pd
from modules.analytics import indicadores


def exportar_csv(df):
    return df.to_csv(index=False, sep=';').encode('utf-8-sig')


def exportar_excel(df, inicio, fim):
    n, c, p, taxa, segundos, media = indicadores(df)
    resumo = pd.DataFrame([{'Início': str(inicio), 'Fim': str(fim), 'Missões': n,
                            'Concluídas': c, 'Pendentes': p, 'Taxa de conclusão': taxa,
                            'Tempo (segundos)': segundos, 'Média (segundos)': media}])
    categorias = df.groupby('categoria', as_index=False).segundos.sum()
    prioridades = (df.assign(concluida=df.status.eq('realizada').astype(int))
                   .groupby('prioridade', as_index=False)
                   .agg(missoes=('id', 'size'), concluidas=('concluida', 'sum')))
    prioridades['taxa_conclusao'] = prioridades.concluidas / prioridades.missoes
    dias = df.groupby('data').segundos.sum()
    dias.index = pd.to_datetime(dias.index)
    dias = dias.reindex(pd.date_range(inicio, fim), fill_value=0).rename_axis('data').reset_index()
    dias['data'] = dias.data.dt.strftime('%Y-%m-%d')
    buffer = BytesIO()
    with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
        for nome, tabela in [('Resumo', resumo), ('Missões', df), ('Categorias', categorias),
                             ('Prioridades', prioridades), ('Evolução diária', dias)]:
            tabela.to_excel(writer, sheet_name=nome, index=False)
            ws = writer.sheets[nome]
            ws.freeze_panes = 'A2'
            ws.auto_filter.ref = ws.dimensions
            for coluna in ws.columns:
                for celula in coluna:
                    if celula.data_type == 'f':
                        celula.data_type = 's'
                ws.column_dimensions[coluna[0].column_letter].width = min(65, max(14, max(len(str(c.value or '')) for c in coluna)+2))
            for cell in ws[1]:
                if cell.value in ('Taxa de conclusão', 'taxa_conclusao'):
                    for row in range(2, ws.max_row+1):
                        ws.cell(row, cell.column).number_format = '0.0%'
    return buffer.getvalue()
