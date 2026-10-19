"""Check actual GLB animation payloads, names, morphs, skins and neutral endpoints."""
from pathlib import Path
import json
import struct
import numpy as np

OUT=Path('/home/ryo/meme-proj/otis/output')
path=OUT/'OTIS_actions.glb'
raw=path.read_bytes()
magic,version,length=struct.unpack_from('<4sII',raw)
assert magic==b'glTF' and version==2 and length==len(raw)
offset=12
chunks={}
while offset<len(raw):
    size,kind=struct.unpack_from('<II',raw,offset)
    chunks[kind]=raw[offset+8:offset+8+size]
    offset+=8+size
doc=json.loads(chunks[0x4e4f534a])
binary=chunks[0x004e4942]
DTYPES={5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'}
WIDTH={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}


def read(index):
    item=doc['accessors'][index]
    dtype=np.dtype(DTYPES[item['componentType']])
    width=WIDTH[item['type']]
    result=np.zeros((item['count'],width),dtype=dtype)
    if 'bufferView' in item:
        view=doc['bufferViews'][item['bufferView']]
        start=view.get('byteOffset',0)+item.get('byteOffset',0)
        stride=view.get('byteStride',width*dtype.itemsize)
        result=np.ndarray(result.shape,dtype,buffer=binary,offset=start,strides=(stride,dtype.itemsize)).copy()
    if 'sparse' in item:
        sparse=item['sparse']
        idx=sparse['indices'];values=sparse['values']
        iv=doc['bufferViews'][idx['bufferView']];vv=doc['bufferViews'][values['bufferView']]
        indices=np.frombuffer(binary,dtype=DTYPES[idx['componentType']],count=sparse['count'],offset=iv.get('byteOffset',0)+idx.get('byteOffset',0))
        data=np.frombuffer(binary,dtype=dtype,count=sparse['count']*width,offset=vv.get('byteOffset',0)+values.get('byteOffset',0)).reshape(-1,width)
        result[indices]=data
    assert np.isfinite(result).all(),index
    return result


expected={'OTIS_IDLE':6,'OTIS_TONGUE_OUT':2,'OTIS_BLINK':.4,'OTIS_BODY_JIGGLE':1.3,
          'OTIS_SAD':2.4,'OTIS_RAGE':2,'OTIS_LOOK_LEFT':1.8,'OTIS_LOOK_RIGHT':1.8,
          'OTIS_SMALL_BOUNCE':1.3,'OTIS_TAIL_WIGGLE':1.6}
assert {a['name'] for a in doc['animations']}==set(expected)
assert len(doc['animations'])==10
assert doc.get('skins') and doc.get('meshes')
assert not doc.get('cameras')
assert 'KHR_lights_punctual' not in doc.get('extensions',{})
assert all(not n.get('name','').startswith(('REFERENCE','OTIS_CAMERA','OTIS_Studio','Cube')) for n in doc['nodes'])
rows=[]
for animation in doc['animations']:
    name=animation['name']
    duration=0
    varying=[]
    for channel in animation['channels']:
        sampler=animation['samplers'][channel['sampler']]
        times=read(sampler['input']).ravel()
        values=read(sampler['output'])
        assert abs(times[0])<1e-5,(name,times[0])
        assert np.all(np.diff(times)>0),(name,'non-increasing times')
        duration=max(duration,float(times[-1]))
        target=channel['target']
        if target['path']=='weights':
            mesh=doc['meshes'][doc['nodes'][target['node']]['mesh']]
            count=len(mesh['primitives'][0]['targets'])
            values=values.reshape(len(times),count)
        if sampler.get('interpolation')=='CUBICSPLINE':
            values=values.reshape(len(times),3,-1)[:,1,:]
        if target['path']=='rotation':
            assert np.isclose(abs(np.dot(values[0],values[-1])),1,atol=1e-5),(name,target)
        else:
            assert np.allclose(values[0],values[-1],atol=1e-5),(name,target)
        if np.max(np.ptp(values,axis=0))>1e-5:
            varying.append({'node':doc['nodes'][target['node']]['name'],'path':target['path']})
    assert varying,name
    assert abs(duration-expected[name])<1e-4,(name,duration)
    if name in ('OTIS_IDLE','OTIS_BLINK','OTIS_TONGUE_OUT','OTIS_SAD','OTIS_RAGE'):
        assert any(c['path']=='weights' for c in varying),(name,'missing facial animation')
    if name=='OTIS_TONGUE_OUT':
        assert any(c['node']=='OTIS_Tongue' for c in varying),'missing tongue animation'
    rows.append({'name':name,'seconds':duration,'channels':len(animation['channels']),'varying_channels':varying,'neutral_endpoints':True})
vertex_counts={}
for node in doc['nodes']:
    if 'mesh' not in node:
        continue
    assert 'skin' in node,node['name']
    mesh=doc['meshes'][node['mesh']]
    vertex_counts[node['name']]=sum(len(read(p['attributes']['POSITION'])) for p in mesh['primitives'])
    for primitive in mesh['primitives']:
        assert {'POSITION','NORMAL','JOINTS_0','WEIGHTS_0'}<=primitive['attributes'].keys()
        weights=read(primitive['attributes']['WEIGHTS_0'])
        if doc['accessors'][primitive['attributes']['WEIGHTS_0']]['componentType']==5126:
            assert np.allclose(weights.sum(axis=1),1,atol=.002)
        assert np.max(read(primitive['indices']))<len(read(primitive['attributes']['POSITION']))
assert any('normalTexture' in m for m in doc['materials']),'missing baked skin pores'
assert doc.get('images') and all('bufferView' in image for image in doc['images'])
report={'file':str(path),'bytes':len(raw),'animations':rows,'vertex_counts':vertex_counts,
        'skin_count':len(doc['skins']),'embedded_images':len(doc['images']),
        'no_studio_or_reference_objects':True}
(OUT/'actions-glb-validation.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
