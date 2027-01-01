stage('Figure study')
box(tiles,0,0,-.2,22,18,.2)
for i,k in enumerate([4,12,9,23,7,8,5,10,1]):
 instance(residents[k],((i-4)*.95,-.136*cos(i*1.54),.005),1.0,(i-5)*-.18)
for i,k in enumerate(guardians):instance(k,((i-1.5)*1.137+3.34,1.731,.005),1.047,.28)
for i,k in enumerate(acolytes):instance(k,((i-1.5)*1.04-2.73,1.631,.005),.959,.483)
for i,k in enumerate(effigies):instance(k,((i-.5)*2.65,4.4,.005),2.73,.09)
