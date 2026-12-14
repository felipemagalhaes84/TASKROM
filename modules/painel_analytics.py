from datetime import timedelta
import pandas as pd
import plotly.express as px
import streamlit as st
from modules.analytics import consultar_dados, indicadores
from modules.exportacao import exportar_csv, exportar_excel


CORES_CATEGORIAS = {
    'Estudos': '#00E676',
    'Saúde e exercícios': '#FF69B4',
    'Trabalho': '#64B5F6',
    'Tarefas domésticas': '#B56CFF',
    'Projetos pessoais': '#FFD740',
}


def duracao(s):
    h, r = divmod(int(s), 3600)
    m, s = divmod(r, 60)
    return f'{h:02d}:{m:02d}:{s:02d}'


def grafico(fig):
    fig.update_layout(template='plotly_dark', paper_bgcolor='#131c1f', plot_bgcolor='#131c1f', font=dict(color='#b7efad', family='monospace'), margin=dict(l=15,r=15,t=20,b=20), height=300)
    st.plotly_chart(fig, use_container_width=True)


def mostrar_analytics(hoje):
    st.title('TASKROM ANALYTICS')
    with st.container(border=True, key='tela_analytics_filtros'):
        periodo = st.radio('Período', ['Diário','Semanal','Mensal','Personalizado'], index=2, horizontal=True)
        if periodo == 'Personalizado':
            a,b = st.columns(2)
            inicio = a.date_input('Início', hoje.replace(day=1))
            fim = b.date_input('Fim', hoje)
        else:
            fim = st.date_input('Data de referência', hoje)
            inicio = fim if periodo == 'Diário' else fim-timedelta(days=6) if periodo == 'Semanal' else fim.replace(day=1)
        if inicio > fim:
            st.warning('A data inicial deve ser anterior ou igual à final.')
            return
        st.caption(f'{inicio:%d/%m/%Y} a {fim:%d/%m/%Y} • Por data da lista; somente tempo registrado e corrigido.')
    df = consultar_dados(inicio,fim)
    n,c,p,t,s,m = indicadores(df)
    with st.container(border=True, key='tela_analytics_resumo'):
        st.subheader('RESUMO DE DESEMPENHO')
        for grupo in [[('Missões cadastradas',n),('Concluídas',c),('Pendentes',p)],[('Taxa de conclusão',f'{t:.1%}'),('Tempo dedicado',duracao(s)),('Média por missão',duracao(m))]]:
            for col,(label,value) in zip(st.columns(3),grupo):
                col.metric(label,value)
        st.caption('Taxa de conclusão mede adesão ao planejamento, não produtividade absoluta.')
    if df.empty:
        st.info('Nenhuma missão neste período.')
        return
    with st.container(border=True, key='tela_analytics_categorias'):
        st.subheader('TEMPO POR CATEGORIA')
        cat = df.groupby('categoria',as_index=False).segundos.sum().sort_values('segundos')
        cat['Horas'] = cat.segundos/3600
        fig = px.bar(cat, x='Horas', y='categoria', orientation='h',
                     color='categoria', color_discrete_map=CORES_CATEGORIAS,
                     labels={'categoria': 'Categoria'})
        fig.update_yaxes(categoryorder='array', categoryarray=cat['categoria'].tolist())
        fig.update_layout(showlegend=False)
        grafico(fig)
    with st.container(border=True, key='tela_analytics_evolucao'):
        st.subheader('EVOLUÇÃO DO TEMPO DEDICADO')
        dias = df.groupby('data').segundos.sum()
        dias.index = pd.to_datetime(dias.index)
        dias = dias.reindex(pd.date_range(inicio,fim),fill_value=0).rename_axis('Data').reset_index()
        dias['Horas'] = dias.segundos/3600
        grafico(px.line(dias,x='Data',y='Horas',markers=True,color_discrete_sequence=['#00e676']))
    with st.container(border=True, key='tela_analytics_prioridades'):
        st.subheader('CONCLUSÃO POR PRIORIDADE')
        for prioridade,nome in [('alta','Alta'),('media','Média'),('baixa','Baixa')]:
            sub = df[df.prioridade.eq(prioridade)]
            if sub.empty:
                st.caption(f'{nome}: sem missões')
            else:
                taxa = float(sub.status.eq('realizada').mean())
                st.progress(taxa,text=f'{nome}: {taxa:.1%} ({int(sub.status.eq("realizada").sum())}/{len(sub)})')

    with st.container(border=True, key='tela_analytics_exportacao'):
        st.subheader('EXPORT // DATA CENTER')
        st.caption('Exportar dados do período selecionado.')
        a, b = st.columns(2)
        nome = f'TASKROM_{inicio}_{fim}'
        a.download_button('EXPORTAR CSV', exportar_csv(df), file_name=nome+'.csv',
                          mime='text/csv', use_container_width=True)
        b.download_button('EXPORTAR EXCEL', exportar_excel(df, inicio, fim),
                          file_name=nome+'.xlsx',
                          mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                          use_container_width=True)
