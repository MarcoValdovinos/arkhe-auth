# Algorithm 4 - ABF - ARKHE-ZERO
import numpy as np

def estimate_T(E_q, a0=0.3):
    lo, hi = 1e-4, 1.0
    for _ in range(40):
        mid = (lo+hi)/2
        a = np.mean(np.exp(-E_q/mid))
        if a < a0: lo = mid
        else: hi = mid
    return (lo+hi)/2

def choose_next_delta(delta, cess, zeta_star=0.4, dmin=1e-4, dmax=0.01):
    # Ec. (34) - CESS rule
    return float(np.clip(delta * (cess/zeta_star)**0.5, dmin, dmax))

def propagate_bridge(theta_prev, centre, alpha, Delta, Lambda_bar, Lambda_c, chi, psi):
    # Algorithm 4 línea 26
    return (alpha*theta_prev + (1-alpha)*centre
        + np.sqrt(Delta*(1-alpha))*(Lambda_bar @ chi)
        + np.sqrt(Delta*alpha)*(Lambda_c @ psi))

def trapezium_increment(delta, phi_prev, phi):
    return delta/2*(phi_prev+phi)
