import json, os, hashlib, getpass
from web3 import Web3
w = Web3(Web3.HTTPProvider('https://sepolia.base.org'))
abi = json.load(open(os.path.expanduser('~/abi_local.json')))['abi']
addr = '0x9B2CB3c8762A6a5AE14df6a50F617984892795d5'
c = w.eth.contract(address=addr, abi=abi)
d = json.load(open('docs/evidencia-solfeggio/ARKHE-0001-PQC.json'))
h = d['hash_bloque']
h = '0x' + h if not h.startswith('0x') else h
f = d['firma_hex']
fh = '0x' + hashlib.sha256(bytes.fromhex(f)).hexdigest()
uri = 'ARKHE-0001-PQC.json'
dep = '0x2e024dBbfc47623E2A8FA3B08cb9D908E46C020C'
bal = w.eth.get_balance(dep)
print('existe', c.functions.existe(h).call())
print('balance', bal)
need = 1000000000000000
if bal < need:
    print('LIMON falta faucet')
else:
    key = getpass.getpass('clave deployer: ')
    acct = w.eth.account.from_key(key)
    print('cuenta', acct.address)
    tx = c.functions.registrar(h, fh, uri).build_transaction({'from': dep, 'value': need, 'nonce': w.eth.get_transaction_count(dep), 'gas': 200000, 'gasPrice': w.eth.gas_price, 'chainId': 84532})
    signed = w.eth.account.sign_transaction(tx, key)
    txh = w.eth.send_raw_transaction(signed.raw_transaction)
    print('tx', txh.hex())
