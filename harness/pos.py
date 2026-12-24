"""Hand-written positive set, loaded by bench.py as ``POS``.

External positive set: established mechanistic relationships between DISTINCT rare
diseases with DIFFERENT causative genes, written from domain knowledge WITHOUT
consulting DisMech term overlap.

Each row holds the two diseases, the shared mechanism and a tag. The diseases of the pairs
tagged ``contaminated`` are excluded from the held-out set.
"""

POS = [
 ("Hurler syndrome","Hunter syndrome","glycosaminoglycan degradation","clean"),
 ("Tay-Sachs disease","Sandhoff disease","GM2 ganglioside catabolism","clean"),
 ("Fabry disease","Gaucher disease","lysosomal sphingolipid catabolism","clean"),
 ("Niemann-Pick disease type A","Niemann-Pick disease type C","lysosomal lipid storage","clean"),
 ("Krabbe disease","Metachromatic leukodystrophy","sphingolipid catabolism / myelin","clean"),
 ("Pompe disease","Danon disease","lysosomal glycogen and autophagy","clean"),
 ("X-linked adrenoleukodystrophy","Zellweger syndrome","peroxisomal function","clean"),
 ("Refsum disease","Rhizomelic chondrodysplasia punctata","peroxisomal alpha-oxidation","clean"),
 ("Ornithine transcarbamylase deficiency","Citrullinemia type I","urea cycle","clean"),
 ("Argininosuccinic aciduria","Carbamoyl phosphate synthetase I deficiency","urea cycle","clean"),
 ("MELAS","MERRF","mitochondrial tRNA / OXPHOS","clean"),
 ("Acute intermittent porphyria","Variegate porphyria","heme biosynthesis","clean"),
 ("Osteogenesis imperfecta","Ehlers-Danlos syndrome","collagen biosynthesis","clean"),
 ("Marfan syndrome","Loeys-Dietz syndrome","TGF-beta signalling / ECM","clean"),
 ("Xeroderma pigmentosum","Cockayne syndrome","nucleotide excision repair","clean"),
 ("Fanconi anemia","Bloom syndrome","DNA damage response / genome stability","clean"),
 ("Ataxia-telangiectasia","Nijmegen breakage syndrome","double-strand break repair","clean"),
 ("Bardet-Biedl syndrome","Joubert syndrome","ciliary function","clean"),
 ("Senior-Loken syndrome","Nephronophthisis","ciliary function","contaminated"),
 ("Brugada syndrome","Long QT syndrome","cardiac ion channel","clean"),
 ("Dravet syndrome","Genetic epilepsy with febrile seizures plus","neuronal sodium channel","clean"),
 ("Atypical hemolytic uremic syndrome","Paroxysmal nocturnal hemoglobinuria","complement regulation","clean"),
 ("Chediak-Higashi syndrome","Griscelli syndrome","lysosome-related organelle trafficking","clean"),
 ("Noonan syndrome","Costello syndrome","RAS/MAPK signalling","clean"),
 ("Cardiofaciocutaneous syndrome","Noonan syndrome","RAS/MAPK signalling","clean"),
 ("Dyskeratosis congenita","Idiopathic pulmonary fibrosis","telomere maintenance","clean"),
 ("Duchenne muscular dystrophy","Limb-girdle muscular dystrophy","dystrophin-glycoprotein complex","clean"),
 ("Menkes disease","Wilson disease","copper transport","contaminated"),
 ("Methylmalonic acidemia","Propionic acidemia","mitochondrial organic acid metabolism","contaminated"),
 ("Alpha thalassemia","Beta thalassemia","hemoglobin biosynthesis","contaminated"),
 ("Phenylketonuria","Tetrahydrobiopterin deficiency","pterin cofactor / aromatic amino acid","contaminated"),
 ("Homocystinuria","Methylmalonic acidemia with homocystinuria","methionine/cobalamin metabolism","clean"),
 ("Biotinidase deficiency","Holocarboxylase synthetase deficiency","biotin cycle","contaminated"),
 ("Wolman disease","Familial hypercholesterolemia","lysosomal / lipoprotein cholesterol handling","clean"),
 ("Hereditary spastic paraplegia","Amyotrophic lateral sclerosis","axonal transport / corticospinal","clean"),
 ("Spinal muscular atrophy","Charcot-Marie-Tooth disease","motor neuron / peripheral nerve","clean"),
]
