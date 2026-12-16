import json, os, sys, hashlib, getpass
from web3 import Web3
w = Web3(Web3.HTTPProvider('https://sepolia.base.org'))
abi_path = 'abi_min_backup.json' if os.path.exists('abi_min_backup.json') else os.path.expanduser('~/abi_local.json')
abi = json.load(open(abi_path))['abi']
addr = '0x9B2CB3c8762A6a5AE14df6a50F617984892795d5'
c = w.eth.contract(address=addr, abi=abi)
if len(sys.argv) < 2:
    print('USO: python3 docs/evidencia-solfeggio/sellar.py ARKHE-0001-PQC.json')
    sys.exit(1)
coin = sys.argv[1]
ruta = coin if '/' in coin else f'docs/evidencia-solfeggio/{coin}'
d = json.load(open(ruta))
h = d['hash_bloque']
h = '0x' + h if not h.startswith('0x') else h
f = d['firma_hex']
fh = '0x' + hashlib.sha256(bytes.fromhex(f)).hexdigest()
uri = os.path.basename(coin)
dep = '0x2e024dBbfc47623E2A8FA3B08cb9D908E46C020C'
bal = w.eth.get_balance(dep)
ex = c.functions.existe(h).call()
print('existe', ex)
if ex:
    print('YA EXISTE, abort, no se envia tx')
    sys.exit(0)
print('balance', bal)
need = 1000000000000000
gas_limit = 200000
gas_cost = gas_limit * w.eth.gas_price
need_total = need + gas_cost
print('need_total', need_total, 'gas_cost', gas_cost)
if bal < need_total:
    print('LIMON falta faucet')
    sys.exit(0)
key = getpass.getpass('clave deployer: ')
acct = w.eth.account.from_key(key)
print('cuenta', acct.address)
if acct.address.lower() != dep.lower():
    print('LIMON cuenta != deployer, abort')
    sys.exit(1)
tx = c.functions.registrar(h, fh, uri).build_transaction({'from': dep, 'value': need, 'nonce': w.eth.get_transaction_count(dep), 'gas': gas_limit, 'gasPrice': w.eth.gas_price, 'chainId': 84532})
signed = w.eth.account.sign_transaction(tx, key)
txh = w.eth.send_raw_transaction(signed.raw_transaction)
print('tx', txh.hex())
