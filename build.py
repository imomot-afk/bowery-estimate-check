from pathlib import Path
import json,html,re
D=Path(__file__).parent
rows=json.loads((D/'examples.json').read_text())
assert len(rows)==len(set(x['slug'] for x in rows))==5
md=['# Как проверить смету ремонта по дизайн-проекту','', 'Пять примеров из московских проектов Bowery. Откройте видео на указанной секунде, найдите похожее решение на своих чертежах и сравните состав двух предложений. Пункты для проверки относятся к вашей смете. Содержание договоров по показанным объектам не раскрывается.','','## Как пользоваться','','Скачайте [рабочий лист в HTML](https://github.com/imomot-afk/bowery-estimate-check/releases/latest/download/Bowery-Estimate.html) и откройте его в браузере. В нём можно сравнить две сметы, отметить неясные работы и распечатать вопросы подрядчикам. Файлы смет и личные данные не нужны. Ответы остаются в открытой вкладке и сбрасываются при перезагрузке. Для просмотра видео нужен интернет.','','Вариант для чтения без приложения приведён ниже. [Примеры в JSON](examples.json) содержат факты по объектам, перечни чертежей и вопросы. Для сборки HTML из данных и шаблона выполните `python3 build.py`. Достаточно Python 3.9 или новее без сторонних пакетов. Для проверки логики сравнения и таймкодов выполните `node test.mjs` в Node.js 20 или новее.','','Сравнение помогает уточнить состав работ. Цены, техническую допустимость решений и условия договора проверяют отдельно.','']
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
