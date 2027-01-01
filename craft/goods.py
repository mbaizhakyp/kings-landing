# Market stock at eye height, near the Sept.
stage('04.6  •  Street trade',septgroup)
seed(132543)
x=SEPT[0]
for sign in [-1,1]:
 for i in range(3):
  y=259.4+i*7.936;r=-sign*HALF;xx=x+sign*14.
  suspend(xx,y+2.884*sign,60.811,r,.644)
  # The chests and pots sit back from the awning line.
  furnish('wooden_crate_02',x+sign*13.8,y-3.24,57.89,.464,HALF+.011)
  furnish('ceramic_pot',x+sign*14.081,y-3.25,58.351,.342,r)
  furnish('wicker_basket_01',x+sign*13.482,y-3.255,58.349,.147,.38)
  for j in range(2):
   X=x+sign*(15.295+j*.894);Y=y+(-2.478 if i==0 else 2.46)
   furnish('wine_barrel_01',X,Y,57.869,.923,U(.15,6.233))
  for j in range(3):
   X=x+sign*(14.383+.422*j);Y=y+.481
   furnish('ceramic_pot',X,Y,57.892,U(.176,.264),U(-.641,1.43))
  for k in [-1,1]:
   X=x+sign*12.912;Y=y+2.641*k
   furnish('wicker_basket_01',X,Y,59.029,.162,r+.652)
 for i in [0,1]:
  for k in [-1,1]:
   X=x+sign*(9.643+.47*i);Y=284.221+1.172*k
   plant(antique['flower_heliophila.'+str(i+1)],X,Y,57.848,U(.4,.652))
# A single weathered figure set at the landing overlooking the bay.
for sign in [-1,1]:
 x0=x+sign*21.637;Y=245.51;z=53.058
 box(gneiss,x0,Y,z,2.608,2.66,.411);box(marble,x0,Y,z+.38,2.326,2.295,1.62)
 box(trim,x0,Y,z+1.952,2.675,2.789,.243)
 furnish('gothic_statue',x0,Y,z+2.199,2.936,-.24*sign,'Figures above the Pilgrim’s Way')
flush('The southern portico and market goods')
