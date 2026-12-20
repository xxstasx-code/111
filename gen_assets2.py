# Запускать ПОСЛЕ gen_assets.py: добавляет автоматы, кассу, новое оружие, зачарования, переводы.
import json, math, os
from PIL import Image, ImageDraw

R = "src/main/resources/"; A = R + "assets/lastdiamond/"; D = R + "data/"
def wj(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    json.dump(obj, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
def save(im, path):
    os.makedirs(os.path.dirname(path), exist_ok=True); im.save(path)
def new(c=(0,0,0,0)): return Image.new("RGBA", (16,16), c)
GOLD=(235,190,40,255); WOOD=(70,40,20,255); DARK=(30,12,20,255)

# ---------- предметы ----------
def dice():
    im = new(); d = ImageDraw.Draw(im)
    d.rectangle([2,2,13,13], fill=(245,245,240,255), outline=(20,20,20,255))
    for x,y in [(4,4),(4,7),(4,10),(9,4),(9,7),(9,10)]: d.rectangle([x,y,x+1,y+1], fill=(20,20,20,255))
    return im
def launcher():
    im = new(); d = ImageDraw.Draw(im)
    d.rectangle([2,5,11,8], fill=(90,90,95,255), outline=(30,30,35,255))
    d.rectangle([11,6,14,7], fill=(50,50,55,255))
    d.rectangle([3,9,5,13], fill=(120,75,40,255), outline=(60,36,20,255))
    d.ellipse([5,3,8,6], fill=(200,30,40,255), outline=(245,245,240,255))
    d.rectangle([8,9,9,10], fill=GOLD)
    return im
def stick(c1, c2, tip):
    im = new(); d = ImageDraw.Draw(im)
    for i in range(13):
        x, y = 2+i, 13-i
        d.rectangle([x,y,x+1,y+1], fill=c1 if i % 2 else c2)
    d.rectangle([13,2,14,3], fill=tip)
    d.rectangle([1,13,2,14], fill=(20,20,20,255))
    return im
def bat():
    im = new(); d = ImageDraw.Draw(im)
    for i in range(12):
        w = 1 + i//5
        x, y = 2+i, 13-i
        d.rectangle([x,y,x+w,y+w], fill=(40,40,45,255) if i < 4 else GOLD)
    d.rectangle([11,2,14,5], fill=GOLD, outline=(170,125,20,255))
    return im
items = {"dice":dice(), "chip_launcher":launcher(),
         "cue":stick((150,100,50,255),(110,70,35,255),(60,140,230,255)), "bouncer_bat":bat()}
for n,im in items.items():
    save(im, A+f"textures/item/{n}.png")
    wj(A+f"models/item/{n}.json", {"parent":"minecraft:item/handheld" if n in ("cue","bouncer_bat","chip_launcher") else "minecraft:item/generated",
                                  "textures":{"layer0":f"lastdiamond:item/{n}"}})

# ---------- блоки ----------
def side(c=WOOD):
    im = new(c); ImageDraw.Draw(im).rectangle([0,0,15,15], outline=GOLD); return im
def plinko_front():
    im = new((15,20,70,255)); d = ImageDraw.Draw(im)
    d.rectangle([0,0,15,15], outline=GOLD)
    for r in range(5):
        for j in range(r+2): d.point((8+(2*j-(r+1))*2//1 if False else 8+(2*j-(r+1)), 3+r*2), fill=(220,220,220,255))
    for i,c in enumerate([(200,30,40),(235,190,40),(40,170,90),(235,190,40),(200,30,40)]):
        d.rectangle([2+i*2+ i*0, 13, 3+i*2, 14], fill=c+(255,))
    return im
def table_top(felt):
    im = new(felt); d = ImageDraw.Draw(im)
    d.rectangle([0,0,15,15], outline=GOLD)
    return im
def blackjack_top():
    im = table_top((20,110,50,255)); d = ImageDraw.Draw(im)
    d.rectangle([3,4,7,10], fill=(245,245,240,255), outline=(20,20,20,255)); d.rectangle([5,6,6,7], fill=(200,30,40,255))
    d.rectangle([8,5,12,11], fill=(245,245,240,255), outline=(20,20,20,255)); d.rectangle([10,7,11,8], fill=(20,20,20,255))
    return im
def roulette_top():
    im = new((20,110,50,255)); d = ImageDraw.Draw(im)
    for y in range(16):
        for x in range(16):
            dx, dy = x-7.5, y-7.5; r = math.hypot(dx, dy)
            if r < 7.5:
                ang = int((math.atan2(dy, dx)+math.pi)/(2*math.pi)*12)
                im.putpixel((x,y), (190,30,40,255) if ang % 2 == 0 else (20,20,20,255))
            if r < 4: im.putpixel((x,y), (40,40,45,255))
            if r < 2: im.putpixel((x,y), GOLD)
    return im
def cashier_front():
    im = new((190,150,40,255)); d = ImageDraw.Draw(im)
    d.rectangle([0,0,15,15], outline=(90,60,10,255))
    d.rectangle([2,2,13,8], fill=(25,15,10,255), outline=(235,215,120,255))
    d.ellipse([6,3,9,7], fill=GOLD, outline=(170,125,20,255))
    d.rectangle([3,10,12,13], fill=(110,75,15,255))
    return im
blocks = {
 "plinko_machine": (plinko_front(), side((15,20,70,255)), table_top((30,40,110,255))),
 "blackjack_table": (side((90,55,25,255)), side(), blackjack_top()),
 "roulette_table": (side((90,55,25,255)), side(), roulette_top()),
 "cashier_desk": (cashier_front(), side((110,75,15,255)), table_top((60,40,10,255))),
}
for n,(f,s,t) in blocks.items():
    save(f, A+f"textures/block/{n}_front.png"); save(s, A+f"textures/block/{n}_side.png"); save(t, A+f"textures/block/{n}_top.png")
    wj(A+f"models/block/{n}.json", {"parent":"minecraft:block/orientable","textures":{
        "top":f"lastdiamond:block/{n}_top","front":f"lastdiamond:block/{n}_front","side":f"lastdiamond:block/{n}_side"}})
    wj(A+f"models/item/{n}.json", {"parent":f"lastdiamond:block/{n}"})
    wj(A+f"blockstates/{n}.json", {"variants":{
        "facing=north":{"model":f"lastdiamond:block/{n}"},"facing=east":{"model":f"lastdiamond:block/{n}","y":90},
        "facing=south":{"model":f"lastdiamond:block/{n}","y":180},"facing=west":{"model":f"lastdiamond:block/{n}","y":270}}})
    wj(D+f"lastdiamond/loot_table/blocks/{n}.json", {"type":"minecraft:block","pools":[{"rolls":1,
        "conditions":[{"condition":"minecraft:survives_explosion"}],"entries":[{"type":"minecraft:item","name":f"lastdiamond:{n}"}]}]})
wj(D+"minecraft/tags/block/mineable/pickaxe.json", {"values":["lastdiamond:slot_machine","lastdiamond:neon_sign"]+[f"lastdiamond:{n}" for n in blocks]})

# ---------- зачарования ----------
def tag(path, vals): wj(D+path, {"values":vals})
tag("lastdiamond/tags/item/dice.json", ["lastdiamond:dice"])
tag("lastdiamond/tags/item/chip_launchers.json", ["lastdiamond:chip_launcher"])
tag("lastdiamond/tags/item/cues.json", ["lastdiamond:cue"])
tag("lastdiamond/tags/item/bats.json", ["lastdiamond:bouncer_bat"])
ench = {  # имя: (макс.уровень, вес, тег предметов)
 "homing":(3,3,"cards"),"sharp_deal":(3,5,"cards"),"royal_flush":(2,2,"cards"),"marked":(2,3,"cards"),
 "lucky_six":(3,3,"dice"),"double_down":(2,3,"chip_launchers"),"all_in":(3,2,"chip_launchers"),
 "carom":(3,3,"cues"),"bouncer":(3,3,"bats")}
for n,(mx,wt,t) in ench.items():
    wj(D+f"lastdiamond/enchantment/{n}.json", {"anvil_cost":4,"description":{"translate":f"enchantment.lastdiamond.{n}"},"effects":{},
        "max_cost":{"base":50,"per_level_above_first":10},"max_level":mx,"min_cost":{"base":15,"per_level_above_first":10},
        "slots":["mainhand"],"supported_items":f"#lastdiamond:{t}","weight":wt})
allv = [f"lastdiamond:{n}" for n in ench]
for t in ("in_enchanting_table","non_treasure","tradeable"): tag(f"minecraft/tags/enchantment/{t}.json", allv)

# ---------- рецепты ----------
wj(D+"lastdiamond/recipe/dice.json", {"type":"minecraft:crafting_shapeless","category":"equipment",
    "ingredients":[{"item":"minecraft:quartz"},{"item":"minecraft:black_dye"}],"result":{"id":"lastdiamond:dice","count":2}})
wj(D+"lastdiamond/recipe/chip_launcher.json", {"type":"minecraft:crafting_shaped","category":"equipment","pattern":["III","ICR","I  "],
    "key":{"I":{"item":"minecraft:iron_ingot"},"C":{"item":"lastdiamond:chip"},"R":{"item":"minecraft:redstone"}},"result":{"id":"lastdiamond:chip_launcher","count":1}})
wj(D+"lastdiamond/recipe/cue.json", {"type":"minecraft:crafting_shaped","category":"equipment","pattern":["  C"," S ","S  "],
    "key":{"C":{"item":"lastdiamond:chip"},"S":{"item":"minecraft:stick"}},"result":{"id":"lastdiamond:cue","count":1}})
wj(D+"lastdiamond/recipe/bouncer_bat.json", {"type":"minecraft:crafting_shaped","category":"equipment","pattern":["  G"," G ","S  "],
    "key":{"G":{"item":"minecraft:gold_ingot"},"S":{"item":"minecraft:stick"}},"result":{"id":"lastdiamond:bouncer_bat","count":1}})

# ---------- переводы ----------
lp = A+"lang/ru_ru.json"; L = json.load(open(lp, encoding="utf-8"))
L.update({
"item.lastdiamond.card.desc":"ПКМ — веер из 5 карт: пронзают цели и возвращаются. Долгий кулдаун.",
"item.lastdiamond.dice":"Кости судьбы","item.lastdiamond.dice.desc":"ПКМ — бросок. Урон решает d6.",
"item.lastdiamond.chip_launcher":"Фишкомёт","item.lastdiamond.chip_launcher.desc":"ПКМ — выстрел. Расходует фишки из инвентаря.",
"item.lastdiamond.cue":"Кий","item.lastdiamond.cue.desc":"Быстрый удар.",
"item.lastdiamond.bouncer_bat":"Бита вышибалы","item.lastdiamond.bouncer_bat.desc":"Медленная, тяжёлая, выкидывает из зала.",
"block.lastdiamond.plinko_machine":"Автомат «Плинко»","block.lastdiamond.blackjack_table":"Стол «Двадцать одно»",
"block.lastdiamond.roulette_table":"Рулетка","block.lastdiamond.cashier_desk":"Касса",
"entity.lastdiamond.dice":"Кость",
"enchantment.lastdiamond.royal_flush":"Роял-флеш","enchantment.lastdiamond.marked":"Крапление",
"enchantment.lastdiamond.lucky_six":"Счастливая шестёрка","enchantment.lastdiamond.double_down":"Двойная ставка",
"enchantment.lastdiamond.all_in":"Ва-банк","enchantment.lastdiamond.carom":"Карамболь","enchantment.lastdiamond.bouncer":"Вышибала",
"gui.lastdiamond.slot.spin":"Крутить","gui.lastdiamond.slot.chips":"Фишек: %s · Ставка: %s",
"gui.lastdiamond.slot.res.3":"Выигрыш! ×3 ставки","gui.lastdiamond.slot.res.4":"Крупный выигрыш! ×8 ставки",
"gui.lastdiamond.slot.res.5":"ДЖЕКПОТ! ×20 ставки и алмазы!",
"gui.lastdiamond.game.title.0":"Плинко","gui.lastdiamond.game.title.1":"Двадцать одно","gui.lastdiamond.game.title.2":"Рулетка","gui.lastdiamond.game.title.3":"Касса",
"gui.lastdiamond.game.chips":"Фишек: %s","gui.lastdiamond.game.bet":"Ставка: %s","gui.lastdiamond.game.max":"MAX",
"gui.lastdiamond.game.drop":"Бросить шар","gui.lastdiamond.game.deal":"Раздать","gui.lastdiamond.game.hit":"Ещё","gui.lastdiamond.game.stand":"Хватит",
"gui.lastdiamond.game.win":"Выигрыш: +%s","gui.lastdiamond.game.lose":"Мимо…","gui.lastdiamond.game.nochips":"Не хватает фишек!",
"gui.lastdiamond.game.dealer":"Дилер: %s","gui.lastdiamond.game.you":"Вы: %s",
"gui.lastdiamond.game.bj.0":"Ваш ход…","gui.lastdiamond.game.bj.1":"Победа! +%s","gui.lastdiamond.game.bj.2":"Проигрыш",
"gui.lastdiamond.game.bj.3":"Ничья, ставка возвращена","gui.lastdiamond.game.bj.4":"Блэкджек! +%s",
"gui.lastdiamond.roulette.red":"Красное","gui.lastdiamond.roulette.black":"Чёрное","gui.lastdiamond.roulette.even":"Чёт","gui.lastdiamond.roulette.odd":"Нечёт",
"gui.lastdiamond.roulette.low":"1–18","gui.lastdiamond.roulette.high":"19–36","gui.lastdiamond.roulette.zero":"Зеро ×36",
"gui.lastdiamond.roulette.number":"На число %s (×36)","gui.lastdiamond.roulette.result":"Выпало: %s (%s)",
"gui.lastdiamond.roulette.color.0":"красное","gui.lastdiamond.roulette.color.1":"чёрное","gui.lastdiamond.roulette.color.2":"зелёное",
"gui.lastdiamond.cash.rates":"1 изумруд = 10, 1 золото = 5, 1 алмаз = 40 фишек. Выкуп: 20 фишек = 1 изумруд.",
"gui.lastdiamond.cash.buy_emerald":"Изумруд ×%s → %s фишек","gui.lastdiamond.cash.buy_gold":"Золото ×%s → %s фишек",
"gui.lastdiamond.cash.buy_diamond":"Алмаз ×%s → %s фишек","gui.lastdiamond.cash.sell":"%s фишек → %s изумруд.",
"gui.lastdiamond.cash.mult":"Количество: ×%s","gui.lastdiamond.cash.ok":"Готово!","gui.lastdiamond.cash.fail":"Не хватает!",
"gui.lastdiamond.hire.task.4":"Идти в шахту","gui.lastdiamond.hire.task.5":"Добыть древесину",
"gui.lastdiamond.hire.task.6":"Разводить животных","gui.lastdiamond.hire.task.7":"Фермерство","gui.lastdiamond.hire.inventory":"Инвентарь",
"gui.lastdiamond.worker.title":"Помощник","gui.lastdiamond.worker.bag":"Рюкзак","gui.lastdiamond.worker.health":"Здоровье: %s / %s","gui.lastdiamond.worker.armor":"Броня: %s",
"msg.lastdiamond.hired":"Теперь он ваш помощник! ПКМ — инвентарь, клавиша «[» — задания.",
"msg.lastdiamond.hired_hint":"ПКМ по своему помощнику — инвентарь.",
"msg.lastdiamond.need_tool":"Дайте помощнику инструмент: ПКМ по нему → инвентарь → рука.",
"msg.lastdiamond.need_food":"Нет корма для животных: положите пшеницу, морковь или семена в рюкзак помощника.",
"msg.lastdiamond.bag_full":"Рюкзак помощника полон! Откройте инвентарь (ПКМ).",
"msg.lastdiamond.dice":"Выпало: %s","msg.lastdiamond.launcher_empty":"Нет фишек для фишкомёта!",
})
wj(lp, L); wj(A+"lang/en_us.json", L)
print("assets2 ok")
