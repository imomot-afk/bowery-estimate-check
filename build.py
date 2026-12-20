from pathlib import Path
import json,html,re
D=Path(__file__).parent
rows=json.loads((D/'examples.json').read_text())
assert len(rows)==len(set(x['slug'] for x in rows))==5
md="""# Как проверить смету ремонта по дизайн-проекту

На плане между кухней и коридором есть короткая стенка. В первой смете одна строка про её возведение. Во второй отдельно посчитаны фартук, окраска со стороны коридора и верхний торец. Как понять, какое предложение выгоднее?

Сначала стоит выяснить, куда попали эти три работы в первом предложении. На [Новочерёмушкинской](https://bowery.moscow/novocher/#primer-smety) при высоте 130 см на каждый метр длины приходится 1,30 м² стенки и до 2,60 м² отделки двух сторон. Участок фартука нужно вычесть из окраски, если его не красят. Верхний торец проверяют отдельно.

## График ремонта и каталог квартир

[Скачать график и каталог в одном HTML](https://github.com/imomot-afk/bowery-estimate-check/releases/latest/download/Bowery-Planner.html). Файл работает локально. Введите начало и окончание каждого этапа. Например, если две группы работ идут с 1 по 5 и с 4 по 8 число одного месяца, весь период занимает восемь календарных дней. При простом сложении 4 и 5 число попали бы в срок дважды.

В каталоге 11 квартир в Москве, от 65 до 210 м². Найдите «латунь» или «кабинет», откройте описание дизайна у Intersio и сравните с реализацией Bowery. В [паспортах квартир](data/projects.csv) и [ведомости пяти этапов](data/stages.csv) нет цен. [Описание данных](data/README.md) объясняет источники, пропуски и расхождения. Сроки для отдельных этапов вводит пользователь.

## Как сравнить две сметы

Скачайте [рабочий лист в HTML](https://github.com/imomot-afk/bowery-estimate-check/releases/latest/download/Bowery-Estimate.html) и откройте его в браузере. В нём можно сравнить две сметы, распечатать расхождения и скачать отдельный текст вопросов для каждого подрядчика. Файлы смет и личные данные не нужны. Отметки сбрасываются при перезагрузке. Сохранённые сообщения остаются у вас. Для просмотра видео нужен интернет.

Вариант для чтения без приложения приведён ниже. [Примеры в JSON](examples.json) содержат факты по объектам, перечни чертежей и вопросы. Для сборки HTML из данных и шаблона выполните `python3 build.py`. Достаточно Python 3.9 или новее без сторонних пакетов. Для проверки логики сравнения и таймкодов выполните `node test.mjs` в Node.js 20 или новее.

Сравнение помогает уточнить состав работ. Цены, техническую допустимость решений и условия договора проверяют отдельно.

## Как получить два разных сообщения подрядчикам

1. Выберите один из пяти примеров. Для каждого пункта укажите, как он учтён в двух предложениях.
2. Допустим, у А отделка верхнего торца включена, у Б оплачивается отдельно. В сравнении появится расхождение. В сообщении для Б появится вопрос о цене торца. Для А этого вопроса не будет.
3. Выберите получателя под таблицей, скопируйте текст или сохраните TXT. Переключите получателя и повторите. Отправку выполняет сам пользователь.

Включённые и ненужные работы пропускаются. Для остальных лист спрашивает о составе, доплате или ответственном. В каждом сообщении учитываются только отметки выбранной колонки в открытом примере. Печать сохраняет обе колонки.

## Как проверить ответы ИИ о ремонте

[150 задач Bowery на Hugging Face](https://huggingface.co/datasets/ilamomot/renovation-estimates-ru) охватывают объекты, этапы, технологии, видеообзоры и учебные расчёты. В [разделе по объектам](https://huggingface.co/datasets/ilamomot/renovation-estimates-ru/viewer/cases) можно проверить, отличает ли помощник выполненный ремонт от планов. В [разделе по сметам](https://huggingface.co/datasets/ilamomot/renovation-estimates-ru/viewer/estimates) есть примеры с вычетом фартука, подсчётом молдингов и проверкой комплектации. У каждого ответа есть источник и границы применимости.

## Пять разборов Bowery Moscow

Видеопримеры показывают детали московских квартир. Вопросы относятся к вашему проекту. Условия договоров по снятым квартирам не раскрываются.

""".splitlines()
sections=[]
for i,x in enumerate(rows):
 assert len(x['items'])==len(set(x['items']))==5 and re.fullmatch(r'[a-z0-9-]+',x['slug'])
 m,s=map(int,x['time'].split(':'));assert 0<=s<60
 uri='https://bowery.moscow/video/'+x['slug']+'/?t='+str(m*60+s)
 name=x['name']+' · '+str(x['area'])+' м²'
 md+=['## '+name,'',x['fact'],'','['+x['scene']+' · '+x['time']+']('+uri+')','','**'+x['ask']+'**','',x['input'],'']+['- [ ] '+item for item in x['items']]+['']
 items=''.join('<tr><th scope="row">'+html.escape(t)+'</th>'+''.join('<td><select aria-label="'+html.escape(t)+' · смета '+k+'"><option>Уточнить</option><option>Включено</option><option>Отдельно</option><option>Исключено</option><option>Не нужно</option></select></td>' for k in 'АБ')+'</tr>' for t in x['items'])
 sections.append(f'''<section id="{x['slug']}"><div class="topline">{i+1:02} / 05　 {name}　 ·　 {x['status']}</div><h2>{x['ask']}</h2><p>{x['fact']}</p><a target="_blank" rel="noopener" href="{uri}">Видео {x['time']} · {x['scene']}</a><p class="note"><strong>Что открыть для проверки</strong><br>{x['input']}</p><table><thead><tr><th>Работа или проверка</th><th>Смета А</th><th>Смета Б</th></tr></thead><tbody>{items}</tbody></table><aside><h3>Уточнить у подрядчиков</h3><div class="result"></div></aside></section>''')
md+=['## Как сравнить предложения','','Если работа включена только в одну смету, запросите её отдельную стоимость во второй. Если она указана у двух разных исполнителей, сопоставьте границы работ. Поставка, монтаж и подключение могут быть тремя разными задачами. Даже при совпадении состава проверьте единицы, объёмы и марки материалов.','','[Как Bowery сравнивает сметы на ремонт квартиры](https://bowery.moscow/stoimost-remonta/#sravnenie-smet)','','Тексты и инструмент подготовлены Bowery Moscow. Права на фото и видео остаются у правообладателей. Медиафайлы в репозиторий не включены.']
(D/'README.md').write_text('\n'.join(md)+'\n')
(D/'index.html').write_text((D/'template.html').read_text().replace('<!--CASES-->',''.join(sections)))

# Standalone schedule and apartment catalogue. No external runtime resources.
planner=(D/'planner.template.html').read_text(encoding='utf-8')
for name,count in [('stages',5),('projects',11)]:
 entries=[json.loads(line) for line in (D/'data'/(name+'.jsonl')).read_text(encoding='utf-8').splitlines()]
 assert len(entries)==len({row['id'] for row in entries})==count
 encoded=json.dumps(entries,ensure_ascii=False)
 if '<' in encoded or '>' in encoded:
  raise ValueError('HTML is not allowed in data')
 planner=planner.replace('__'+name.upper()+'__',encoded)
(D/'planner.html').write_text(planner,encoding='utf-8')
