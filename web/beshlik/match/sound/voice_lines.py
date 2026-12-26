"""voice_lines.py : writes en.json and ru.json, every line the commentator can say (three takes each), for voice_say.py."""
import json
G='Extremely excited stadium football commentator, shouting with huge energy and joy, like a goal in the last minute.'
H='Excited football commentator, fast, tense and amazed.'
L='Football commentator, disappointed but still energetic.'
N=dict(ice=('Ice','Лёд'),fire=('Fire','Огонь'),stone=('Stone','Камень'),lightning=('Thunder','Гром'),water=('Water','Вода'),wind=('Wind','Ветер'),sand=('Sand','Песок'),shadow=('Shadow','Тень'),tree=('Tree','Дерево'),iron=('Iron','Железо'))
T=[('goal_'+k,G,f'Goooal! {e} scores!',f'Гол! {r} забивает!') for k,(e,r) in N.items()]+[
('kickoff1',H,'And here we go!','Поехали! Матч начался!'),('kickoff2',H,'The match begins!','Игра началась!'),
('save1',H,'What a save!','Какой сейв!'),('save2',H,'Unbelievable save!','Невероятный сейв!'),('save3',H,'The keeper stops it!','Вратарь спасает!'),
('post1',H,'Off the post!','Штанга!'),('post2',H,'So close!','Как близко!'),
('against1',L,'The rivals score!','Соперник забивает!'),('against2',L,"They've done it. It's a goal.",'Гол в наши ворота!'),
('tackle1',H,'Great tackle!','Отличный отбор!'),('pass1',H,'Beautiful pass!','Красивый пас!'),
('ten',H,'Ten seconds left!','Осталось десять секунд!'),('golden',H,'Golden goal! Next goal wins!','Золотой гол! Следующий гол решает всё!'),
('win1',G,'Victory! What a match!','Победа! Какой матч!'),('win2',G,'You win! Fantastic!','Вы победили! Фантастика!'),
('lose1',L,"It's over. So close this time.",'Всё кончено. В этот раз не повезло.'),('draw1',H,"It's a draw!",'Матч закончился вничью!'),('champ',G,'Rival Ball champions!','Чемпионы! Кубок наш!')]
for l,L_,i in(('en','English',2),('ru','Russian',3)):
    json.dump([[f'{l}_{t[0]}~{k}',L_,'Aiden',t[1],t[i]] for k in(1,2,3) for t in T],open(l+'.json','w'),ensure_ascii=False)
print(len(T))
