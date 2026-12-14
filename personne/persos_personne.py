"""Distribution de PERSONNE : style adulte, chacun avec une signature visuelle."""
import persos as PS
# Lucie : couturière, longs cheveux, mètre ruban autour du cou, gilet usé
PS.CAST['lucie'] = dict(peau='#E8C0A0', cheveux=('#5A3A26', 'longs'), haut=('#8A7A9A', 'gilet', '#F2EADC'), bas=('#4A4A5A', 'jupe'),
                        chaussures='#4A3A2E', largeur=0.3, tete=0.15, tk=0.66, cils=True, iris='#4A7A5A', levres='#B06060', metre=True)
# Le petit : boucles brunes, l'écharpe rouge tricotée par sa mère (il la gardera toute sa vie)
PS.CAST['petit'] = dict(peau='#D8A888', cheveux=('#2A1A12', 'boucles'), haut=('#5A6A7A', 'cire', '#4A5866'), bas=('#3A4458', 'pantalon'),
                        chaussures='#5A4030', largeur=0.32, tete=0.17, tk=0.8, iris='#4A7A5A', echarpe='#C2353A')
# Enzo : fils de riche, cheveux plaqués, blazer à blason
PS.CAST['enzo_p'] = dict(peau='#F2D2BC', cheveux=('#E0B850', 'plaque'), haut=('#1E2A5A', 'cire', '#16204A'), bas=('#C8B890', 'pantalon'),
                         chaussures='#2A1A12', largeur=0.33, tete=0.17, tk=0.8, iris='#3A6AA8', blason=True)
# Le vieil homme : le petit, 80 ans plus tard — même écharpe rouge, lunettes rondes
PS.CAST['vieux'] = dict(peau='#D8A888', cheveux=('#E8E4DC', 'boucles'), haut=('#7A5A44', 'gilet', '#E8E0D0'), bas=('#4A4A55', 'pantalon'),
                        chaussures='#3A2E26', largeur=0.32, tete=0.15, tk=0.66, iris='#4A7A5A', rides=True, echarpe='#C2353A', lunettes='#3A2A20')
# Enzo vieux : long manteau sombre, canne, cheveux blancs plaqués
PS.CAST['enzo_v'] = dict(peau='#ECCDB6', cheveux=('#D8D4CC', 'plaque'), haut=('#2A2A3A', 'cire', '#1E1E2C'), bas=('#2A2A3A', 'pantalon'),
                         chaussures='#1A1A1A', largeur=0.33, tete=0.15, tk=0.66, iris='#3A6AA8', rides=True, canne=True)
