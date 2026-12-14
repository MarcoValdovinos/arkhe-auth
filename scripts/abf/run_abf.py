import argparse, json, numpy as np, os, sys
sys.path.insert(0, ".")
from src.arkhe.abf.core import estimate_T, choose_next_delta, propagate_bridge, trapezium_increment

p = argparse.ArgumentParser()
p.add_argument("--mode", choices=["online","offline","pilot"], default="online")
p.add_argument("--zeta", type=float, default=0.4)
p.add_argument("--N", type=int, default=1000)
p.add_argument("--C", type=int, default=4)
p.add_argument("--a0", type=float, default=0.3)
p.add_argument("--mesh", type=str, default="")
p.add_argument("--out", type=str, default="")
p.add_argument("--pilot-N", type=int, default=200)
args = p.parse_args()

np.random.seed(42)
d = 6
C = args.C
N = args.N if args.mode != "pilot" else args.pilot_N

# 1. Precondicionadores Lambda_c = Qhat_c simulado para arkhe-auth
Qs = [np.eye(d)*(0.5+i*0.2) for i in range(C)]
Lambdas = Qs
Lambda_bar = np.linalg.inv(sum(np.linalg.inv(L) for L in Lambdas))

# 2. Estima T por bisección
E_q = np.random.gamma(3, 0.5, size=200)
That = estimate_T(E_q, a0=args.a0)

# 3. Partículas iniciales
thetas = [np.random.randn(N,d)*np.sqrt(np.diag(Qs[c])[0]) for c in range(C)]
phi_prev = sum(np.sum(thetas[c]**2, axis=1)*0.1 for c in range(C))
logw = np.zeros(N)
t = 0.0; mesh = []; cess_hist = []
Delta = 0.0039; step = 0

fixed_mesh = None
if args.mode == "offline":
    with open(args.mesh) as f:
        fixed_mesh = json.load(f)["mesh"]

while t < That - 1e-9:
    Delta = min(Delta, That - t)
    mesh.append(float(Delta))
    alpha = (That-(t+Delta))/(That-t) if That > t else 0
    new_thetas = []
    for c in range(C):
        centre = np.mean([thetas[k] for k in range(C)], axis=0)
        chi = np.random.randn(N,d); psi = np.random.randn(N,d)
        new = np.array([propagate_bridge(thetas[c][i], centre[i], alpha, Delta, np.sqrt(Lambda_bar), np.sqrt(Lambdas[c]), chi[i], psi[i]) for i in range(N)])
        new_thetas.append(new)
    thetas = new_thetas
    phi = sum(np.sum(thetas[c]**2, axis=1)*0.1 for c in range(C))
    logw -= trapezium_increment(Delta, phi_prev, phi); phi_prev = phi
    w = np.exp(logw-logw.max()); W = w/w.sum()
    ess = 1/np.sum(W**2)/N
    cess_hist.append(float(ess))
    if args.mode == "offline" and fixed_mesh and step < len(fixed_mesh)-1:
        Delta = fixed_mesh[step+1]
    else:
        Delta = choose_next_delta(Delta, ess, args.zeta)
    t += Delta; step += 1
    if step > 200: break

out = {"mode": args.mode, "That": float(That), "n_steps": len(mesh), "mesh": mesh, "cess_mean": float(np.mean(cess_hist)), "ess": float(ess)}
print(f"ABF mode={args.mode} zeta={args.zeta} N={N} C={C} That={That:.4f} pasos={len(mesh)} CESS={np.mean(cess_hist):.3f} ESS={ess:.3f}")
if args.mode == "pilot" and args.out:
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    json.dump(out, open(args.out,"w"), indent=2)
    print(f"Mesh guardada en {args.out}")
else:
    json.dump(out, open("data/abf_last.json","w"), indent=2)
