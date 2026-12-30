extends Node3D
## Torishirojima P1: open bay, two-way island loop and one lighthouse spur.
const DRESSING = preload("res://scripts/roadside_dressing.gd")
const PORT_ORIGIN := Vector3(29.0, 2.0, 5.0)
const PORT_YAW := PI * 0.5
const SPAWN := Vector3(40.0, 2.02, 5.0)
const ARRIVAL_FACING := Vector3.LEFT
const PORT3_ORIGIN := Vector3(18.0, 2.0, 67.0)
# Optional first-person starts. They use the same player, not capture cameras.
const QUAY_STARTS := {
	"portterrace": [Vector3(-96.14912,16.21767,-40.83852),Vector3(-87.45864,17.25384,-40.1859),65.],
	"clinic": [Vector3(-400.,3.613,44.),Vector3(-409.126,6.08,60.70),59.],
	# O village walk starts.
	"oshop": [Vector3(23.85950,3.33100,248.27301),Vector3(22.43050,4.71000,253.32780),65.],
	"owall": [Vector3(-19.96658,9.23252,264.49710),Vector3(-30.93029,10.73747,259.13000),65.],
	"ogarden": [Vector3(-28.49482,5.75382,230.05445),Vector3(-23.99160,6.04335,219.08782),65.],
	"ohigh": [Vector3(-27.02880,3.98454,182.55590),Vector3(-37.61891,8.47419,178.24820),65.],
	"oweave": [Vector3(-41.12650,6.24100,254.86031),Vector3(-41.42802,8.64003,245.02712),65.],
	"ohomes": [Vector3(3.41040,3.45992,247.61908),Vector3(-3.28280,6.69757,256.42744),65.],
	# O village walk end.
	"okrise":[Vector3(-234.20531,10.49004,-197.91122),Vector3(-244.55928,14.71758,-200.16591),66.0],
	"ofold":[Vector3(-48.96447,4.28558,-138.94912),Vector3(-59.57724,6.33910,-152.21357),66.0],
	"oedge":[Vector3(-66.71207,5.39009,-157.61877),Vector3(-86.35073,7.49929,-164.69515),66.0],
	"oaprons":[Vector3(-93.33594,5.93490,-165.05551),Vector3(-109.67623,6.53054,-169.54630),66.0],
	"oinland":[Vector3(16.45089,3.99105,-62.61598),Vector3(14.00724,6.96228,-81.35250),67.0],
	"oinlet":[Vector3(5.48094,5.55837,-100.72820),Vector3(-7.26680,6.31595,-111.81625),67.0],
	"osaddle":[Vector3(12.98173,5.51760,-86.24469),Vector3(16.28140,5.38709,-63.54020),67.0],
	"lasthouse":[Vector3(-84.36400,4.15900,63.54100),Vector3(-85.62800,5.86650,70.03990),65.],
	"southreach":[Vector3(-229.47969,17.93274,129.69450),Vector3(-224.35882,20.52283,132.20519),65.],
	"pinewood":[Vector3(-260.90357,24.17498,164.97364),Vector3(-260.52010,27.19203,173.18834),65.],
	"basalt":[Vector3(-302.37399,24.15275,247.16440),Vector3(-309.92805,26.11958,250.40016),65.],
	"cedarfan":[Vector3(-342.42324,28.30450,249.40036),Vector3(-351.58663,29.93885,251.38826),65.],
	"woodbowl":[Vector3(-431.71846,16.47319,248.48657),Vector3(-442.14662,16.57026,246.58857),65.],
	"tentturn":[Vector3(-523.26000,19.23558,276.14000),Vector3(-528.63546,20.13506,276.16000),61.],
	"railcamp":[Vector3(-532.67184,18.49585,276.76496),Vector3(-535.24000,19.15500,273.46000),67.],
	"tents":[Vector3(-535.38000,18.48364,276.95000),Vector3(-535.35000,19.11500,273.51000),76.],
	"underbrush":[Vector3(-540.05652,18.39654,276.02679),Vector3(-541.90651,19.56935,269.65928),60.],
	"forestpool":[Vector3(-544.85000,16.68672,261.08000),Vector3(-546.20000,16.79000,246.32000),58.],
	"boar":[Vector3(-545.72000,15.94218,253.06000),Vector3(-545.13500,16.62000,246.22500),48.],
	"poolcross":[Vector3(-552.69000,16.16657,253.38000),Vector3(-538.80000,16.12989,253.32000),63.],
	"poolreturn":[Vector3(-546.84000,16.80609,243.22000),Vector3(-544.77000,16.56000,259.46000),59.],
	"ao":[Vector3(-125.09014,36.75316,132.58207),Vector3(-132.77097,39.61323,132.33369),65.],
	"aotrail":[Vector3(-205.65600,14.33198,103.28400),Vector3(-203.55050,16.95326,107.81253),65.],
	"aoroot":[Vector3(-133.53398,38.28612,132.50671),Vector3(-134.32952,40.75955,127.33456),65.],
	"aofield":[Vector3(-126.29968,42.27844,111.71332),Vector3(-96.50000,47.03000,110.85000),65.],
	"aocrown":[Vector3(-100.59000,43.71155,110.85000),Vector3(-98.65000,44.25000,110.85000),65.],

	"schoolreturn":[Vector3(-238.60000,9.23099,-230.83000),Vector3(-244.60000,11.41099,-224.83000),68.0],
	"schooleast":[Vector3(-260.33000,12.99093,-217.26000),Vector3(-251.78000,12.54093,-223.76000),68.0],
	"schoolwest":[Vector3(-269.30000,12.94517,-217.94000),Vector3(-276.90000,12.71517,-224.76000),68.0],
	"schoolfork":[Vector3(-261.66000,14.64544,-209.02000),Vector3(-265.56000,13.75544,-219.42000),68.0],
	"slopepath":[Vector3(-148.87500,4.83853,54.90000),Vector3(-148.41050,7.43453,61.40750),65.0],
	"eastrow":[Vector3(-89.60,4.119,70.93),Vector3(-77.7,6.00,72.13),63.0],
	"twolots":[Vector3(-280.508,4.167,70.8378),Vector3(-279.858,5.917,61.188),66.0],
	"midfork":[Vector3(-194.18520,16.77356,127.06950),Vector3(-201.07548,18.61956,126.65388),65.0],
	"firgrove":[Vector3(-99.66950,30.16738,218.09620),Vector3(-105.84588,27.16338,220.72192),65.0],
	"eastfern":[Vector3(-98.94120,28.75097,220.62630),Vector3(-92.53875,26.44697,222.54005),65.0],
	"inlandfan":[Vector3(-260.91000,10.85018,105.42900),Vector3(-254.26943,13.74618,104.47144),65.0],
	"fieldmargin":[Vector3(-224.73300,17.11964,120.10600),Vector3(-225.65898,19.33564,113.45090),65.0],
	"middlelane":[Vector3(-252.95,20.397,-177.6),Vector3(-255.86,20.55,-185.7),66.0],
	"bankfoot":[Vector3(-284.67700,11.73947,-213.90000),Vector3(-277.67700,13.76947,-213.55000),68.0],
	"eightdoors":[Vector3(-256.167,4.198,71.881),Vector3(-256.36,5.79,65.1),67.0],
	"hamletlook":[Vector3(-271.4,4.2,70.05),Vector3(-250.6,5.45,71.65),65.0],
	"orchard":[Vector3(-373.752,3.35,112.536),Vector3(-371.55,5.31,126.6),64.0],
	"capefield":[Vector3(-374.5,4.06,141.8),Vector3(-387.6,14.12,176.35),66.0],
	"capecrest":[Vector3(-387.6,13.50,176.35),Vector3(-390.1,5.36,214.15),66.0],
	"capetip":[Vector3(-389.4,3.84,214.15),Vector3(-387.6,14.6,176.35),65.0],
	"foresthomes":[Vector3(-308.,4.29,70.),Vector3(-296.,6.35,70.45),64.],
	"forestwest":[Vector3(-277.,4.2,70.),Vector3(-275.,6.35,79.2),65.],
	# The harbor grade, footpaths, and single A02 compound are one playable build.
	"ridgeview":[Vector3(23.,2.02,5.),Vector3(13.,6.35,5.),65.],
	"ridgepass":[Vector3(-45.59,12.369,3.05),Vector3(-45.59,13.829,-6.95),65.],
	"ridgeslot":[Vector3(-45.63,12.55,-7.1),Vector3(-55.63,14.58,-6.59),65.],
	"ridgegate":[Vector3(-95.82,18.84,-19.8),Vector3(-101.62,20.31,-19.49),65.],
	"ridgebench":[Vector3(-85.0,17.92,-13.67),Vector3(-75.69,17.18,-9.9),65.],
	"ridgewest":[Vector3(-174.0,19.371,-12.0),Vector3(-164.0,20.431,-12.25),65.],
	"marinaview": [Vector3(76.21699,2.04,-5.66214),Vector3(69.34647,3.48282,-19.98987),65.],
	"hideout": [Vector3(-115.5,35.725,136.2),Vector3(-108.5,37.3,135.8),62.],
	"hideoutin": [Vector3(-107.2,36.055,135.51),Vector3(-104.5,37.1,135.4),65.],
	"kato":[Vector3(-95.8,18.77,-19.8),Vector3(-100.2,20.5,-20.2),52.],
	"canteen": [Vector3(-12.5,4.30,52.8),Vector3(-18.5,5.85,48.2),56.],
	"naruseshrine": [Vector3(-102.5,34.05,208.2),Vector3(-105.0,36.2,199.5),54.],
	"shrinesteps": [Vector3(-99.1,29.13855,220.0),Vector3(-102.0,35.6,210.0),56.],
	"shrinesanctuary": [Vector3(-104.82,34.85,200.15),Vector3(-105.9,36.1,196.2),64.],
	"katoliving":[Vector3(-108.425, 19.21, -14.82),Vector3(-110.325, 20.2, -16.02),65.],
	"katokura":[Vector3(-105.33, 19.19, -27.7),Vector3(-105.53, 20.4, -30.3),65.],
	"canteeninside": [Vector3(-18.8,4.29,48.0),Vector3(-22.2,5.65,48.5),65.],
	"towerfoot":[Vector3(-69.32,4.520,320.15),Vector3(-69.32,5.910,323.45),65.],
	"towerlight":[Vector3(-69.33,15.17,324.54),Vector3(-69.3,16.71,337.9),66.],
	"shopdoor":[Vector3(23.859497357,3.340000000,248.273010352),Vector3(20.933927320,4.650000000,245.770303825),65.],
	"oldhouse":[Vector3(-95.9,18.84,-19.28),Vector3(-102.4,20.48,-19.69),63.],
	"lighthousein": [Vector3(-62.5,4.58,322.2),Vector3(-65.5,5.9,324.0),65.],
	"littleshopin": [Vector3(22.079251536,3.270000000,246.815881388),Vector3(20.146580329,4.300000000,244.767764690),65.],
	"piratecove": [Vector3(-492.20000,2.39000,324.80000),Vector3(-495.50000,8.50000,341.00000),64.],
	"piratecabin": [Vector3(-485.20000,3.57000,337.50000),Vector3(-478.40000,5.20000,337.50000),66.],
	"saddlewest": [Vector3(-131.,4.97,-42.),Vector3(-126.,7.39,-51.),64.],
	"saddlehigh": [Vector3(-83.861,11.83,-55.666),Vector3(-74.86,12.44,-55.7),66.],
	"capewood": [Vector3(-80.861,5.11,258.792), Vector3(-76.38,6.77,268.1),64.],
	"capegrove": [Vector3(-81.1,6.82,276.9), Vector3(-71.1,7.72,278.1),65.],
	"capelightedge": [Vector3(-67.,6.56,284.), Vector3(-67.6,9.19,294.),61.],
	"poolbank": [Vector3(-250.78,20.34,-178.78),Vector3(-244.48,22.99,-169.78),65.],
	"railmirror": [Vector3(-436.07150,19.24441,276.28310), Vector3(-429.12888,22.95724,277.20830), 56.0],
	"railyard": [Vector3(-426.10000,25.25470,291.11000),Vector3(-436.92000,26.71000,296.89000),55.0],
	"railfork": [Vector3(-470.54000,19.24100,282.96000), Vector3(-478.59000,22.37000,279.05000), 55.0],
	"coastturn":[Vector3(-157.1591,1.9287,205.94),Vector3(-162.5,4.06,193.12),64.0],
	"rill": [Vector3(-513.56000,22.46671,262.84000),Vector3(-514.17000,21.97000,258.62000),59.0],
	"rillup": [Vector3(-516.12000,21.92547,262.34000),Vector3(-512.93000,22.19000,258.90000),60.0],
	"railportal": [Vector3(-523.93100,18.76200,278.17400), Vector3(-522.44000,19.11000,286.51000), 67.0],
	"narusewest":[Vector3(-399.32,3.361,-43.),Vector3(-387.,6.9,-43.),61.],
	"naruseentry":[Vector3(-390.62,4.61,-43.),Vector3(-383.33,7.08,-44.31),67.],
	"railentry":[Vector3(-150.,4.72,69.),Vector3(-153.2,7.81,78.5),64.],
	"railforest": [Vector3(-205.656,14.35,103.284),Vector3(-211.64,16.97,109.62),65.],

	"railmeadow": [Vector3(-435.27700,24.61000,302.70300),Vector3(-432.10000,26.20000,294.10000),65.],
	"raillee": [Vector3(-490.76200,23.84000,279.71200),Vector3(-490.10000,25.00000,273.98000),65.],
	"railrest": [Vector3(-501.50800,24.17000,260.26200),Vector3(-502.90000,25.10000,264.60000),65.],
	"tidelink": [Vector3(98.02,2.74,63.879),Vector3(94.5,4.72,69.1),65.],
	"kamometrail": [Vector3(-462.50000,14.51000,266.50000),Vector3(-460.00000,16.50000,274.00000),62.],
	"kamomecave": [Vector3(-522.50000,17.80000,286.50000),Vector3(-526.00000,16.80000,294.00000),64.],
	"portalleys":[Vector3(-9.,7.48,22.),Vector3(-19.,10.83,22.),65.],
	"hillridge":[Vector3(-36.53,12.44,4.76),Vector3(-26.53,12.70,3.47),48.],
	"gateinside":[Vector3(-101.82,18.782,-19.23),Vector3(-91.65,20.24,-17.89),65.],
	"sidealley":[Vector3(-65.03,13.97,-6.66),Vector3(-65.12,16.42,-14.72),65.],
	"homehill":[Vector3(-60.0,13.355,-6.32),Vector3(-69.58,16.58,-7.31),65.],
	"lastbend":[Vector3(-87.55,18.31,-14.61),Vector3(-96.43,20.54,-17.53),62.],
	"katofork":[Vector3(-93.25,18.83,-15.91),Vector3(-98.79,20.51,-23.58),66.],
	"risinglane":[Vector3(-69.45,14.45,-7.24),Vector3(-78.65,17.70,-11.09),52.],
	"schoolfoyer": [Vector3(-305.66,26.86,-141.70),Vector3(-305.66,28.10,-135.00),65.],
	"schoolclass": [Vector3(-294.60,26.86,-139.10),Vector3(-288.00,28.10,-139.10),65.],
	"schoollibrary": [Vector3(-311.40,26.86,-139.20),Vector3(-318.00,28.10,-138.40),65.],
	"schoolmusic": [Vector3(-322.00,29.80,-139.20),Vector3(-331.00,31.10,-139.50),65.],
	"reservoir": [Vector3(-551.,6.68,-265.8),Vector3(-546.,7.5,-288.),58.],
	"basinfork": [Vector3(-544.415,4.573,-239.9),Vector3(-551.,7.10,-248.),63.],
	"schoolwood": [Vector3(-274.,26.513,-121.8),Vector3(-272.,29.313,-111.),64.],
	"schoolwoodside": [Vector3(-256.8,26.433,-124.3),Vector3(-247.8,28.983,-120.3),65.],
	"weirwest": [Vector3(-329.,4.43,-78.),Vector3(-323.6,6.7,-82.7),65.],
	"coppice": [Vector3(-95.78,6.40,285.94),Vector3(-104.61,5.76,296.52),65.],
	"strand": [Vector3(-50.,.82,317.9),Vector3(-51.81,4.26,306.17),65.],
	"westwood": [Vector3(-112.80,3.146,298.56),Vector3(-102.60,6.16,294.14),65.],
	"seawallview": [Vector3(-498.22570,2.13033,-213.49418),Vector3(-508.18139,3.28006,-214.42935),65.0],
	"seawall": [Vector3(-585.67939,2.17269,-206.99235),Vector3(-594.7342,3.37554,-202.74911),65.],
	"crate": [Vector3(-305.7800,34.4690,-136.3700),Vector3(-306.2700,35.5300,-140.1500),65.],
	"steps":[Vector3(-291.22000,10.07123,-219.91000),Vector3(-292.82000,9.78123,-227.41000),68.0],
	"bayfork": [Vector3(105.700000000,2.638000000,58.400000000),Vector3(108.830000000,5.283000000,65.920000000),65.],
	"loft": [Vector3(-305.2550,34.4690,-141.0440),Vector3(-305.4020,35.3910,-131.5000),65.0],
	"gymroof": [Vector3(-267.7960,36.0030,-136.1790),Vector3(-293.2300,32.2300,-135.2600),65.0],
	"table": [Vector3(-305.5070,34.4690,-134.2600),Vector3(-306.4760,35.2690,-134.5130),17.7],
	"gateexit": [Vector3(-288.65000,26.44500,-163.65000),Vector3(-286.15000,23.41500,-183.65000),65.0],
	"pooldescent": [Vector3(-285.73503, 24.34096, -175.46806),Vector3(-266.60000, 22.19000, -177.67000),65.000],
	"lowerlane": [Vector3(-253.85000, 18.53150, -187.60000),Vector3(-272.90000, 21.67000, -189.12000),64.000],
	"schoolwalk": [Vector3(-471.60,3.244,-303.50),Vector3(-465.8,4.96,-285.2),65.],
	"schoolgate": [Vector3(-283.80000, 25.73249, -168.57000),Vector3(-279.60000, 15.99000, -240.00000),35.000],
	"campus": [Vector3(-288.65,26.445,-163.65),Vector3(-300.,29.85,-143.5),59.],
	"poolside": [Vector3(-284.7200,26.4450,-163.4000),Vector3(-277.3000,28.4500,-163.7000),65.0],
	"dormer": [Vector3(-300.0360,34.4840,-136.8400),Vector3(-303.0200,35.9650,-136.8400),65.0],
	"attic": [Vector3(-301.8200,35.9220,-140.3300),Vector3(-241.8800,32.8850,-170.4180),65.0],
	"campusview": [Vector3(-288.65,26.445,-163.65),Vector3(-300.,29.85,-143.5),59.],
	# One physical coastal turn and forecourt. All except seaboard are
	# grounded walk starts (optional low view in fourth field); even that optical stop returns to the open quay.
	"shopwalk": [Vector3(71.388975344,1.480000000,246.031510360),Vector3(55.611636154,3.080000000,263.920827510),57.],
	"seaboard": [Vector3(61.773673156,1.480000000,257.348354612),Vector3(50.757305322,3.240000000,268.980024301),55.],
	"split": [Vector3(39.158628887,6.565000000,277.415787749),Vector3(27.802971943,4.680000000,259.108115713),39.6,1.645],
	"lower": [Vector3(37.830113199,2.820000000,267.554330145),Vector3(26.199900034,4.160000000,256.920843335),58.],
	"shoproad": [Vector3(26.347415151,3.250000000,258.486721775),Vector3(21.654737355,4.595000000,249.068900631),48.,1.65],
	"reverse": [Vector3(20.834998942,3.244000000,252.239269212),Vector3(17.928984804,6.450000000,259.820560779),34.1,1.27600],
	"shop": [Vector3(29.607643369,3.241000000,248.860732581),Vector3(25.162296690,4.310000000,245.057918767),22.95,0.99],
	"flag": [Vector3(25.580862076,3.244000000,246.060816079),Vector3(30.270131284,5.050000000,253.085896455),46.2,1.56],
	"eaves": [Vector3(24.684617762,3.244000000,246.846975178),Vector3(29.766521659,5.400000000,251.628612219),50.20000,1.76600],
	"lanerear": [Vector3(46.020920656,23.505000000,155.372666879),Vector3(41.206309396,23.760000000,161.123833580),64.],
	"eastbank": [Vector3(-39.066504972,6.700000000,253.990591213),Vector3(-19.116602536,11.310000000,246.053249544),58.],
	"westbank": [Vector3(113.640000000,6.126000000,72.400000000),Vector3(113.527529279,10.060000000,80.536560672),65.],
	"lane": [Vector3(79.997560386,21.625000000,137.391917377),Vector3(63.073369008,22.900000000,157.129512119),54.],
	"bay": [Vector3(79.206578274,21.625000000,139.347229960),Vector3(116.623438236,15.200000000,185.831647679),49.],
	"rooftops": [Vector3(77.914069871,21.625000000,140.873507139),Vector3(84.816172538,18.600000000,158.095428599),52.],
	"mirror": [Vector3(52.328006099,21.625000000,168.598220675),Vector3(58.203840410,23.320000000,162.175707837),53.],
	"alley": [Vector3(54.534135180,21.625000000,162.958052728),Vector3(44.680580347,24.550000000,154.555055812),56.],
	"straight": [Vector3(32.996891084,21.625000000,190.487934979),Vector3(19.903867632,23.130000000,207.054622544),52.],
	"junction": [Vector3(39.827564081,21.625000000,183.303068493),Vector3(36.819063611,22.280000000,192.573264011),59.],
	"slope": [Vector3(37.679133929,21.625000000,188.045087882),Vector3(54.126907594,15.300000000,200.431033203),57.],
	"uphill": [Vector3(54.269919395,15.558000000,200.263857772),Vector3(42.039525914,20.140000000,191.485710172),48.],
	"roof": [Vector3(51.054851627,16.960000000,197.868813045),Vector3(44.844141566,14.820000000,211.282238430),46.],
	"descent": [Vector3(58.673236448,13.407000000,204.346552830),Vector3(75.591621703,8.490000000,219.951290584),56.],
	"green": [Vector3(63.556918756,10.780000000,209.406053509),Vector3(55.161371171,11.960000000,213.528295707),48.],
	"bend": [Vector3(73.441293026,5.288000000,219.388274969),Vector3(79.550204512,2.960000000,230.707201617),56.],
	"northpier": [Vector3(-520.3092,1.507,-338.8),Vector3(-506.,2.9,-338.8),64.],
	"quay": [Vector3(77.781020264,1.480000000,238.405616200),Vector3(77.205534184,4.140000000,228.833029519),58.],
	"water": [Vector3(75.553532961,1.480000000,241.040231981),Vector3(77.860065039,4.600000000,232.682911252),58.],
	"pan": [Vector3(68.564111255,8.000000000,214.321175407),Vector3(78.790316191,2.000000000,230.057147973),57.],
	"low": [Vector3(58.673236448,13.407000000,204.346552830),Vector3(75.591621703,8.490000000,219.951290584),56.],
	"shrine": [Vector3(-102.94,34.03,206.71),Vector3(-69.32,31.,323.53),50.5],
	"coastal": [Vector3(-53.81,4.19,211.4),Vector3(-50.2,5.64,225.),56.],
	"light": [Vector3(-52.1,3.38743,307.5),Vector3(-70.7514,10.1,324.147),58.],
	"tower": [Vector3(-65.3,4.53,317.32),Vector3(-69,10,323)],
	"arrival": [SPAWN,Vector3(-34,16,1)],
	"gate": [Vector3(37,2.06,-12.8),Vector3(51,6.3,4.8)],
	"cove": [Vector3(99,2.66,36.6),Vector3(74,3.2,31)],
	"boats": [Vector3(102,.84,-20.7),Vector3(58,2.2,-31),23.],
	"inlet": [Vector3(67.8,2.05,-3.42),Vector3(105,3.9,1.7),24.],
	"return": [Vector3(73,2.05,-2.7),Vector3(32,5.6,.33),28.],
	"across": [Vector3(78,2.05,-10.25),Vector3(109,3.5,15),46.],
	"park": [Vector3(76,2.06,-7),Vector3(44,5,10.7)]
}
const LANDMARKS := [
	["NorthRevival","res://assets/village/NorthRevival.glb",Vector3.ZERO],
	["OExtension","res://assets/village/OExtension.glb",Vector3.ZERO],
	["OShortcut","res://assets/village/OShortcut.glb",Vector3(-517.460642432,0.000000000,413.248398695)],
	["Seawall","res://assets/village/Seawall.glb",Vector3.ZERO],
	["SeawallFinish","res://assets/village/SeawallFinish.glb",Vector3.ZERO],
	["CapeForest","res://assets/village/CapeForest.glb",Vector3.ZERO],
	["CampusPoolWall", "res://assets/village/CampusPoolWall.glb", Vector3(-297.,26.4,-146.)],
	["LowerPoolLane", "res://assets/village/LowerPoolLane.glb", Vector3(-297.,26.4,-146.)],
	["CampusVerge", "res://assets/village/CampusVerge.glb", Vector3(-297.,26.4,-146.)],
	["CampusEntryGround", "res://assets/village/CampusEntryGround.glb", Vector3(-297.,26.4,-146.)],
	["GateNeighbors", "res://assets/village/GateNeighbors.glb",Vector3.ZERO],
	["VillageFinishes","res://assets/village/VillageFinishes.glb",Vector3.ZERO],
	["HillsideJoinery", "res://assets/village/HillsideJoinery.glb",Vector3.ZERO],
	["SchoolApproach", "res://assets/village/SchoolApproach.glb",Vector3.ZERO],
	["SchoolBanks", "res://assets/village/SchoolBanks.glb",Vector3.ZERO],
	["ShopGround","res://assets/village/ShopGround.glb",Vector3(-517.460642432,0.000000000,413.248398695)],
	["ShopRoute","res://assets/village/ShopRoute.glb",Vector3(-517.460642432,0.000000000,413.248398695)],
	["LittleShop","res://assets/village/LittleShop.glb",Vector3(18.960784932,3.200000000,252.307253352)],
	["LaneGrade", "res://assets/village/LaneGrade.glb",Vector3(-517.460642432,0.000000000,413.248398695)],
	["LaneUpper", "res://assets/village/LaneUpper.glb",Vector3(-517.460642432,0.000000000,413.248398695)],
	["LaneLower", "res://assets/village/LaneLower.glb",Vector3(-517.460642432,0.000000000,413.248398695)],
	["LaneHamlet", "res://assets/village/LaneHamlet.glb",Vector3(-517.460642432,0.000000000,413.248398695)],
	["LaneWharf","res://assets/village/LaneWharf.glb",Vector3(-517.460642432,0.000000000,413.248398695)],
	["A01_Port", "res://assets/landmarks/berth.glb", PORT_ORIGIN],
	["A02_Kato", "res://assets/village/KatoResidence.glb", Vector3(-105.0, 18.75, -22.0)],
	["A04_Lighthouse", "res://assets/village/CapeLight.glb", Vector3(-66, 4.5, 322)],
	["C05_Shrine", "res://assets/village/CapeWorks.glb",Vector3.ZERO],
	["AnimeTerrainDressing", "res://assets/village/AnimeTerrainDressing.glb", Vector3.ZERO],
	["KamomeCove", "res://assets/village/KamomeCove.glb", Vector3(-212.00000,0.00000,146.00000)],
	["SouthReach", "res://assets/village/SouthReach.glb", Vector3.ZERO],
	["PortHillsideAlleys", "res://assets/village/PortHillsideAlleys.glb", Vector3.ZERO]
]

@onready var landmark_root: Node3D = $Landmarks
@onready var roadside: Node3D = $Roadside

func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var capture_path := ""
	var capture_port_only := false
	for arg in args:
		if arg == "--port-only":
			capture_port_only = true
		if arg.begins_with("--capture="):
			capture_path = arg.trim_prefix("--capture=")
	var terrain := _asset("res://assets/village/ground.glb")
	if terrain == null:
		terrain = _asset("res://assets/terrain/island_blockout.glb")
	if terrain != null:
		terrain.name = "IslandTerrain"
		var pond_mat := ShaderMaterial.new()
		pond_mat.shader = preload("res://lighting/inland_water.gdshader")
		for pond in terrain.find_children("Pond*", "MeshInstance3D", true, false):
			pond.material_override = pond_mat
			# Keep the thin reservoir mesh visible when facing back across its shore.
			if pond.name == &"Pond0":pond.extra_cull_margin=1.25
			pond.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		# Road ribbons sit just above continuous terrain; casting their own
		# millimetre-scale shadows would create a dark zipper at the junctions.
		var concrete := ShaderMaterial.new()
		concrete.shader = preload("res://lighting/concrete_walk.gdshader")
		var rural_lane := ShaderMaterial.new()
		rural_lane.shader = preload("res://lighting/rural_island_lane.gdshader")
		var rural_roads := ["CountryRoad", "ValleyRoad", "ValleyNorth", "SchoolRoad", "JettyLane", "CapeRoad", "SchoolLane", "WestRoad", "MarketStreet", "VillageStreet", "BeachRoad", "ForestPass", "ReservoirWalk"]
		var footways: Dictionary = preload("res://assets/village/footways.json").data
		var roads := ["IslandRingRoad", "HeadlandFootpath", "PortRingConnector", "HarborLane0", "HarborLane1", "HarborLane2"]
		roads.append_array(preload("res://assets/village/terrain_contract.json").data.trails.keys())
		for road in roads:
			var ribbon := terrain.find_child(road, true, false) as MeshInstance3D
			if ribbon != null:
				if road in rural_roads:
					ribbon.material_override = rural_lane
				elif footways.has(road):
					ribbon.material_override = concrete
				ribbon.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				ribbon.lod_bias = 256.0
		preload("res://scripts/woodland_street.gd").seating(terrain)
		add_child(terrain)
	else:
		push_warning("P1: missing terrain export.")
	var lighting := _asset("res://lighting/summer_daylight.tscn")
	if lighting != null:
		lighting.name = "SummerDaylight"
		add_child(lighting)
	else:
		_fallback_environment()
	for item in LANDMARKS:
		var node := _asset(item[1])
		if node == null:
			push_warning("P1: missing " + String(item[1]))
			continue
		node.name = item[0]
		node.position = item[2]
		if item[0] in ["A04_Lighthouse","LittleShop"]:
			node.rotation.y = PI
		if item[0] in ["LaneGrade", "LaneUpper", "LaneLower", "LaneHamlet", "LaneWharf", "ShopGround", "ShopRoute", "LittleShop", "OShortcut"]:
			node.rotation.y -= 2.278451355
		if item[0] in ["A02_Kato", "AnimeTerrainDressing", "KamomeCove", "PortHillsideAlleys"]:
			preload("res://scripts/anime_landmarks.gd").dress(node)
		if item[0]=="KamomeCove":preload("res://scripts/forest_rill.gd").mount(node)
		if item[0]=="KamomeCove":preload("res://scripts/entry_wash.gd").mount(node)
		if item[0]=="SouthReach":preload("res://scripts/south_reach.gd").mount(node)
		if item[0] == "A04_Lighthouse":
			var lh_in := _asset("res://assets/village/LighthouseInterior.glb")
			if lh_in != null:
				for old_k in ["KeeperAnnex","KeeperAnnexAshlar","KeeperAnnexDoor","KeeperAnnexWindows","AnnexEndWindows","LighthouseDoor","LighthousePlinth","TowerAjiMasonry","TowerMortarCore","TowerCornice","LanternDrum","LanternCornice"]:
					var m_old := node.find_child(old_k, true, false) as Node3D
					if m_old:
						m_old.hide()
				for body in node.find_children("*", "StaticBody3D", true, false):
					if body.name in ["KeeperAnnexSolid", "KeeperAnnexSolid-colonly", "KeeperAnnexDoorStep", "KeeperAnnexDoorStep-colonly", "LighthouseTower", "LighthouseTower-colonly", "LighthouseDoorStep", "LighthouseDoorStep-colonly"]:
						body.queue_free()
				lh_in.name = "LighthouseInterior"
				preload("res://scripts/anime_landmarks.gd").dress(lh_in)
				node.add_child(lh_in)
		if item[0] == "A01_Port":
			node.rotation.y = PORT_YAW
			if "--vacant" in args:
				var ferry := node.get_node("BerthedFerry")
				ferry.free()
				_close_boarding_gate()
		if item[0]=="C05_Shrine":
			# Retain the original three sculpted branch structures and their
			# solid trunks, and keep the native beach ramp below the new skin.
			if landmark_root.has_node("CapeForest"):
				for key in ["LanternBeach","RampToe","BayThicket","BayLeaves"]:
					var old_skin:=node.find_child(key,true,false) as MeshInstance3D
					if old_skin:old_skin.hide()
			var concrete := ShaderMaterial.new()
			concrete.shader=preload("res://lighting/sea_wall.gdshader")
			node.find_child("Revetment",true,false).material_override=concrete
			for part in node.find_children("*","MeshInstance3D",true,false):
				part.lod_bias=12.0
			# Upgrade the ONE canonical hilltop shrine Haiden & courtyard with anime karahafu + walkable Inner Sanctuary
			var hall_scene := _asset("res://assets/village/CapeShrineHall.glb")
			if hall_scene != null:
				for old_key in ["Haiden","Pillars","Cap","Lattice","Sill","ShrineRoof","Saisen","Bell","BellRope","Step","Torii","Kasagi","Nuki","Plaque","Shimenawa","Shide","StoneBase","Toro"]:
					var old_mesh := node.find_child(old_key, true, false) as Node3D
					if old_mesh:
						old_mesh.hide()
				for body in node.find_children("*", "StaticBody3D", true, false):
					var bn := String(body.name)
					if bn.begins_with("Haiden") or bn.begins_with("Saisen") or bn in ["Lamp", "Lamp-colonly"]:
						body.queue_free()
					elif bn.begins_with("@StaticBody3D@"):
						var cs := body.find_child("*", true, false) as CollisionShape3D
						if cs != null and cs.shape is ConcavePolygonShape3D:
							var faces := (cs.shape as ConcavePolygonShape3D).get_faces()
							if faces.size() > 0 and faces[0].y > 30.0:
								body.queue_free()
				hall_scene.name = "CapeShrineHall"
				hall_scene.position = Vector3(-102.0, 34.0, 210.0)
				hall_scene.rotation.y = atan2(0.2766211197136957, 0.9609790612330433)
				preload("res://scripts/anime_landmarks.gd").dress(hall_scene)
				hall_scene.add_child(preload("res://scripts/shrine_lattice.gd").new())
				node.add_child(hall_scene)
		if item[0] in ["LaneGrade","LaneUpper","LaneLower","LaneHamlet","LaneWharf"]:
			var planting:=ShaderMaterial.new()
			planting.shader=preload("res://lighting/lane_foliage.gdshader")
			for part in node.find_children("*","MeshInstance3D",true,false):
				part.lod_bias=12.0
				if part.name in ["Canopy","CrownNear","CrownWoodland"]:
					part.material_override=planting
				elif part.name not in ["LaneSoil","LaneConcrete","HamGardens","Climbers","BendGrass"]:
					var paint:=ShaderMaterial.new()
					paint.shader=preload("res://lighting/o_lane_paint.gdshader")
					var surface:=0
					if part.name in ["TileBays","HamRidges","CeramicRidges","WharfTiles"]:
						surface=1
					elif part.name in ["VillageWalls","StoneGate","HamStones","CourtVein","WharfStone","WharfPath","CastDiamond","InclineGranite"]:
						surface=2
					elif part.name in ["CrashBarrier","WhiteSteelUprights","PressedSteelW"]:
						surface=3
					elif part.name in ["Windows","HamGlass","WharfGlass"]:
						surface=4
					elif part.name in ["SeaParapet","TideCoping","EmbankmentReturn","TerminalRopes","BreakwaterUtility"]:
						surface=5
					if part.name=="StoneGate":
						surface=7
					paint.set_shader_parameter("finish",surface)
					part.material_override=paint
					part.add_to_group("NorthPaint")
					if part.name in ["CourtVein","WharfPath"]:part.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			if item[0]=="LaneGrade":
				var bank:=ShaderMaterial.new()
				bank.shader=preload("res://lighting/o_lane_banks.gdshader")
				node.find_child("LaneSoil",true,false).material_override=bank
				var pavement:=ShaderMaterial.new()
				pavement.shader=preload("res://lighting/lane_concrete.gdshader")
				pavement.set_shader_parameter("ridge_links",true)
				var walk:=node.find_child("LaneConcrete",true,false) as MeshInstance3D
				walk.material_override=pavement
				walk.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if item[0]=="LowerPoolLane":
			node.rotation.y=PI
			preload("res://scripts/lower_pool_lane.gd").dress(node)
		if item[0]=="CampusPoolWall":
			node.rotation.y=PI
			preload("res://scripts/school_pool_wall.gd").dress(node)
		if item[0] in ["CampusVerge","CampusEntryGround"]:
			node.rotation.y=PI
			preload("res://scripts/school_approach.gd").dress_campus(node)
		if item[0] in ["SchoolApproach","SchoolBanks","HillsideJoinery","GateNeighbors","VillageFinishes"]:
			preload("res://scripts/school_approach.gd").dress(node)
		if item[0] in ["ShopGround","ShopRoute","LittleShop"]:
			preload("res://scripts/shore_shop.gd").dress(node)
			if item[0] == "LittleShop":
				var ls_in := _asset("res://assets/village/LittleShopInterior.glb")
				if ls_in != null:
					ls_in.name = "LittleShopInterior"
					preload("res://scripts/anime_landmarks.gd").dress(ls_in)
					node.add_child(ls_in)
		if item[0] in ["Seawall","SeawallFinish","CapeForest"]:preload("res://scripts/shore_finish.gd").dress(node)
		if item[0] in ["Seawall","A01_Port","C05_Shrine"]:preload("res://scripts/shore_finish.gd").dress_marina(node)
		if item[0] in ["NorthRevival","OExtension","OShortcut"]:
			preload("res://scripts/o_arrival.gd").dress(node)
		landmark_root.add_child(node)
	preload("res://scripts/cape_landing.gd").install(landmark_root,terrain)
	preload("res://scripts/village.gd").place(landmark_root)
	preload("res://scripts/harbor_ridge.gd").install(landmark_root)
	preload("res://scripts/living_collars.gd").install(landmark_root)
	preload("res://scripts/west_orchard.gd").mount(landmark_root)
	preload("res://scripts/site_repairs.gd").install(landmark_root)
	var clinic:=preload("res://scripts/west_clinic.gd").new()
	clinic.name="WestClinic"
	landmark_root.add_child(clinic)
	var verge := landmark_root.get_node("CampusVerge")
	var gate := preload("res://scripts/school_gate.gd").new()
	gate.name="SchoolGate"
	verge.add_child(gate)
	var signs := _asset("res://scenes/wayfinding/island_road_signs.tscn")
	if signs != null:
		signs.name = "IslandRoadSigns"
		add_child(signs)
	var atmosphere := preload("res://scripts/cape_light.gd").new()
	atmosphere.name = "CapeLight"
	add_child(atmosphere)
	var dressing := DRESSING.new()
	dressing.name = "RoadsideDressing"
	roadside.add_child(dressing)
	if capture_path.is_empty():
		var player := _asset("res://scenes/player/player.tscn")
		if player != null:
			player.name = "Player"
			player.position = SPAWN
			player.rotation.y = PORT_YAW
			for option in args:
				if option.begins_with("--harbor="):
					var key := option.trim_prefix("--harbor=")
					if QUAY_STARTS.has(key):
						var pose: Array = QUAY_STARTS[key]
						player.position = pose[0]
						# Some optional arrival shots are low (waist-height) takes.
						# The capsule never changes height or moves between shots.
						var height:float=pose[3] if pose.size()>3 else 1.65
						player.get_node("LookPivot").position.y=height
						var view: Vector3 = pose[1]-player.position-Vector3.UP*height
						player.rotation.y = atan2(-view.x,-view.z)
						player.get_node("LookPivot").rotation.x = atan2(view.y, Vector2(view.x,view.z).length())
						if pose.size() > 2:
							player.get_node("LookPivot/Camera3D").fov = pose[2]
			# Register the actual spawn as the safe landing point before _ready.
			add_child(player)
			var panorama := preload("res://scripts/island_overview.gd").new()
			panorama.name = "IslandOverview"
			add_child(panorama)
			var gallery := preload("res://scripts/cape_view.gd").new()
			gallery.name="CapeView"
			add_child(gallery)
			var climb:=preload("res://scripts/school_ascent.gd").new()
			climb.name="SchoolAscent"
			add_child(climb)
		else:
			var placeholder := Camera3D.new()
			placeholder.position = SPAWN + Vector3.UP * 1.65
			add_child(placeholder)
			placeholder.look_at(placeholder.position + ARRIVAL_FACING * 35.0)
			placeholder.make_current()
		if OS.has_feature("web") and JavaScriptBridge.get_interface("Kamome") != null and player != null:
			var browser := preload("res://scripts/kamome_web.gd").new()
			browser.name = "KamomeWeb"
			add_child(browser)
		elif DisplayServer.get_name() != "headless":
			_make_hud(player)
	else:
		_capture.call_deferred(capture_path, capture_port_only)

# Preserve the Port3 model and relative walking positions by a single rigid transform.
static func port3_to_port4(point: Vector3) -> Vector3:
	return PORT_ORIGIN + Basis(Vector3.UP, PORT_YAW) * (point - PORT3_ORIGIN)

func _asset(path: String) -> Node3D:
	if not ResourceLoader.exists(path):
		return null
	var packed := load(path) as PackedScene
	return packed.instantiate() as Node3D if packed else null


func _fallback_environment() -> void:
	var world := WorldEnvironment.new()
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.42, 0.70, 0.88)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.7, 0.78, 0.94)
	env.ambient_light_energy = 0.75
	world.environment = env
	add_child(world)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-55, -25, 0)
	sun.light_color = Color(1.0, 0.94, 0.80)
	sun.light_energy = 1.1
	sun.shadow_enabled = true
	add_child(sun)

func _make_hud(player: Node3D) -> void:
	var canvas := CanvasLayer.new()
	canvas.layer = 2
	var atlas := preload("res://scripts/island_atlas.gd").new()
	atlas.name = "IslandAtlas"
	atlas.player = player
	add_child(canvas)
	var chip := PanelContainer.new()
	chip.position = Vector2(20, 18)
	chip.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var panel := StyleBoxFlat.new()
	panel.bg_color = Color(0.08, 0.18, 0.21, 0.74)
	for edge in [SIDE_LEFT, SIDE_TOP, SIDE_RIGHT, SIDE_BOTTOM]:
		panel.set_content_margin(edge, 11)
	panel.set_corner_radius_all(10)
	chip.add_theme_stylebox_override("panel", panel)
	canvas.add_child(chip)
	canvas.add_child(atlas)
	var line := Label.new()
	line.text = _hint(player)
	line.add_theme_font_size_override("font_size", 15)
	line.add_theme_color_override("font_color", Color(0.95, 0.98, 1.0))
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	chip.add_child(line)
	if player != null and player.has_signal("photo_mode_changed"):
		player.photo_mode_changed.connect(func(enabled: bool): chip.visible = not enabled)
	if player != null and player.has_signal("fly_mode_changed"):
		player.fly_mode_changed.connect(func(_enabled:bool): line.text = _hint(player))
	var lens := get_node_or_null("CapeView")
	if lens != null:
		lens.view_changed.connect(func(_index:int): line.text = _hint(player))

func _hint(player:Node3D) -> String:
	var lens := get_node_or_null("CapeView")
	if lens and lens.active:
		if lens.index==9:
			return "Esc  Back to marina lawn     T  Light     M  Map     H  Photo"
		if lens.index==8:
			return "Esc  Return to the seawall     T  Light     M  Map     H  Photo"
		if lens.index==7:
			return "Esc  Return to school court     T  Light     M  Map     H  Photo"
		if lens.index==6:
			return "Esc  Back to pier     T  Light     M  Map     H  Photo"
		if lens.index>=3:
			return ("J  Next" if lens.index<5 else "J  Back") + "     Esc  Back     T  Light     M  Map     H  Photo"
		return ("L  Gallery" if lens.index == 1 else "L  Back") + "     Esc  Back     T  Light     M  Map     H  Photo"
	if player != null and player.get("is_flying"):
		return "WASD  Fly    Shift  Fast    Space / Ctrl  Up / Down    F  Walk    V  Island    L  Tower    J  Bay    T  Light    M  Map    H  Photo"
	return "WASD  Walk    Shift  Run    F  Fly    V  Island    L  Tower    J  Bay    T  Light    M  Map    H  Photo    Esc  Cursor"

func _capture(path: String, harbor_only: bool) -> void:
	if DisplayServer.get_name() == "headless":
		push_error("Capture requires a rendered Godot display; headless only tests physics.")
		get_tree().quit(2)
		return
	var err := DirAccess.make_dir_recursive_absolute(path)
	if err != OK:
		push_error("Cannot create capture directory: " + path)
		get_tree().quit(2)
		return
	var camera := Camera3D.new()
	camera.fov = 66
	camera.near = 0.08
	camera.far = 1100
	add_child(camera)
	camera.make_current()
	for _i in range(8):
		await get_tree().physics_frame
	var views: Array = [
		["00-port-spawn", SPAWN + Vector3.UP*1.65, SPAWN + Vector3.UP*1.65 + ARRIVAL_FACING*30.0, 65.0],
		["01-port-berth-to-stairs", port3_to_port4(Vector3(18.0, 3.65, 87.4)), port3_to_port4(Vector3(18.0, 6.0, 44.0)), 60.0],
		["02-port-stairs-to-sea", port3_to_port4(Vector3(18.0, 7.80, 38.5)), port3_to_port4(Vector3(19.5, 2.0, 82.0)), 60.0],
		["03-port-ferry-at-quay", port3_to_port4(Vector3(14.8, 3.65, 73.2)), port3_to_port4(Vector3(24.2, 4.1, 88.8)), 68.0],
		["04-port-boarding-gap", port3_to_port4(Vector3(19.9, 3.65, 87.4)), port3_to_port4(Vector3(25.9, 2.55, 87.6)), 60.0]
	]
	if not harbor_only:
		views.append_array([
			["05-kato", Vector3(-87.,32.55,-13.), Vector3(-113.,19.55,-25.), 66.0],
			["06-coast-road", Vector3(59,4.6,43), Vector3(32,3.8,38), 66.0],
			["07-lighthouse", Vector3(-52,4.98,306), Vector3(-69.32,9.,323.53), 56.0]
		])
	for entry in views:
		camera.fov = entry[3]
		camera.position = entry[1]
		camera.look_at(entry[2], Vector3.UP)
		for _frame in range(3):
			await RenderingServer.frame_post_draw
		var image := get_viewport().get_texture().get_image()
		if image == null or image.is_empty() or image.save_png(path.path_join(entry[0] + ".png")) != OK:
			push_error("Capture failed: " + entry[0])
			get_tree().quit(2)
			return
		print("CAPTURE ", entry[0], " ", image.get_size())
	get_tree().quit()


func _close_boarding_gate() -> void:
	# Departure state. With the ramp and its colliders gone, close the edge.
	var body := StaticBody3D.new()
	body.name = "ClosedBoardingGate"
	body.position = Vector3(43.7,2.57,5)
	var shape := BoxShape3D.new()
	shape.size = Vector3(.15,1.16,5.95)
	var barrier := CollisionShape3D.new()
	barrier.shape = shape
	body.add_child(barrier)
	for i in range(4):
		var rail := MeshInstance3D.new()
		var mesh := BoxMesh.new()
		mesh.size = Vector3(.11,.08,5.84) if i < 2 else Vector3(.12,1.16,.12)
		rail.mesh = mesh
		rail.position = Vector3(0,.54-.59*i,0) if i < 2 else Vector3(0,0,2.89 if i==2 else -2.89)
		body.add_child(rail)
	add_child(body)
