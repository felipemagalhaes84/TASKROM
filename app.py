import streamlit as st
import base64
import sqlite3
from modules.replicacao import replicar_lista
from modules.listas import consultar_todas_listas
from pathlib import Path
from modules.ajustes_tempo import inicializar_ajustes, ajustes_lista, ajustar_total
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
from modules.database import initialize_database, DEMO_MODE
from modules.demo import gerar_demo
from modules.listas import criar_lista, consultar_lista, encerrar_lista, encerrar_listas_antigas
from modules.tarefas import criar_tarefa, consultar_tarefas, atualizar_tarefa, atualizar_status, excluir_tarefa
from modules.registros_tempo import (iniciar_cronometro, finalizar_cronometro, registrar_tempo_manual, consultar_registros_tempo, atualizar_registro_tempo, excluir_registro_tempo)

st.set_page_config(page_title='TASKROM', page_icon='🎮', layout='wide')
CATEGORIAS = ['Estudos', 'Trabalho', 'Saúde e exercícios', 'Tarefas domésticas', 'Projetos pessoais']
PRIORIDADES = ['alta', 'media', 'baixa']
LEDS = {'alta': '🔴 Alta', 'media': '🟡 Média', 'baixa': '🟢 Baixa'}
FUSO = ZoneInfo('America/Sao_Paulo')

st.markdown('''<style>
.stApp {background: #252a31; color: #b7efad;}
.stMainBlockContainer {max-width: 1100px; background: #353e46; border: 3px solid #727d88; border-radius: 24px; padding: 2rem; box-shadow: 0 8px 0 #15191e;}
[data-testid="stHeader"] {background: #252a31;}
h1,h2,h3,p,label,[data-testid="stMetricValue"],[data-testid="stMetricLabel"] {font-family: monospace !important; color: #b7efad !important;}
[data-testid="stMetric"] {background: #142d20; border: 2px solid #00e676; border-radius: 10px; padding: 14px;}
[data-testid="stExpander"] {background: #182d23; border-radius: 10px;}
.stButton button,.stFormSubmitButton button {background: #633b83; color: white; border: 2px solid #a77ac5; border-radius: 12px; box-shadow: 0 3px 0 #281d35;}
.stButton button:disabled {opacity: .45;}
[data-testid="stProgress"] [role="progressbar"] {background: #293e32 !important;}
[data-testid="stProgress"] [role="progressbar"] > div {background: #8ee994 !important;}
@keyframes pulse-led {0%,100% {opacity:1; box-shadow:0 0 8px #57df83;} 50% {opacity:.25; box-shadow:none;}}
.online-led {display:inline-block;width:12px;height:12px;border-radius:50%;background:#57df83;animation:pulse-led 2.5s infinite; margin-right:8px;}
@media (prefers-reduced-motion: reduce) {.online-led {animation:none;}}
[data-testid="stVerticalBlockBorderWrapper"], [data-testid="stVerticalBlock"][style*="border"] {border:5px solid #66747c !important; border-radius:18px !important; background:#131c1f; box-shadow:inset 0 0 12px #080d10,0 3px 0 #10171a; padding:12px;}
.stMainBlockContainer {margin-top: 1rem;}
[data-testid="stHeader"] {background:transparent;}
[data-testid="stMetric"] {background:#ff8800; border-color:#e6a94b;}
[data-testid="stMetric"] * {color:#131c1f !important;}
[data-testid="stExpander"] [data-testid="stMetric"] {background:#142d20; border-color:#00e676;}
[data-testid="stExpander"] [data-testid="stMetric"] * {color:#b7efad !important;}
[class*="st-key-excluir_"] button {background:#a82735; border-color:#ff7777;}

.time-record {border:1px solid #78b77a;border-radius:6px;padding:8px 12px;color:#b7efad;font-family:monospace;display:inline-block;}
.alert-red {color:#ff8585;font-family:monospace;font-weight:bold;}
[data-testid="stMetricValue"] {font-size:clamp(1rem,3vw,2rem);}


.stMainBlockContainer {border-radius:24px !important; overflow:visible;}
[data-testid="stVerticalBlockBorderWrapper"], [data-testid="stVerticalBlock"][style*="border"] {border:7px solid #84919a !important; border-radius:22px !important; background:#29343a; box-shadow:inset 0 0 0 2px #10191c,0 5px 0 #151b20; padding:12px;}
[class*="st-key-tela_"] {border:6px solid #84919a !important; border-radius:20px !important; padding:12px; box-shadow:inset 0 0 0 2px #10191c,0 4px 0 #151b20;}
[class*="st-key-tempo_"] {border:3px solid #527b61; border-radius:14px; padding:10px; background:#142d20;}
[class*="st-key-tempo_"] [data-testid="stMetric"] {padding:8px;}
[class*="st-key-excluir_"] button {background:#a82735 !important; border-color:#ff7777 !important; color:white !important;}
.mission-tag {display:inline-block;border:2px solid #29964e;padding:2px 6px;font-family:monospace;margin-bottom:3px;}

/* TASKROM V5: acabamento visual */
.mission-tag {border:2px solid #29964e; border-radius:9px; padding:4px 10px; margin-bottom:5px; background:#142d20; box-shadow:inset 0 0 5px #0b1e15, 0 2px 0 #10251a;}
@keyframes pulse-mission {0%,100% {opacity:1;box-shadow:0 0 8px #ff4545;} 50% {opacity:.25;box-shadow:none;}}
.st-key-tela_missoes [data-testid="stExpander"] summary [data-testid="stMarkdownContainer"] {display:flex;align-items:center;gap:8px;}
.st-key-tela_missoes [data-testid="stExpander"] summary [data-testid="stMarkdownContainer"]::before {content:"";display:inline-block;flex:0 0 12px;width:12px;height:12px;border-radius:50%;background:#ff4545;animation:pulse-mission 2.5s infinite;}
@media (prefers-reduced-motion: reduce) {.st-key-tela_missoes [data-testid="stExpander"] summary [data-testid="stMarkdownContainer"]::before {animation:none;}}
[class*="st-key-encerrar_lista_"] button {background:#ed1825 !important;border:2px solid #ff646b !important;border-radius:18px !important;color:#fff !important;min-height:46px;box-shadow:0 3px 0 #870e18;}
[class*="st-key-encerrar_lista_"] button p {color:#fff !important;font-weight:bold;}
[class*="st-key-encerrar_lista_"] button:hover:not(:disabled) {background:#ff303d !important;}
[class*="st-key-encerrar_lista_"] button:disabled {opacity:.55;cursor:not-allowed;}
.taskrom-header {position:relative; display:flex; flex-direction:column; align-items:flex-start; margin-bottom:18px;}
.taskrom-logo {display:block; width:66.666%; height:auto; align-self:center;}
.taskrom-online {display:flex; flex-direction:column; align-items:flex-start; gap:4px; margin-top:-48px;}
.taskrom-online img {display:block; object-fit:contain;}
.taskrom-status {color:#b7efad; font-family:monospace; line-height:1.3; white-space:nowrap;}
@media (max-width:700px) {.taskrom-online {margin-top:8px;} .taskrom-logo {width:90%;} .taskrom-status {white-space:normal;}}
</style>''', unsafe_allow_html=True)

initialize_database()
inicializar_ajustes()
hoje = datetime.now(FUSO).date()
if DEMO_MODE:
    gerar_demo(hoje)
encerrar_listas_antigas()

def duracao(segundos):
    h, resto = divmod(int(segundos), 3600)
    m, s = divmod(resto, 60)
    return f'{h:02d}:{m:02d}:{s:02d}'

def resultado(ok, mensagem):
    if ok:
        st.session_state['mensagem'] = mensagem
        st.rerun()
    else:
        st.error('Operação não realizada. Confira o terminal e as regras da lista.')

assets = Path(__file__).resolve().parent / 'assets'
icone_b64 = base64.b64encode((assets / 'icone.jpg').read_bytes()).decode('ascii')
logo_b64 = base64.b64encode((assets / 'logo.jpg').read_bytes()).decode('ascii')
st.markdown(f'''<div class="taskrom-header">
    <img class="taskrom-logo" src="data:image/jpeg;base64,{logo_b64}" alt="TASKROM - To-Do List System">
    <div class="taskrom-online">
        <img src="data:image/jpeg;base64,{icone_b64}" alt="" width="48" height="48">
        <div class="taskrom-status"><span class="online-led"></span>SYSTEM ONLINE - Daily Missions</div>
    </div>
</div>''', unsafe_allow_html=True)
if DEMO_MODE:
    st.caption('DEMO PÚBLICA — dados fictícios e compartilhados. Não insira dados pessoais.')
pagina = st.radio('Navegação', ['MISSÕES DIÁRIAS', 'TASKROM ANALYTICS'], horizontal=True, label_visibility='collapsed')
if pagina == 'TASKROM ANALYTICS':
    from modules.painel_analytics import mostrar_analytics
    mostrar_analytics(hoje)
    st.stop()

def painel_replicacao(dia):
    origens = [l[1] for l in consultar_todas_listas()
               if l[1] != dia and consultar_tarefas(l[0])]
    with st.expander('⎘ REPLICAR LISTA'):
        if not origens:
            st.caption('Nenhuma lista com missões disponível para copiar.')
            return
        origem = st.selectbox('Copiar missões de', origens,
                              format_func=lambda d: datetime.fromisoformat(d).strftime('%d/%m/%Y'),
                              key=f'origem_{dia}')
        st.caption('Todas as missões serão copiadas como pendentes, com tempo zerado.')
        if st.button('Replicar missões', key=f'replicar_{dia}'):
            try:
                quantidade = replicar_lista(origem, dia)
            except (ValueError, sqlite3.Error) as erro:
                st.error(str(erro))
            else:
                resultado(True, f'{quantidade} missão(ões) replicada(s)!')

with st.container(border=True, key="tela_painel"):
    if 'mensagem' in st.session_state:
        st.success(st.session_state.pop('mensagem'))
    data = st.date_input('SELECT - Data da Lista', value=hoje)
    dia = data.isoformat()
    lista = consultar_lista(dia)
    if lista is None:
        st.info('Nenhuma lista cadastrada para esta data.')
        if data >= hoje and st.button('START // Criar lista'):
            criar_lista(dia)
            resultado(consultar_lista(dia) is not None, 'Lista criada!')
        elif data < hoje:
            st.caption('Datas passadas disponíveis somente para consulta.')
        if data >= hoje:
            painel_replicacao(dia)
        st.stop()

    lista_id = lista[0]
    aberta = lista[2] == 'aberta' and data >= hoje
    pode_cronometrar = aberta and data == hoje
    tarefas = consultar_tarefas(lista_id)
    registros = consultar_registros_tempo(lista_id=lista_id)
    concluidas = sum(t[5] == 'realizada' for t in tarefas)
    ajustes = ajustes_lista(lista_id)
    total = sum(r[6] for r in registros) + sum(ajustes.values())
    progresso = concluidas / len(tarefas) if tarefas else 0
    st.markdown('**🟢 LISTA ABERTA**' if aberta else '**🔒 HISTÓRICO // SOMENTE LEITURA**')
    a,b,c = st.columns(3)
    a.metric('Pendentes', len(tarefas)-concluidas)
    b.metric('Concluídas', concluidas)
    c.metric('Tempo registrado', duracao(total))
    st.progress(progresso, text=f'Progresso diário: {progresso:.0%}')

    if aberta:
        if not tarefas:
            painel_replicacao(dia)
        with st.expander('＋ NOVA MISSÃO', expanded=not tarefas):
            with st.form(f'nova_{lista_id}', clear_on_submit=True):
                descricao = st.text_input('Descrição')
                categoria = st.selectbox('Categoria', CATEGORIAS)
                prioridade = st.selectbox('Prioridade', PRIORIDADES, index=1, format_func=LEDS.get)
                if st.form_submit_button('Cadastrar missão'):
                    if not descricao.strip():
                        st.warning('Informe a descrição.')
                    else:
                        antes = {t[0] for t in tarefas}
                        criar_tarefa(lista_id, descricao.strip(), categoria, prioridade)
                        resultado(any(t[0] not in antes for t in consultar_tarefas(lista_id)), 'Missão cadastrada!')

with st.container(border=True, key="tela_missoes"):
    st.subheader('MISSÕES DIÁRIAS')
    if not tarefas:
        st.caption('Nenhuma missão cadastrada.')
    for tid, _, descricao, categoria, prioridade, status, _ in tarefas:
        rs = [r for r in registros if r[1] == tid]
        ativo = next((r for r in rs if r[7] == 'cronometro' and r[5] is None), None)
        total_tarefa = sum(r[6] for r in rs) + ajustes.get(tid, 0)
        editavel = pode_cronometrar and status == 'pendente'
        with st.expander(f'{descricao}  |  {LEDS[prioridade]}'):
            cor = '#ffad55' if status == 'pendente' else '#ff7777'
            st.markdown(f'<span class="mission-tag">{categoria}</span><br><span class="mission-tag" style="color:{cor}">{status.capitalize()}</span>', unsafe_allow_html=True)
            esquerda, direita = st.columns([4, 6], gap='small')
            with esquerda:
                with st.container(border=True):
                    d = st.text_input('Descrição', descricao, key=f'd_{tid}_{descricao}', disabled=not aberta)
                    cat = st.selectbox('Categoria', CATEGORIAS, index=CATEGORIAS.index(categoria), key=f'cat_{tid}', disabled=not aberta)
                    pri = st.selectbox('Prioridade', PRIORIDADES, index=PRIORIDADES.index(prioridade), format_func=LEDS.get, key=f'pri_{tid}', disabled=not aberta)
            with direita:
                with st.container(key=f'tempo_{tid}'):
                    st.markdown('<div style="text-align:center;font-weight:bold">CONTROLE DE TEMPO</div>', unsafe_allow_html=True)
                    @st.fragment(run_every=1 if ativo else None)
                    def mostrar_tempo(inicio, base, rotulo):
                        segundos = 0
                        if inicio:
                            if datetime.now(FUSO).date() != hoje:
                                st.rerun(scope='app')
                            segundos = max(0, int((datetime.now(timezone.utc)-datetime.fromisoformat(inicio)).total_seconds()))
                        st.metric(rotulo, duracao(base + segundos))
                    _, centro, _ = st.columns([1, 4, 1])
                    with centro:
                        mostrar_tempo(ativo[4] if ativo else None, total_tarefa, 'Tempo total')
                    auto, manual = st.columns(2, gap='small')
                    with auto:
                        st.markdown('**AUTOMÁTICO**')
                        mostrar_tempo(ativo[4] if ativo else None, 0, 'Cronômetro')
                        if ativo and aberta:
                            if st.button('■ Parar cronômetro', key=f'parar_{tid}', use_container_width=True):
                                resultado(finalizar_cronometro(tid) is not None, 'Cronômetro finalizado!')
                        elif editavel:
                            if st.button('▶ Iniciar cronômetro', key=f'iniciar_{tid}', use_container_width=True):
                                resultado(iniciar_cronometro(tid) is not None, 'Cronômetro iniciado!')
                    with manual:
                        st.markdown('**MANUAL**')
                        if editavel:
                            with st.form(f'manual_{tid}', clear_on_submit=True):
                                minutos = st.number_input('Inserir tempo manualmente', min_value=1, value=10, step=1)
                                if st.form_submit_button('Registrar tempo', use_container_width=True):
                                    resultado(registrar_tempo_manual(tid, int(minutos)) is not None, 'Tempo registrado!')
                    if editavel and not ativo:
                        if st.toggle('Editar tempo da tarefa', key=f'editar_tempo_{tid}'):
                            with st.form(f'ajuste_{tid}_{total_tarefa}'):
                                h, resto = divmod(total_tarefa, 3600)
                                m, seg = divmod(resto, 60)
                                x,y,z = st.columns(3)
                                h = x.number_input('Horas', min_value=0, value=h, step=1)
                                m = y.number_input('Minutos', min_value=0, max_value=59, value=m, step=1)
                                seg = z.number_input('Segundos', min_value=0, max_value=59, value=seg, step=1)
                                if st.form_submit_button('Salvar alteração de tempo', use_container_width=True):
                                    resultado(ajustar_total(tid, int(h*3600+m*60+seg)), 'Tempo corrigido!')
                    elif ativo:
                        st.caption('Pare o cronômetro para editar o total.')
            if aberta:
                st.divider()
                _, centro, _ = st.columns([1, 3, 1])
                with centro:
                    x,y = st.columns(2)
                    if x.button('Salvar alterações', key=f'salvar_{tid}', use_container_width=True):
                        if not d.strip():
                            st.warning('Informe a descrição.')
                        else:
                            atualizar_tarefa(tid, d.strip(), cat, pri)
                            resultado(any(t[0] == tid and t[2:5] == (d.strip(), cat, pri) for t in consultar_tarefas(lista_id)), 'Missão atualizada!')
                    novo = 'pendente' if status == 'realizada' else 'realizada'
                    if y.button('Reabrir missão' if novo == 'pendente' else 'Concluir missão', key=f'status_{tid}', use_container_width=True):
                        if ativo:
                            st.warning('Finalize o cronômetro antes de concluir a missão.')
                        else:
                            atualizar_status(tid, novo)
                            resultado(any(t[0] == tid and t[5] == novo for t in consultar_tarefas(lista_id)), 'Status atualizado!')
                if not rs and tid not in ajustes:
                    _, centro, _ = st.columns([1, 1, 1])
                    with centro:
                        confirmar = st.checkbox('Confirmar exclusão', key=f'confirmar_{tid}')
                        if st.button('Excluir missão', key=f'excluir_{tid}', disabled=not confirmar, use_container_width=True):
                            excluir_tarefa(tid)
                            resultado(not any(t[0] == tid for t in consultar_tarefas(lista_id)), 'Missão excluída!')
                else:
                    st.markdown('<div class="alert-red">⚠ Exclusão bloqueada: esta missão possui histórico de tempo.</div>', unsafe_allow_html=True)

with st.container(border=True, key="tela_encerramento"):
    if aberta:
        _, centro, _ = st.columns([1, 3, 1])
        with centro:
            confirmar = st.checkbox('Confirmo que desejo encerrar esta lista definitivamente.', key=f'fechar_{lista_id}')
            if st.button('ENCERRAR LISTA', key=f'encerrar_lista_{lista_id}', disabled=not confirmar, use_container_width=True):
                encerrar_lista(dia)
                resultado(consultar_lista(dia)[2] == 'encerrada', 'Lista encerrada!')
