"""Limit in-memory render layers to scenery that can affect the camera."""
def cull(s,key):
    selections={
    'deck':('04.', '05.3 ', '05.4 ', '05.6 ', '04 ', '01.3 '),
    'garden':('04.','05.','04 ','05 ','06 ','06.','01.3 ','01.1 ','01.4 ','01.2 ','07.3 ','07.4 '),
    'stairs':('03.','05.','03 ','05 ','06 ','06.','01.3 ','01.1 ','01.4 ','01.2 ','07.3 '),
    'linen':('03.','03 ','06 ','06.','01.3 ','01.1 ','01.4 ','01.2 ','07.3 ')}
    if key not in selections:return
    far=['Outer woods','Ridge pines','Spurges','Kingswood canopy','Kingswood • umbrella pines','Windbreaks','Hedgerows','Fruit trees']
    lost=[]
    for ob in list(s.objects):
        if ob.type!='MESH' or ob.hide_render:continue
        skip=any(col.name.startswith(selections[key]) for col in ob.users_collection)
        if key in ('garden','stairs')and any(col.name.startswith(('01 ','02 '))for col in ob.users_collection):skip=True
        if key=='linen' and ob.name.startswith('Wind ripples'):skip=True
        if key in ('deck','linen') and ob.name in far:skip=True
        if key=='garden' and ('Sept •' in ob.name or ob.name.startswith(('Passageways','Avenues','Provisioners','Neighbors'))):skip=True
        if key in ('linen','stairs') and ob.name.startswith('Red Keep •'):skip=True
        if key=='stairs' and ob.name.startswith(('Passageways','Avenues','Provisioners','Neighbors')):skip=True
        if key=='deck' and (ob.name.startswith(('Sept •','Neighbors','Avenues','Provisioners','Passageways'))):skip=True
        if skip:ob.hide_render=True;lost.append(ob.name)
    print('TRIM',key,len(lost),'objects',flush=True)
