"""Compose Questlog backdrops from the checked CC0 Nov-2015 Crawl PNG tiles.

Run with the crawl/tiles checkout as the first argument. No generated art.
"""
from pathlib import Path
from PIL import Image, ImageEnhance, ImageDraw, ImageFilter
from random import Random
import math
import json
import sys

pack = Path(sys.argv[1])
source = pack / "releases/Nov-2015"
out = Path(__file__).resolve().parents[1] / "app/src/main/assets/www/img/themes"
out.mkdir(exist_ok=True)
deny = (pack / "TILES_UNDER_UNKNOWN_LICENSE.md").read_text().lower()
usage = {}
cache = {}
W, H = 224, 380

def read(name, keep_tile=False):
    base = Path(name).name
    assert base.lower() not in deny, "Unclear license: " + name
    usage.setdefault(current, set()).add(name)
    if name not in cache:
        cache[name] = Image.open(source / name).convert("RGBA")
    im = cache[name]
    return im if keep_tile else im.crop(im.getbbox())

def floor(pattern, options, brightness, saturation):
    img = Image.new("RGBA", (W,H), "#241d20")
    for y in range(0, H, 32):
        for x in range(0, W, 32):
            img.alpha_composite(read(pattern.format(r.choice(options)), True), (x,y))
    return ImageEnhance.Brightness(ImageEnhance.Color(img).enhance(saturation)).enhance(brightness)

def place(img, name, x, y, scale, shade=1, mirror=False):
    im = read(name)
    if mirror:
        im = im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    im = im.resize((round(im.width*scale), round(im.height*scale)), Image.Resampling.NEAREST)
    if shade != 1:
        im = ImageEnhance.Brightness(im).enhance(shade)
    img.alpha_composite(im,(round(x-im.width/2),round(y-im.height)))

def glow(img, dots):
    layer = Image.new("RGBA",img.size)
    draw = ImageDraw.Draw(layer)
    for x,y,rx,ry,c in dots:
        draw.ellipse((x-rx,y-ry,x+rx,y+ry), fill=c)
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(14)))

def save(img):
    img.convert("RGB").save(out/(current+".png"), optimize=True)

# The approved forest has a clearing and smaller trees in the distance.
current = "grove"
r = Random(305)
land = floor("dngn/floor/grass/grass{}.png",[0,1,2],.53,.48)
fog = Image.new("RGBA", land.size)
for y in range(H):
    for x in range(W):
        trail=W*.53+15*math.sin(y/62+.2)+11*math.sin(y/38+1)
        k=max(0,1-abs(x-trail)/(44+18*y/H))
        fog.putpixel((x,y),(101,132,82,int(92*k*k)))
land.alpha_composite(fog)
trees=["dngn/trees/mangrove%d.png"%i for i in [1,2,3]]
shrubs=["mon/fungi_plants/bush%d.png"%i for i in [2,3,4]]
for x,y,s in [(14,32,1.5),(44,47,1.1),(72,32,1.1),(172,35,1.45),(206,49,1.7),(3,87,1.45),(228,98,1.45),(38,125,1.12),(195,132,1.4),(-9,163,1.95),(222,185,1.9),(33,198,1.45),(190,214,1.5),(8,246,2.15),(223,253,2.0),(34,272,1.45),(204,286,1.7),(-6,303,2.7),(237,320,2.9),(27,336,2.1),(194,350,2.22),(6,379,2.3),(216,388,2.45)]:
    place(land,r.choice(trees),x,y,s,r.uniform(.58,.8),r.choice([False,True]))
    if y>30:
        place(land,r.choice(shrubs),x+r.choice([-12,11,18]),y+7,s*.46,.66)
for x,y in [(52,322),(154,322),(135,284),(81,362),(172,362),(61,271),(46,235),(186,264)]:
    place(land,r.choice(shrubs),x,y,r.uniform(.44,.7),.7)
save(land)

# The objects are placed per setting, not sprayed over a repeated tile grid.
tile="dngn/floor/"
gate="dngn/gateways/"
wall="dngn/wall/"
stat="dngn/statues/"
altar="dngn/altars/"
book="item/book/"
misc="item/misc/"
potion="item/potion/"
torch="player/hand2/misc/torch.png"
flame=altar+"makhleb_flame3.png"
stone=gate+"stone_arch.png"
column=stat+"crumbled_column_1.png"
gate_abyss=gate+"starry_portal.png"
specs = {
 "tavern": (tile+"rect_gray{}.png",[0,1,2,3],.73,.82,[(99,79,62,47,(167,77,32,125)),(54,298,49,65,(184,94,39,130)),(174,252,42,65,(135,67,25,99))],[
 (wall+"stone2_brown0.png",20,114,1.5,.60),(wall+"stone2_brown1.png",205,112,1.5,.6),
 (stone,112,84,1.75,.7),(torch,24,121,1.45,1),(torch,197,122,1.45,1),
 (flame,47,298,2.2,.98),(book+"parchment.png",170,276,1.45,.78),
 ("item/food/bread_ration.png",169,309,1.45,.86),(potion+"golden.png",151,317,1.15,.92),
 (wall+"brick_brown0.png",23,377,2,.55),(wall+"brick_brown0.png",204,377,2,.55)]),
 "crystal": (tile+"crystal_floor{}.png",[0,1,2,3,4],.46,.65,[(113,275,84,100,(137,76,188,105))],[
 (wall+"crystal_wall_lightmagenta.png",27,121,1.9,.58),(wall+"crystal_wall_magenta.png",200,185,1.7,.62),
 (stone,111,79,1.55,.6),(misc+"misc_crystal.png",52,292,2.4,.98),
 (misc+"misc_crystal.png",182,326,3.0,.82),(misc+"misc_crystal.png",26,365,1.6,.77),(misc+"misc_crystal.png",157,359,1.35,1.05)]),
 "frost": (tile+"ice{}.png",[0,1,2,3],.11,.45,[(141,239,90,112,(58,158,218,107)),(41,345,62,92,(97,175,222,99))],[
 (gate+"enter_cocytus1.png",112,96,1.7,.82),(wall+"crystal_wall_lightcyan.png",10,155,2,.75),
 (wall+"crystal_wall_lightblue.png",205,195,1.65,.77),(column,49,278,1.65,.9),
 (wall+"crystal_wall_lightcyan.png",185,311,1.8,.69),(wall+"crystal_wall_lightcyan.png",18,369,2,.89),
 ("effect/cloud_cold1.png",83,331,2.8,.59),("effect/cloud_cold2.png",157,358,2.1,.65)]),
 "ember": (tile+"volcanic_floor{}.png",[0,1,2,3,4,5],.66,.84,[(62,194,51,76,(210,58,17,113)),(162,297,53,66,(217,47,10,133))],[
 (gate+"enter_gehenna2.png",118,91,1.6,.85),(wall+"stone_dark0.png",21,144,1.6,.72),
 (flame,35,216,2.1,.88),(flame,178,290,2.6,.95),("effect/cloud_black_smoke.png",163,221,2.4,.82),
 (wall+"stone_dark2.png",17,332,2.5,.71),(wall+"stone_dark0.png",213,369,2.2,.84),
 ("effect/cloud_fire2.png",70,356,1.7,.83)]),
 "shoals": ("dngn/water/shoals_deep_water{}.png",[0,1,2,3,4,5,6,7],.56,.72,[(136,205,58,138,(35,157,144,110))],[
 (wall+"shoals_wall1.png",18,89,1.6,.63),(wall+"shoals_wall2.png",208,114,1.65,.74),
 ("dngn/blue_fountain.png",65,272,1.65,.77),(column,169,263,1.7,.68),
 ("dngn/water/shallow_water_wave_E.png",57,331,2.35,.75),("dngn/water/shallow_water_wave_W.png",173,352,2.4,.74),
 (wall+"shoals_wall1.png",12,378,2.2,.66),(wall+"shoals_wall2.png",211,385,2.0,.66)]),
 "dunes": (tile+"sand{}.png",[1,2,3,4,5,6],.77,.66,[(118,161,76,82,(186,128,53,111)),(90,313,110,100,(153,91,38,83))],[
 (gate+"enter_tomb.png",111,95,1.7,.79),(wall+"sandstone_wall0.png",17,139,1.65,.79),
 (wall+"sandstone_wall1.png",204,148,1.75,.8),(column,48,285,1.65,.78),(column,185,327,2.45,.72),
 (altar+"gozag0.png",162,286,1.55,.78),(potion+"golden.png",70,353,1.7,.96),
 (wall+"sandstone_wall3.png",8,384,2.3,.68)]),
 "marble": (tile+"white_marble{}.png",[0,1,2,3,4,5],.25,.43,[(128,118,73,114,(175,166,142,83)),(107,324,92,118,(147,130,92,100))],[
 (wall+"marble_wall2.png",20,135,1.7,.55),(wall+"marble_wall3.png",204,135,1.7,.55),
 (altar+"shining_one.png",111,90,1.7,.71),(column,41,249,1.44,.78),(column,181,249,1.44,.78),
 ("dngn/sparkling_fountain.png",112,314,2.2,.74),(column,18,374,2.5,.62),(column,205,374,2.5,.62)]),
 "crypt": (tile+"tomb{}.png",[0,1,2,3],.52,.44,[(108,217,92,135,(124,125,153,67))],[
 (gate+"enter_crypt.png",107,93,1.67,.69),(wall+"stone2_dark0.png",15,144,1.68,.7),
 (wall+"stone2_dark1.png",205,157,1.75,.71),(stat+"statue_wraith.png",41,280,1.7,.65),
 (stat+"statue_wraith.png",180,336,2.15,.63),("effect/cloud_grey_smoke.png",110,334,2.3,.57),
 (wall+"stone2_dark0.png",12,375,2.0,.64)]),
 "arcane": (tile+"mesh{}.png",[0,1,2,3],.53,.51,[(112,100,58,88,(111,91,224,120)),(155,300,62,108,(104,47,166,111))],[
 (gate_abyss,112,113,1.8,.87),(wall+"cobalt_stone01.png",13,152,1.7,.56),
 (wall+"cobalt_stone02.png",209,150,1.7,.56),(book+"metal_blue.png",56,273,1.6,.76),
 (misc+"misc_orb.png",162,302,2.2,.83),(altar+"sif_muna.png",157,354,1.8,.73),
 (wall+"cobalt_stone01.png",18,375,2.1,.62)]),
 "marsh": (tile+"moss{}.png",[0,1,2,3],.61,.7,[(45,236,53,105,(99,132,45,70)),(164,326,70,87,(102,111,51,76))],[
 ("dngn/water/shallow_water.png",23,143,2.3,.59),("dngn/water/shallow_water2.png",203,178,2.15,.66),
 ("mon/fungi_plants/deathcap.png",33,228,1.7,.85),("mon/fungi_plants/plant_crypt.png",187,237,2.0,.79),
 ("dngn/water/shallow_water.png",157,337,2.2,.59),("mon/fungi_plants/wandering_mushroom.png",59,323,1.9,.86),
 ("mon/fungi_plants/briar_patch.png",16,379,2,.66),("mon/fungi_plants/bush3.png",207,386,2.1,.65)])
}
for seed,(current,(path,numbers,bright,sat,lights,sprites)) in enumerate(specs.items(),100):
    r=Random(seed)
    land=floor(path,numbers,bright,sat)
    glow(land,lights)
    for name,x,y,size,shade in sprites:
        place(land,name,x,y,size,shade)
    save(land)
(out/"SOURCES.json").write_text(json.dumps({
    "repository":"https://github.com/crawl/tiles",
    "revision":"a6ea1655db5c044829d9eea19a232fa6fcac87b0",
    "release":"Nov-2015","license":"CC0-1.0",
    "themes":{key:sorted(paths) for key,paths in usage.items()}
}, indent=2)+"\n")
