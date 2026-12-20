import json, os
from PIL import Image, ImageDraw

R = "src/main/resources/"
A = R + "assets/lastdiamond/"
D = R + "data/"
def wj(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    json.dump(obj, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
def save(im, path):
    os.makedirs(os.path.dirname(path), exist_ok=True); im.save(path)

PAL = {'k':(20,20,20,255),'w':(245,245,240,255),'r':(200,30,40,255),'R':(140,15,25,255),'g':(235,190,40,255),
       'G':(170,125,20,255),'b':(120,75,40,255),'B':(80,48,25,255),'e':(235,225,185,255),'N':(160,120,65,255)}
def rows_img(rows, pal=PAL):
    im = Image.new("RGBA", (16,16), (0,0,0,0))
    for y,r in enumerate(rows):
        assert len(r)==16, (y, r)
        for x,ch in enumerate(r):
            if ch != '.': im.putpixel((x,y), pal[ch])
    return im

CARD = ["................","...kkkkkkkkkk...","...kwwwwwwwwk...","...kwrrwwrrwk...","...kwrrrrrrwk...","...kwrrrrrrwk...",
        "...kwwrrrrwwk...","...kwwwrrwwwk...","...kwwwwwwwwk...","...kwwwwwwwwk...","...kwwwwwwwwk...","...kwwwwwwwwk...",
        "...kwwwwwwwwk...","...kwwwwwwwwk...","...kkkkkkkkkk...","................"]
KEY = ["................","....gggg........","...gGGGGg.......","...gG..Gg.......","...gG..Gg.......","...gGGGGg.......",
       "....gggg........",".....gG.........",".....gG.........",".....gGgg.......",".....gG.........",".....gGgg.......",
       ".....gG.........",".....gg.........","................","................"]
BOOT = ["................","......bbbb......","......bBBb......","......bBBb......","......bBBb......","......bBBb......",
        "......bBBb......","......bBBbb.....","......bBBBbb....","......bBBBBbb...",".....bbBBBBBBb..",".....bBBBBBBBBb.",
        ".....bbbbbbbbbb.",".....kkkkkkkkkk.","................","................"]

def chip():
    im = Image.new("RGBA",(16,16),(0,0,0,0)); d = ImageDraw.Draw(im)
    d.ellipse([1,1,14,14], fill=(200,30,40,255), outline=(110,10,20,255))
    d.ellipse([3,3,12,12], outline=(245,245,240,255))
    d.ellipse([5,5,10,10], fill=(235,190,40,255), outline=(170,125,20,255))
    for p in [(7,0),(7,15),(0,7),(15,7)]: im.putpixel(p,(245,245,240,255))
    return im
def card(ace=False):
    pal = dict(PAL)
    if ace: pal.update({'k':(235,190,40,255),'r':(20,20,20,255),'w':(255,248,220,255)})
    return rows_img(CARD, pal)
def contract():
    im = Image.new("RGBA",(16,16),(0,0,0,0)); d = ImageDraw.Draw(im)
    d.rectangle([2,1,13,14], fill=(235,225,185,255), outline=(235,190,40,255))
    for y in (4,6,8): d.line([4,y,11,y], fill=(40,40,40,255))
    d.ellipse([8,9,12,13], fill=(200,30,40,255), outline=(140,15,25,255))
    return im
def note():
    im = Image.new("RGBA",(16,16),(0,0,0,0)); d = ImageDraw.Draw(im)
    d.rectangle([3,1,12,14], fill=(235,225,185,255), outline=(160,120,65,255))
    for y in (3,5,7): d.line([5,y,10,y], fill=(40,40,40,255))
    d.rectangle([5,10,6,10], fill=(140,15,25,255)); d.rectangle([8,10,10,10], fill=(140,15,25,255))
    return im
def diamond():
    im = Image.new("RGBA",(16,16),(0,0,0,0)); d = ImageDraw.Draw(im)
    d.polygon([(8,1),(14,6),(8,15),(2,6)], fill=(90,230,235,255), outline=(40,150,180,255))
    d.line([2,6,14,6], fill=(40,150,180,255)); d.line([6,3,8,6], fill=(255,255,255,255))
    return im
def cherry():
    im = Image.new("RGBA",(16,16),(0,0,0,0)); d = ImageDraw.Draw(im)
    d.line([5,10,9,2], fill=(60,160,50,255)); d.line([11,10,9,2], fill=(60,160,50,255))
    d.ellipse([2,9,8,15], fill=(200,30,40,255), outline=(110,10,20,255))
    d.ellipse([8,9,14,15], fill=(200,30,40,255), outline=(110,10,20,255))
    d.rectangle([9,2,12,3], fill=(60,160,50,255))
    return im
def seven():
    im = Image.new("RGBA",(16,16),(0,0,0,0)); d = ImageDraw.Draw(im)
    d.rectangle([3,2,12,4], fill=(200,30,40,255)); d.polygon([(12,4),(9,4),(5,14),(8,14)], fill=(200,30,40,255))
    d.line([3,2,12,2], fill=(235,190,40,255))
    return im
def potato():
    im = Image.new("RGBA",(16,16),(0,0,0,0)); d = ImageDraw.Draw(im)
    d.ellipse([2,4,13,12], fill=(205,165,100,255), outline=(160,120,65,255))
    for p in [(5,7),(9,6),(8,10)]: im.putpixel(p,(160,120,65,255))
    return im

icons = {"chip":chip(),"playing_card":card(),"ace_card":card(True),"cell_key":rows_img(KEY),"golden_contract":contract(),
         "old_boot":rows_img(BOOT),"retry_note":note()}
for n,im in icons.items(): save(im, A+f"textures/item/{n}.png")
syms = [diamond(), cherry(), seven(), chip(), potato(), rows_img(BOOT)]
for i,im in enumerate(syms): save(im, A+f"textures/gui/symbol_{i}.png")

# ---- blocks
def slot_front():
    im = Image.new("RGBA",(16,16),(170,20,40,255)); d = ImageDraw.Draw(im)
    d.rectangle([0,0,15,15], outline=(235,190,40,255))
    d.rectangle([2,2,13,8], fill=(15,15,25,255), outline=(235,190,40,255))
    for x in (3,6,9): d.rectangle([x,4,x+2,6], fill=(90,230,235,255))
    d.rectangle([4,10,11,11], fill=(60,10,20,255)); d.line([6,10,9,10], fill=(235,190,40,255))
    d.rectangle([3,13,12,14], fill=(40,10,15,255)); d.line([14,4,14,9], fill=(200,200,200,255))
    return im
save(slot_front(), A+"textures/block/slot_machine_front.png")
side = Image.new("RGBA",(16,16),(110,15,30,255)); ImageDraw.Draw(side).rectangle([7,0,8,15], fill=(235,190,40,255))
save(side, A+"textures/block/slot_machine_side.png")
top = Image.new("RGBA",(16,16),(35,10,20,255)); ImageDraw.Draw(top).rectangle([0,0,15,15], outline=(235,190,40,255))
save(top, A+"textures/block/slot_machine_top.png")

neon = Image.new("RGBA",(16,64))
cols = [(255,60,170),(255,130,215),(255,60,170),(180,30,120)]
for i,c in enumerate(cols):
    f = Image.new("RGBA",(16,16),(18,6,38,255)); d = ImageDraw.Draw(f)
    d.rectangle([0,0,15,15], outline=c+(255,)); d.rectangle([1,1,14,14], outline=tuple(v//2 for v in c)+(255,))
    d.polygon([(8,3),(13,8),(8,13),(3,8)], fill=(80,230,255,255), outline=(255,255,255,255))
    neon.paste(f,(0,16*i))
save(neon, A+"textures/block/neon_sign.png")
wj(A+"textures/block/neon_sign.png.mcmeta", {"animation":{"frametime":8,"interpolate":True}})

book = Image.new("RGBA",(16,16),(110,15,30,255)); d = ImageDraw.Draw(book)
d.rectangle([1,1,14,14], outline=(235,190,40,255)); d.rectangle([7,6,8,9], fill=(235,190,40,255))
for y in (3,12): d.line([4,y,11,y], fill=(235,190,40,255))
save(book, A+"textures/block/debt_book.png")

# ---- GUI background 176x136
g = Image.new("RGBA",(176,136),(20,8,40,255)); d = ImageDraw.Draw(g)
d.rectangle([0,0,175,135], outline=(255,61,170,255), width=2); d.rectangle([3,3,172,132], outline=(235,190,40,255))
for i in range(3):
    x = 16+i*52; d.rectangle([x,30,x+39,69], fill=(5,5,12,255), outline=(80,230,255,255))
d.rectangle([8,6,167,22], outline=(120,40,100,255))
save(g, A+"textures/gui/slot_machine.png")

# ---- entity skins (64x64, биped-раскладка)
def skin(path, head, body, arm, leg, draw_fn):
    im = Image.new("RGBA",(64,64),(0,0,0,0)); d = ImageDraw.Draw(im)
    def box(u,v,w,h,dd,col):
        d.rectangle([u+dd, v, u+dd+2*w-1, v+dd-1], fill=col)
        d.rectangle([u, v+dd, u+2*dd+2*w-1, v+dd+h-1], fill=col)
    box(0,0,8,8,8,head); box(16,16,8,12,4,body); box(40,16,4,12,4,arm); box(0,16,4,12,4,leg)
    draw_fn(d); save(im, path)

BONE=(232,228,210,255); BLK=(25,25,30,255); WHT=(245,245,240,255); RED=(200,30,40,255)
def croupier(d):
    d.rectangle([9,11,10,12], fill=(0,0,0,255)); d.rectangle([13,11,14,12], fill=(0,0,0,255))
    d.rectangle([11,13,12,13], fill=(90,90,80,255)); d.rectangle([9,14,14,14], fill=(0,0,0,255))
    for x in (10,12,14): d.point([x,14], fill=WHT)
    d.rectangle([23,20,24,31], fill=WHT); d.rectangle([22,20,25,21], fill=RED)   # рубашка + бабочка
    d.rectangle([44,29,47,31], fill=BONE); d.rectangle([40,29,55,31], fill=BONE)   # костяные кисти
skin(A+"textures/entity/croupier.png", BONE, BLK, BLK, BLK, croupier)

def owner(d):
    d.rectangle([9,11,14,12], fill=(0,0,0,255)); d.rectangle([10,14,13,14], fill=(235,190,40,255))
    d.rectangle([22,20,25,31], fill=(30,120,60,255)); d.rectangle([23,20,24,26], fill=RED)
    d.rectangle([8,0,15,7], fill=(40,25,15,255))
    # цилиндр (слой шляпы): верх и два верхних ряда боков
    d.rectangle([40,0,47,7], fill=(15,15,15,255)); d.rectangle([32,8,63,9], fill=(15,15,15,255))
    d.rectangle([32,9,63,9], fill=(200,30,40,255))
skin(A+"textures/entity/casino_owner.png", (217,170,130,255), (212,175,55,255), (212,175,55,255), (60,40,30,255), owner)

def prisoner(d):
    d.rectangle([8,0,15,7], fill=(90,60,35,255)); d.rectangle([8,8,15,9], fill=(90,60,35,255)); d.rectangle([0,8,7,9], fill=(90,60,35,255))
    d.rectangle([24,8,31,9], fill=(90,60,35,255)); d.rectangle([16,8,23,9], fill=(90,60,35,255))
    d.rectangle([10,11,10,12], fill=(0,0,0,255)); d.rectangle([13,11,13,12], fill=(0,0,0,255))
    d.line([10,14,13,14], fill=(120,60,50,255))
    for y in range(20,32,3):
        d.rectangle([16,y,39,y], fill=(230,120,30,255)); d.rectangle([40,y,55,y], fill=(230,120,30,255))
    d.rectangle([40,30,55,31], fill=(50,50,55,255))   # кандалы
skin(A+"textures/entity/prisoner.png", (200,160,120,255), (120,120,125,255), (120,120,125,255), (90,80,70,255), prisoner)

# ---- models / blockstates
wj(A+"blockstates/slot_machine.json", {"variants":{
    "facing=north":{"model":"lastdiamond:block/slot_machine"},
    "facing=east":{"model":"lastdiamond:block/slot_machine","y":90},
    "facing=south":{"model":"lastdiamond:block/slot_machine","y":180},
    "facing=west":{"model":"lastdiamond:block/slot_machine","y":270}}})
wj(A+"blockstates/neon_sign.json", {"variants":{"":{"model":"lastdiamond:block/neon_sign"}}})
wj(A+"blockstates/debt_book.json", {"variants":{"":{"model":"lastdiamond:block/debt_book"}}})
wj(A+"models/block/slot_machine.json", {"parent":"minecraft:block/orientable","textures":{
    "top":"lastdiamond:block/slot_machine_top","front":"lastdiamond:block/slot_machine_front","side":"lastdiamond:block/slot_machine_side"}})
wj(A+"models/block/neon_sign.json", {"parent":"minecraft:block/cube_all","textures":{"all":"lastdiamond:block/neon_sign"}})
face = {"texture":"#book"}
wj(A+"models/block/debt_book.json", {"textures":{"book":"lastdiamond:block/debt_book","particle":"lastdiamond:block/debt_book"},
    "elements":[{"from":[2,0,2],"to":[14,3,14],"faces":{k:face for k in ("down","up","north","south","west","east")}}]})
for b in ("slot_machine","neon_sign","debt_book"):
    wj(A+f"models/item/{b}.json", {"parent":f"lastdiamond:block/{b}"})
for n in icons:
    wj(A+f"models/item/{n}.json", {"parent":"minecraft:item/generated","textures":{"layer0":f"lastdiamond:item/{n}"}})
for n in ("croupier_spawn_egg","casino_owner_spawn_egg","prisoner_spawn_egg"):
    wj(A+f"models/item/{n}.json", {"parent":"minecraft:item/template_spawn_egg"})

# ---- lang
L = {
"itemGroup.lastdiamond":"Казино «Последний алмаз»",
"item.lastdiamond.chip":"Фишка казино","item.lastdiamond.playing_card":"Игральная карта","item.lastdiamond.ace_card":"Туз-бумеранг",
"item.lastdiamond.cell_key":"Ключ от камеры","item.lastdiamond.golden_contract":"Золотой контракт",
"item.lastdiamond.old_boot":"Старый башмак","item.lastdiamond.retry_note":"Записка",
"item.lastdiamond.old_boot.desc":"Классика жанра.","item.lastdiamond.retry_note.desc":"«Попробуй ещё раз»",
"item.lastdiamond.card.desc":"ПКМ — бросок. Пронзает цели и возвращается.",
"item.lastdiamond.croupier_spawn_egg":"Яйцо призыва: скелет-крупье","item.lastdiamond.casino_owner_spawn_egg":"Яйцо призыва: Хозяин казино",
"item.lastdiamond.prisoner_spawn_egg":"Яйцо призыва: пленник казино",
"block.lastdiamond.slot_machine":"Игровой автомат","block.lastdiamond.neon_sign":"Неоновая вывеска","block.lastdiamond.debt_book":"Долговая книга",
"entity.lastdiamond.croupier":"Скелет-крупье","entity.lastdiamond.casino_owner":"Хозяин казино","entity.lastdiamond.prisoner":"Пленник казино",
"entity.lastdiamond.thrown_card":"Брошенная карта","entity.lastdiamond.chip_projectile":"Фишка","entity.lastdiamond.guard":"Охранник казино",
"entity.lastdiamond.prisoner.club":"Шахматист","entity.lastdiamond.croupier.reformed":"Ведущий кружка честной игры",
"enchantment.lastdiamond.homing":"Автонаведение","enchantment.lastdiamond.sharp_deal":"Острый расклад",
"key.lastdiamond.hirelings":"Меню помощников","key.categories.lastdiamond":"Казино «Последний алмаз»",
"gui.lastdiamond.slot.title":"Автомат «Почти джекпот»","gui.lastdiamond.slot.spin":"Крутить (1 фишка)",
"gui.lastdiamond.slot.chips":"Фишек: %s","gui.lastdiamond.slot.spinning":"Барабаны крутятся…","gui.lastdiamond.slot.nochips":"Нужна хотя бы 1 фишка!",
"gui.lastdiamond.slot.res.0":"Картошка. Повезло… наверное.","gui.lastdiamond.slot.res.1":"Старый башмак. Классика.",
"gui.lastdiamond.slot.res.2":"Записка: «Попробуй ещё раз»","gui.lastdiamond.slot.res.3":"Выигрыш! +3 фишки",
"gui.lastdiamond.slot.res.4":"Крупный выигрыш! +8 фишек","gui.lastdiamond.slot.res.5":"ДЖЕКПОТ! +20 фишек и алмаз!",
"gui.lastdiamond.hire.title":"Помощники","gui.lastdiamond.hire.none":"Нет помощников. Выкупите пленника за %s фишек!",
"gui.lastdiamond.hire.recall":"Позвать к себе","gui.lastdiamond.hire.task.0":"Следовать","gui.lastdiamond.hire.task.1":"Стоять",
"gui.lastdiamond.hire.task.2":"Охранять","gui.lastdiamond.hire.task.3":"Собирать предметы",
"msg.lastdiamond.shackled":"Пленник в кандалах. Нужен ключ от камеры!",
"msg.lastdiamond.debt_first":"Сначала сломайте долговую книгу казино!",
"msg.lastdiamond.freed":"Пленник освобождён! Выкупите его за %s фишек или отдайте Золотой контракт.",
"msg.lastdiamond.hire_hint":"Нужно %s фишек или Золотой контракт.",
"msg.lastdiamond.hired":"Теперь он ваш помощник! Меню — клавиша «[» (Shift+[ = «{»).",
"msg.lastdiamond.hired_hint":"Меню помощников — клавиша «[».",
"msg.lastdiamond.debt_broken":"Долговая книга уничтожена. Пленники рядом свободны от долга!",
"msg.lastdiamond.croupier_caught":"Скелет-крупье: «Вы слишком наблюдательны! Охрана!»",
"msg.lastdiamond.contract_given":"Из рукава выпал Золотой контракт!",
"msg.lastdiamond.croupier_chat.0":"Скелет-крупье: «Сегодня вам точно повезёт! Ну… почти.»",
"msg.lastdiamond.croupier_chat.1":"Скелет-крупье: «Кости? Какие кости? Это мои кости.»",
"msg.lastdiamond.croupier_chat.2":"Скелет-крупье: «Играйте! Дом всегда выигрывает!»",
"msg.lastdiamond.croupier_fair.0":"Ведущий: «Честная игра — это когда все знают правила.»",
"msg.lastdiamond.croupier_fair.1":"Ведущий: «Сегодня на кружке: как не проиграть всё за один вечер.»",
"msg.lastdiamond.club.0":"Шахматист: «Ход конём. Не как в казино — тут без обмана.»",
"msg.lastdiamond.club.1":"Шахматист: «Спасибо за свободу! Сыграем партию?»",
"msg.lastdiamond.boss.0":"Хозяин казино: «Это не проигрыш, это инвестиция!»",
"msg.lastdiamond.boss.1":"Хозяин казино: «Ставки растут, а вы — нет!»",
"msg.lastdiamond.boss.2":"Хозяин казино: «Долг платежом красен!»",
"msg.lastdiamond.boss.3":"Хозяин казино: «Фишки на стол!»",
"msg.lastdiamond.boss_dead":"Казино побеждено! Жители открыли шахматный клуб, а крупье ведёт кружок честной игры.",
}
wj(A+"lang/ru_ru.json", L); wj(A+"lang/en_us.json", L)

# ---- data
def tag(path, vals): wj(D+path, {"values":vals})
tag("lastdiamond/tags/item/cards.json", ["lastdiamond:playing_card","lastdiamond:ace_card"])
tag("minecraft/tags/block/mineable/pickaxe.json", ["lastdiamond:slot_machine","lastdiamond:neon_sign"])
ench = ["lastdiamond:homing","lastdiamond:sharp_deal"]
for t in ("in_enchanting_table","non_treasure","tradeable"): tag(f"minecraft/tags/enchantment/{t}.json", ench)
def enchant(name, mx, wt):
    wj(D+f"lastdiamond/enchantment/{name}.json", {"anvil_cost":4,"description":{"translate":f"enchantment.lastdiamond.{name}"},
        "effects":{},"max_cost":{"base":50,"per_level_above_first":10},"max_level":mx,"min_cost":{"base":15,"per_level_above_first":10},
        "slots":["mainhand"],"supported_items":"#lastdiamond:cards","weight":wt})
enchant("homing",3,3); enchant("sharp_deal",3,5)

for b in ("slot_machine","neon_sign","debt_book"):
    item = b if b != "debt_book" else "debt_book"
    wj(D+f"lastdiamond/loot_table/blocks/{b}.json", {"type":"minecraft:block","pools":[{"rolls":1,
        "conditions":[{"condition":"minecraft:survives_explosion"}],"entries":[{"type":"minecraft:item","name":f"lastdiamond:{item}"}]}]})
def ent(name, w, mn=None, mx=None):
    e = {"type":"minecraft:item","name":name,"weight":w}
    if mn: e["functions"] = [{"function":"minecraft:set_count","count":{"min":mn,"max":mx}}]
    return e
wj(D+"lastdiamond/loot_table/chests/casino.json", {"type":"minecraft:chest","pools":[{"rolls":{"min":4,"max":7},"entries":[
    ent("lastdiamond:chip",40,2,8), ent("lastdiamond:playing_card",8), ent("lastdiamond:ace_card",3), ent("lastdiamond:golden_contract",3),
    ent("minecraft:golden_apple",3), ent("minecraft:diamond",4,1,2), ent("lastdiamond:old_boot",10), ent("lastdiamond:retry_note",10)]}]})

wj(D+"lastdiamond/recipe/playing_card.json", {"type":"minecraft:crafting_shapeless","category":"equipment",
    "ingredients":[{"item":"minecraft:paper"},{"item":"minecraft:paper"},{"item":"minecraft:gold_nugget"}],"result":{"id":"lastdiamond:playing_card","count":1}})
wj(D+"lastdiamond/recipe/neon_sign.json", {"type":"minecraft:crafting_shaped","category":"building","pattern":[" D ","DGD"," D "],
    "key":{"D":{"item":"minecraft:glowstone_dust"},"G":{"item":"minecraft:glass"}},"result":{"id":"lastdiamond:neon_sign","count":2}})
wj(D+"lastdiamond/recipe/slot_machine.json", {"type":"minecraft:crafting_shaped","category":"misc","pattern":["III","RDR","III"],
    "key":{"I":{"item":"minecraft:iron_ingot"},"R":{"item":"minecraft:redstone"},"D":{"item":"minecraft:diamond"}},
    "result":{"id":"lastdiamond:slot_machine","count":1}})

# ---- worldgen
tag("lastdiamond/tags/worldgen/biome/has_casino.json", ["minecraft:plains","minecraft:sunflower_plains","minecraft:desert",
    "minecraft:savanna","minecraft:savanna_plateau","minecraft:windswept_savanna"])
wj(D+"lastdiamond/worldgen/structure/casino.json", {"type":"minecraft:jigsaw","biomes":"#lastdiamond:has_casino","step":"surface_structures",
    "spawn_overrides":{},"terrain_adaptation":"beard_thin","start_pool":"lastdiamond:casino/start","size":1,"max_distance_from_center":80,
    "use_expansion_hack":False,"start_height":{"absolute":-1},"project_start_to_heightmap":"WORLD_SURFACE_WG"})
wj(D+"lastdiamond/worldgen/template_pool/casino/start.json", {"fallback":"minecraft:empty","elements":[{"weight":1,"element":{
    "element_type":"minecraft:single_pool_element","location":"lastdiamond:casino","processors":"minecraft:empty","projection":"rigid"}}]})
wj(D+"lastdiamond/worldgen/structure_set/casino.json", {"structures":[{"structure":"lastdiamond:casino","weight":1}],
    "placement":{"type":"minecraft:random_spread","spacing":48,"separation":20,"salt":1337482}})
print("assets ok")
