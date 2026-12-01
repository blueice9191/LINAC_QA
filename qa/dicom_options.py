"""Stable public configuration keys; no optional analysis imports in Django."""
MLC = [('millennium120','Millennium 120 MLC'),('hd120','HD 120 MLC'),('agility160','Agility 160 MLC'),('synergy80','Synergy 80 MLC')]
MV = [('qc3','Standard Imaging (Pips Pro) QC-3 Phantom'),('lasvegas','Las Vegas phantom'),('elekta','Elekta Las Vegas'),('mc2mv','Doselab MC2 MV'),('sncmv','SNC MV'),('ptw','PTW EPID QC')]
KV = [('qckv','Standard Imaging (Pips Pro) QC-kV phantom'),('leeds','Leeds TOR 18'),('mc2kv','Doselab MC2 kV'),('snckv','SNC kV')]
LIGHT = [('fc2','Standard Imaging FC-2 phantom'),('other','Other (not supported yet)')]
CBCT = [('604','CatPhan 604'),('504','CatPhan 504')]
CHOICES = dict(mlc=MLC,mv=MV,kv=KV,light=LIGHT,cbct=CBCT)
DEFAULTS = dict(mv='qc3',kv='qckv',light='fc2',cbct='604')
PLANAR_CLASSES = dict(qc3='StandardImagingQC3',lasvegas='LasVegas',elekta='ElektaLasVegas',mc2mv='DoselabMC2MV',sncmv='SNCMV',ptw='PTWEPIDQC',qckv='StandardImagingQCkV',leeds='LeedsTOR',mc2kv='DoselabMC2kV',snckv='SNCkV')

# Picket-fence geometry: counts are opposing leaf pairs, widths are mm at isocenter.
PF_MLC_ENUMS = {'millennium120':'MILLENNIUM','hd120':'HD_MILLENNIUM','agility160':'AGILITY','synergy80':'MLCI'}
