import streamlit as st
import generate_forecast as engine

st.set_page_config(page_title='Tomorrowly', layout='centered')
st.title('Tomorrowly')
st.caption('Будущее технологий и продуктового дизайна')
try:
    history = engine.load_history()
except Exception:
    st.error('Не удалось прочитать историю прогнозов.')
    history = []

with st.expander('Ручной тест генератора'):
    st.caption('Тестовый прогноз доступен только в текущей сессии. Публикация истории выполняется GitHub Actions.')
    password = st.text_input('Пароль редактора', type='password')
    if st.button('Сгенерировать прогноз'):
        import hmac
        expected = st.secrets.get('EDITOR_PASSWORD', '')
        if not expected or not hmac.compare_digest(password.encode(), str(expected).encode()):
            st.error('Укажи корректный пароль редактора в Secrets и в поле выше.')
        else:
            try:
                with st.spinner('Анализируем тенденции и новости…'):
                    st.session_state['preview'] = engine.generate(api_key=st.secrets['OPENAI_API_KEY'], history=history)
            except Exception as exc:
                st.error(f'Генерация не удалась: {type(exc).__name__}. Проверь ключ, доступ к модели и логи.')

def show(record):
    st.caption(f"{record.get('date', 'Дата неизвестна')} · {record.get('model', 'Модель неизвестна')} · версия {record.get('version', 'не указана')}")
    st.markdown(record.get('forecast', ''))
    layers = record.get('research_layers', {})
    if layers:
        with st.expander('Фундаментальная база выпуска'):
            for name, prefix in [('world_model','W'),('trends','T')]:
                layer=layers.get(name,{})
                st.caption(f'{name}: {layer.get("updated_at", "не инициализирована")}')
                for item in layer.get('items',[]):
                    st.markdown(f'**{prefix}:{item["id"]} — {item["title"]}**')
                    st.write(item['mechanism'], item['status'])
                    for ev in item.get('evidence',[]):
                        st.write(ev['excerpt'], ev['url'])
    sources = record.get('sources', [])
    if sources:
        with st.expander(f'Источники ({len(sources)})'):
            for item in sources:
                st.write(f"[{item.get('id', '?')}] {item.get('source', '')}: {item.get('title', '')}")
                url = item.get('url', '')
                if url.startswith(('https://', 'http://')):
                    st.write(url)

if 'preview' in st.session_state:
    st.subheader('Тестовый прогноз')
    show(st.session_state['preview'])
    if st.button('Закрыть тестовый прогноз'):
        del st.session_state['preview']
        st.rerun()
    st.divider()
valid = [r for r in history if isinstance(r, dict) and r.get('forecast')]
if valid:
    st.subheader('Последний опубликованный прогноз')
    show(valid[0])
    st.divider()
    st.subheader('История')
    for r in valid[1:8]:
        with st.expander(r.get('date', r.get('time', 'Без даты'))):
            st.markdown(r['forecast'])
else:
    st.info('Опубликованных прогнозов пока нет. Запусти GitHub Actions.')
