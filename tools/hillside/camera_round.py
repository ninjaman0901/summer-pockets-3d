from common import *
v=read('all_views',Q)
new=[]
for row in v:
 name=row[0]
 if name in 'e_gatewalk e_gateframe e_entrygate e_inside e_engawa e_wing e_garden kuraout kurainside'.split():row[3]-=6
 if name=='e_west':row[3]-=4.15
 if name=='belt':row[3]-=4.55
 if name in 'e_west e_gatewalk e_gateframe e_entrygate e_inside e_engawa e_wing e_garden kuraout kurainside e_turn e_through e_backlook e_junction gardenpath gotohome gable belt retired deep deepbend c_forestheart c_forestturn c_foresttip c_forestentry westglade eastglade shrine trees house23 cross stile high linkwest eastarm doors'.split():new.append(row)
extras=[
 ['approachlamp',-95.06,19.46,-17.26,-4.31,.03,-2.12,62],
 ['lookfront',-95.46,19.53,-24.22,-.19,.01,10.32,59],
 ['lookback',-95.46,19.53,-17.46,-.41,.01,-9.97,59],
 ['retreat',-96.58,19.52,-20.38,5.38,.765,1.71,63],
 ['woodedge',-95.64,19.59,-28.12,-1.04,.175,-4.12,64],
 ['fernledge',-98.62,19.93,-33.71,-8.82,.238,-1.11,68],
 ['backup',-125.48,20.62,-25.74,11.626,.31,-3.71,67],
 ['gardenwall',-106.1,19.83,-17.77,1.04,.71,6.67,61],
 ['living',-105.42,19.54,-19.01,4.05,.22,2.845,64],
 ['westshade',-155.,20.17,-15.93,-16.7,.064,3.65,65],
 ['ridgeend',-174.,23.38,-12.,15.06,.21,-4.48,63]]
wr('pilot2',new+extras,Q)
wr('final_views',v+extras,Q)
