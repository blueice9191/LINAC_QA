from pathlib import Path
from hashlib import sha256
from collections import Counter
import json
import pydicom
ROOT=Path(__file__).resolve().parents[2];SOURCE=ROOT/'DICOM';OUT=ROOT/'output/dicom_pilot'
KEYS=['Modality','SOPClassUID','SeriesInstanceUID','StudyInstanceUID','StudyDescription','SeriesDescription','ProtocolName','RTImageLabel','RTImageName','RTImageDescription','ImageComments','AcquisitionDate','AcquisitionTime','ContentDate','ContentTime','GantryAngle','BeamLimitingDeviceAngle','PatientSupportAngle','RadiationMachineName','Manufacturer','ManufacturerModelName','Rows','Columns','NumberOfFrames','PixelSpacing','ImagePlanePixelSpacing','RTImageSID','RadiationMachineSAD','KVP','MetersetExposure','InstanceNumber','SliceThickness','ImagePositionPatient','ImageOrientationPatient','PhotometricInterpretation']
def safe(value):
    if isinstance(value,(list,tuple,pydicom.multival.MultiValue)):return [safe(v) for v in value]
    return str(value)
rows=[]
for i,path in enumerate(sorted(SOURCE.rglob('*'))):
    if not path.is_file():continue
    data=path.read_bytes();row={'id':f'IMG{len(rows)+1:03}','path':path.relative_to(SOURCE).as_posix(),'size':len(data),'sha256':sha256(data).hexdigest()}
    try:
        ds=pydicom.dcmread(path,stop_before_pixels=True)
        row['metadata']={key:safe(ds.get(key)) for key in KEYS if key in ds}
        row['identifier_tags_present']=[key for key in ['PatientName','PatientID','PatientBirthDate'] if key in ds]
        row['beam_devices']=[]
        for element in ds.iterall():
            if element.keyword in ['RTBeamLimitingDeviceType','NumberOfLeafJawPairs','LeafPositionBoundaries','LeafJawPositions','RadiationMachineName']:
                row['beam_devices'].append({'tag':element.keyword,'value':safe(element.value)})
    except Exception as exc:row['error']=type(exc).__name__+': '+str(exc)
    rows.append(row)
OUT.mkdir(parents=True,exist_ok=True);(OUT/'inventory.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
print('Files:',len(rows),'Modalities:',dict(Counter(r.get('metadata',{}).get('Modality','error') for r in rows)))
for row in rows:
    m=row.get('metadata',{}); print(row['id'],row['path'].split('/')[0],m.get('Modality'),m.get('Rows'),m.get('Columns'),'G='+m.get('GantryAngle','?'),' | '.join(m.get(k,'') for k in ['RTImageLabel','RTImageName','SeriesDescription','ProtocolName','RTImageDescription']))
