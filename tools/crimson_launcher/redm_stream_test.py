import os
import tempfile
import urllib.request
import struct
from google.protobuf import descriptor_pb2, message_factory
import grpc_tools.protoc
import importlib.util

PLAYER_PROTO = '''
syntax = "proto3";
message Player { string name = 1; repeated string identifiers = 2; string endpoint = 3; int32 ping = 4; int32 id = 5; }
message ServerData { int32 svMaxclients = 1; int32 clients = 2; int32 protocol = 3; string hostname = 4; string gametype = 5; string mapname = 6; repeated string resources = 8; string server = 9; repeated Player players = 10; int32 iconVersion = 11; map<string, string> vars = 12; bool enhancedHostSupport = 16; int32 upvotePower = 17; repeated string connectEndPoints = 18; int32 burstPower = 19; }
message Server { string EndPoint = 1; ServerData Data = 2; }
'''

fd, proto_path = tempfile.mkstemp(suffix='.proto')
with os.fdopen(fd, 'w') as f:
    f.write(PLAYER_PROTO)
out_dir = tempfile.mkdtemp()
grpc_tools.protoc.main(['grpc_tools.protoc', f'-I{tempfile.gettempdir()}', f'--python_out={out_dir}', proto_path])
base = os.path.splitext(os.path.basename(proto_path))[0]
module_name = base + '_pb2'
spec = importlib.util.spec_from_file_location(module_name, os.path.join(out_dir, module_name + '.py'))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
Server = mod.Server

req = urllib.request.Request('https://frontend.cfx-services.net/api/servers/streamRedir/', headers={
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    'Origin': 'https://servers.fivem.net',
    'Referer': 'https://servers.fivem.net/',
    'Accept': '*/*',
})
r = urllib.request.urlopen(req, timeout=30)
rdr3 = []
gta5enhanced = []
for _ in range(50000):
    hdr = r.read(4)
    if len(hdr) < 4:
        break
    length = struct.unpack('<I', hdr)[0]
    msg = Server.FromString(r.read(length))
    data = msg.Data
    gamename = data.vars.get('gamename')
    entry = {
        'endpoint': msg.EndPoint,
        'hostname': data.hostname,
        'clients': data.clients,
        'max_clients': data.svMaxclients,
        'gametype': data.gametype,
        'mapname': data.mapname,
        'connect': list(data.connectEndPoints),
        'players': [p.name for p in data.players],
        'vars': dict(data.vars),
    }
    if gamename == 'rdr3' and len(rdr3) < 20:
        rdr3.append(entry)
    if gamename == 'gta5enhanced' and len(gta5enhanced) < 20:
        gta5enhanced.append(entry)

print('rdr3 sample:')
for s in rdr3[:10]:
    print(s['endpoint'], '|', s['hostname'][:60], '|', s['clients'], '/', s['max_clients'], '|', s['connect'])
print('gta5enhanced sample:')
for s in gta5enhanced[:10]:
    print(s['endpoint'], '|', s['hostname'][:60], '|', s['clients'], '/', s['max_clients'], '|', s['connect'])
