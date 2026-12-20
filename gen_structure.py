import nbtlib, os
from nbtlib import Compound, List, Int, Double, String, Byte

SX, SY, SZ = 23, 9, 27
palette, pal_idx, blocks, ents = [], {}, {}, []

def state(name, props=None):
    key = (name, tuple(sorted((props or {}).items())))
    if key not in pal_idx:
        pal_idx[key] = len(palette)
        c = Compound({"Name": String(name)})
        if props: c["Properties"] = Compound({k: String(v) for k, v in props.items()})
        palette.append(c)
    return pal_idx[key]

def put(x, y, z, name, props=None, nbt=None):
    blocks[(x, y, z)] = (state(name, props), nbt)
def fill(x1, y1, z1, x2, y2, z2, name, props=None):
    for x in range(min(x1,x2), max(x1,x2)+1):
        for y in range(min(y1,y2), max(y1,y2)+1):
            for z in range(min(z1,z2), max(z1,z2)+1): put(x, y, z, name, props)
def entity(eid, x, y, z, extra=None):
    nbt = Compound({"id": String(eid), "Pos": List[Double]([Double(x), Double(y), Double(z)]), "PersistenceRequired": Byte(1)})
    if extra: nbt.update(extra)
    ents.append(Compound({"pos": List[Double]([Double(x), Double(y), Double(z)]),
        "blockPos": List[Int]([Int(int(x)), Int(int(y)), Int(int(z))]), "nbt": nbt}))

# 0. очистка объёма
fill(0, 1, 0, 22, 8, 26, "minecraft:air")
# 1. парковка (z0..5) и пол здания (z6..26)
for x in range(SX):
    for z in range(0, 6): put(x, 0, z, "minecraft:gravel")
    for z in range(6, SZ):
        put(x, 0, z, "minecraft:polished_blackstone" if (x+z) % 2 else "minecraft:red_concrete")
# 2. стены и крыша
for y in range(1, 6):
    for x in range(SX):
        for z in (6, 26): put(x, y, z, "minecraft:red_terracotta" if y == 3 else "minecraft:polished_blackstone_bricks")
    for z in range(6, SZ):
        for x in (0, 22): put(x, y, z, "minecraft:red_terracotta" if y == 3 else "minecraft:polished_blackstone_bricks")
fill(0, 6, 6, 22, 6, 26, "minecraft:blackstone")
# 3. вход с охраной и вывеской
fill(10, 1, 6, 12, 3, 6, "minecraft:air")
for y in (1, 2, 3): put(9, y, 6, "minecraft:gold_block"); put(13, y, 6, "minecraft:gold_block")
for x in range(8, 15):
    for y in (4, 5): put(x, y, 6, "lastdiamond:neon_sign")
put(11, 5, 6, "minecraft:diamond_block")
for x in range(8, 15): put(x, 7, 6, "lastdiamond:neon_sign")
put(11, 7, 6, "minecraft:diamond_block")
# 4. перегородки: стена x=14 (зал | лавка/кабинет), стена z=16 (лавка | кабинет)
for y in range(1, 6):
    for z in range(7, 26): put(14, y, z, "minecraft:polished_blackstone_bricks")
    for x in range(15, 22): put(x, y, 16, "minecraft:polished_blackstone_bricks")
fill(14, 1, 10, 14, 2, 10, "minecraft:air"); fill(14, 1, 20, 14, 2, 20, "minecraft:air")
fill(18, 1, 16, 18, 2, 16, "minecraft:air")
# 5. камеры у задней стены зала (z21..25)
for x in range(1, 14):
    put(x, 1, 21, "minecraft:iron_bars"); put(x, 2, 21, "minecraft:iron_bars")
for x in (2, 6, 10): fill(x, 1, 21, x, 2, 21, "minecraft:air")
for x in (4, 8, 12):
    for z in range(22, 26): put(x, 1, z, "minecraft:iron_bars"); put(x, 2, z, "minecraft:iron_bars")
# 6. зал: автоматы, стол крупье, неон на потолке
for z in (8, 10, 12): put(1, 1, z, "lastdiamond:slot_machine", {"facing": "east"})
for z in (14, 16): put(1, 1, z, "lastdiamond:plinko_machine", {"facing": "east"})
for z in (8, 10): put(13, 1, z, "lastdiamond:slot_machine", {"facing": "west"})
for z in (13, 15): put(13, 1, z, "lastdiamond:blackjack_table", {"facing": "west"})
put(11, 1, 18, "lastdiamond:roulette_table", {"facing": "north"})
for x in range(5, 10):
    for z in range(11, 16):
        if x in (5, 9) or z in (11, 15): put(x, 1, z, "minecraft:dark_oak_slab")
fill(6, 1, 12, 8, 1, 14, "minecraft:green_carpet")
for x in (3, 7, 11):
    for z in (9, 13, 17): put(x, 5, z, "lastdiamond:neon_sign")
# 7. лавка с наградами (x15..21, z7..15)
for x in range(16, 20): put(x, 1, 11, "minecraft:barrel", {"facing": "up"})
put(17, 1, 8, "minecraft:lectern", {"facing": "south"})
put(15, 1, 10, "lastdiamond:cashier_desk", {"facing": "west"})
loot = Compound({"id": String("minecraft:chest"), "LootTable": String("lastdiamond:chests/casino")})
put(21, 1, 8, "minecraft:chest", {"facing": "west"}, loot)
put(21, 1, 9, "minecraft:chest", {"facing": "west"}, Compound({"id": String("minecraft:chest"), "LootTable": String("lastdiamond:chests/casino")}))
put(16, 1, 14, "minecraft:gold_block"); put(18, 1, 14, "minecraft:gold_block")
put(18, 5, 11, "lastdiamond:neon_sign")
# 8. кабинет контрактов (x15..21, z17..25): стол, ключи, долговые книги
fill(16, 1, 20, 20, 1, 20, "minecraft:dark_oak_planks")
keys = Compound({"id": String("minecraft:chest"), "Items": List[Compound]([Compound({"Slot": Byte(0), "id": String("lastdiamond:cell_key"), "count": Int(3)})])})
put(21, 1, 25, "minecraft:chest", {"facing": "west"}, keys)
put(13, 1, 23, "lastdiamond:debt_book"); put(20, 1, 19, "lastdiamond:debt_book"); put(17, 1, 23, "lastdiamond:debt_book")
put(18, 5, 21, "lastdiamond:neon_sign")
# 9. стоянка для повозок
for cx in (3, 16):
    for x in (cx, cx+3):
        for z in (2, 3): put(x, 1, z, "minecraft:oak_fence")
    fill(cx+1, 1, 2, cx+2, 1, 3, "minecraft:oak_planks")
    fill(cx+1, 2, 2, cx+2, 2, 3, "minecraft:hay_block", {"axis": "x"})
for x in (1, 21):
    put(x, 1, 5, "minecraft:oak_fence"); put(x, 2, 5, "minecraft:oak_fence"); put(x, 3, 5, "minecraft:lantern", {"hanging": "false"})

# --- существа
guard = {"CustomName": String('{"translate":"entity.lastdiamond.guard"}'),
         "HandItems": List[Compound]([Compound({"id": String("minecraft:iron_axe"), "count": Int(1)}), Compound({})])}
entity("minecraft:vindicator", 9.5, 1, 7.5, guard); entity("minecraft:vindicator", 13.5, 1, 7.5, guard)
entity("lastdiamond:croupier", 7.5, 1, 13.5)
for x in (2, 6, 10): entity("lastdiamond:prisoner", x + 0.5, 1, 23.5, {"NoAI": Byte(1)})
entity("lastdiamond:casino_owner", 18.5, 1, 23.5)

root = Compound({"DataVersion": Int(3955),
    "size": List[Int]([Int(SX), Int(SY), Int(SZ)]),
    "palette": List[Compound](palette),
    "blocks": List[Compound]([
        Compound({"pos": List[Int]([Int(x), Int(y), Int(z)]), "state": Int(s), **({"nbt": n} if n else {})})
        for (x, y, z), (s, n) in blocks.items()]),
    "entities": List[Compound](ents)})
out = "src/main/resources/data/lastdiamond/structure/casino.nbt"
os.makedirs(os.path.dirname(out), exist_ok=True)
nbtlib.File(root, gzipped=True).save(out)
print("palette", len(palette), "blocks", len(blocks), "entities", len(ents))
