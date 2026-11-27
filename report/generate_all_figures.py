#!/usr/bin/env python3
"""Generate all publication-quality figures for the KTH SH2600 reactor simulator report.

Reads clean simulation data from ../clean_data/ and writes figures to ./figures/
"""

import os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'clean_data')
FIG  = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'figures')
os.makedirs(FIG, exist_ok=True)

plt.rcParams.update({
    'font.size': 9.5, 'axes.labelsize': 10.5, 'legend.fontsize': 8,
    'xtick.labelsize': 8.5, 'ytick.labelsize': 8.5,
    'figure.dpi': 220, 'savefig.dpi': 220, 'savefig.bbox': 'tight',
    'axes.grid': True, 'grid.alpha': 0.3,
    'lines.linewidth': 1.25,
})

def load(fname):
    """Load a TSV data file, skipping the comment header."""
    return np.loadtxt(os.path.join(DATA, fname), skiprows=1)

# ============================================================================
# Figure 1: Exercise 1 — Reactor Kinetics (2x2 or 4-panel layout)
# ============================================================================
def fig_ex1():
    d_crit_src  = load('ex1_crit_src.dat')
    d_super     = load('ex1_super.dat')
    d_super_src = load('ex1_super_src.dat')
    d_scram     = load('ex1_scram.dat')
    d_scram_src = load('ex1_scram_src.dat')
    d_nodelay   = load('ex1_nodelay.dat')

    fig, axes = plt.subplots(2, 2, figsize=(12.5, 8.2))

    # --- (a) Critical state + external neutron source ---
    ax = axes[0, 0]
    t, P = d_crit_src[:, 0], d_crit_src[:, 3]
    P_norm = P / P[0]
    ax.plot(t, P_norm, 'b-', label=r'Simulated $P(t)/P_0$')
    ax.axvline(60.0, color='r', ls='--', lw=0.9, label='Source inserted ($t=60$ s)')
    ax.axvline(120.0, color='g', ls='--', lw=0.9, label='Source removed ($t=120$ s)')
    m_lin = (t >= 65) & (t <= 120)
    sl, ic = np.polyfit(t[m_lin], P_norm[m_lin], 1)
    ax.plot(t[m_lin], sl * t[m_lin] + ic, 'r:', lw=1.6,
            label=rf'Linear ramp slope $= {sl:.3f}\,\mathrm{{s}}^{{-1}}$')
    ax.set_xlabel('Time [s]')
    ax.set_ylabel(r'Relative power $P(t)/P_0$  ($P_0 = 5\,\mu\mathrm{W}$)')
    ax.set_title(r'(a) Ex 1.2.1: Critical ($\rho=0$) with external neutron source')
    ax.legend(loc='upper left')
    ax.set_xlim(0, t[-1])

    # --- (b) Supercritical +80 pcm & return to critical ---
    ax = axes[0, 1]
    t, P = d_super[:, 0], d_super[:, 3]
    ax.semilogy(t, P, 'b-', label='Supercritical +80 pcm (no source)')
    ax.axvline(20.0, color='r', ls='--', lw=0.9, label=r'+80 pcm step ($t=20$ s)')
    ax.axvline(140.0, color='g', ls='--', lw=0.9, label='Return to critical ($t=140$ s)')
    m_exp = (t >= 100) & (t <= 140)
    sl, ic = np.polyfit(t[m_exp], np.log(P[m_exp]), 1)
    T_asym = 1.0 / sl
    ax.semilogy(t[m_exp], np.exp(sl * t[m_exp] + ic),
                'r:', lw=1.6, label=rf'Fitted $T_{{\rm asym}} = {T_asym:.2f}\,\mathrm{{s}}$ (th. $82.74\,$s)')
    # Inset showing supercritical + source (1.2.2b)
    ax_in = ax.inset_axes([0.55, 0.14, 0.42, 0.40])
    ts, Ps = d_super_src[:, 0], d_super_src[:, 3]
    ax_in.semilogy(ts, Ps / Ps[0], 'm-', lw=1.0)
    ax_in.axvline(30.0, color='r', ls='--', lw=0.7)
    ax_in.axvline(90.0, color='k', ls=':', lw=0.9)
    ax_in.set_title('+80 pcm + Source ($t=90$ s)', fontsize=7.5)
    ax_in.tick_params(labelsize=6.5)
    ax.set_xlabel('Time [s]')
    ax.set_ylabel('Power [W]')
    ax.set_title('(b) Ex 1.2.2: Supercritical (+80 pcm) & return to critical')
    ax.legend(loc='upper left')
    ax.set_xlim(0, t[-1])

    # --- (c) Subcritical SCRAM (-9000 pcm) & source equilibrium ---
    ax = axes[1, 0]
    t1, P1 = d_scram[:, 0], d_scram[:, 3]
    t2, P2 = d_scram_src[:, 0], d_scram_src[:, 3]
    ax.semilogy(t1, P1 / P1[0], 'b-', label='SCRAM from 100 W (no source)')
    ax.semilogy(t2, P2 / P2[0], 'm-', lw=1.1, label=r'SCRAM ($20\,$s) + Source ($50\,$s)')
    m_dec = (t1 >= 160) & (t1 <= 200)
    sl_d, ic_d = np.polyfit(t1[m_dec], np.log(P1[m_dec] / P1[0]), 1)
    ax.semilogy(t1[m_dec], np.exp(sl_d * t1[m_dec] + ic_d), 'r:', lw=1.7,
                label=rf'Tail $T_{{\rm decay}} = {1/sl_d:.1f}\,\mathrm{{s}} \to -80.65\,\mathrm{{s}}$')
    ax.set_xlabel('Time [s]')
    ax.set_ylabel(r'Relative power $P(t)/P_0$')
    ax.set_title(r'(c) Ex 1.2.3: Subcritical SCRAM ($\rho \to -9000$ pcm)')
    ax.legend(loc='lower left')
    ax.set_xlim(0, t1[-1])

    # --- (d) Delayed neutrons OFF (+80 pcm) ---
    ax = axes[1, 1]
    t, P = d_nodelay[:, 0], d_nodelay[:, 3]
    ax.semilogy(t, P, 'r-', label='Delayed neutrons OFF (+80 pcm at $t=1.0$ s)')
    m_pr = (t >= 1.01) & (t <= 1.59)
    sl_p, ic_p = np.polyfit(t[m_pr], np.log(P[m_pr]), 1)
    T_pr = 1.0 / sl_p
    ax.semilogy(t[m_pr], np.exp(sl_p * t[m_pr] + ic_p), 'k:', lw=1.7,
                label=rf'Fitted $T_{{\rm prompt}} = {T_pr*1000:.2f}\,\mathrm{{ms}}$ ($\Lambda/\rho = 48.75\,\mathrm{{ms}}$)')
    ax.set_xlabel('Time [s]')
    ax.set_ylabel('Power [W]')
    ax.set_title(r'(d) Ex 1.2.4: Prompt supercritical excursion ($\beta_{\rm eff}=0$)')
    ax.legend(loc='upper left')
    ax.set_xlim(0.90, t[-1])

    fig.suptitle('Exercise 1: Zero-Power Reactor Kinetics (JSI TRIGA Simulator)', fontsize=12, y=0.99)
    plt.tight_layout()
    fig.savefig(os.path.join(FIG, 'fig_ex1_kinetics.png'))
    plt.close()
    print(f"Done fig_ex1_kinetics.png | T_asym={T_asym:.2f}s, T_prompt={T_pr*1000:.2f}ms")

# ============================================================================
# Figure 2: Exercise 2 — BWR Bode Plot (All 10 periods T = 0.2..160 s)
# ============================================================================
def bwr_transfer_function(omega):
    Lambda = 4.3e-5
    lam = np.array([0.0127, 0.0327, 0.115, 0.311, 1.40, 3.87])
    beta = np.array([0.247e-3, 1.38e-3, 1.22e-3, 2.64e-3, 0.832e-3, 0.169e-3])
    beta_eff = beta.sum()
    jw = 1j * omega
    denom = jw * Lambda + np.sum(jw * beta[:, None] / (jw + lam[:, None]), axis=0) if np.ndim(omega) > 0 else \
            jw * Lambda + np.sum(jw * beta / (jw + lam))
    return (1.0 / denom) * beta_eff

def fig_ex2():
    periods = [160.0, 80.0, 40.0, 20.0, 10.0, 5.0, 2.0, 1.0, 0.5, 0.2]
    lam = np.array([0.0127, 0.0327, 0.115, 0.311, 1.40, 3.87])
    beta = np.array([0.247e-3, 1.38e-3, 1.22e-3, 2.64e-3, 0.832e-3, 0.169e-3])
    beta_eff_sum = beta.sum()

    sim_omega, sim_gain_dB, sim_phase_deg = [], [], []
    print("\nEx2 BWR Bode Results (detrended ln P harmonic fit):")
    print(f"{'T[s]':>6} {'w[rad/s]':>9} {'G_sim[dB]':>10} {'G_th[dB]':>9} {'Ph_sim[deg]':>12} {'Ph_th[deg]':>11}")

    for T in periods:
        fn = f"ex2_T{int(round(T * 10))}.dat"
        d = load(fn)
        t, rho_ins, P = d[:, 0], d[:, 2], d[:, 3]
        w = 2.0 * np.pi / T
        n_fit = 3.0 if T >= 40.0 else (4.0 if T >= 5.0 else 8.0)
        m = t >= (t[-1] - n_fit * T)
        ts, rs, Ps = t[m], rho_ins[m], P[m]

        # Fit A0 + m*t + c_s*sin(wt) + c_c*cos(wt) to rho and ln(P)
        X = np.column_stack([np.ones(len(ts)), ts, np.sin(w * ts), np.cos(w * ts)])
        cr, _, _, _ = np.linalg.lstsq(X, rs, rcond=None)
        cP, _, _, _ = np.linalg.lstsq(X, np.log(Ps), rcond=None)

        ra = np.hypot(cr[2], cr[3]); rp = np.arctan2(cr[3], cr[2])
        Pa = np.hypot(cP[2], cP[3]); Pp = np.arctan2(cP[3], cP[2])

        g_sim = 20.0 * np.log10(Pa / (ra * 1e-5 / beta_eff_sum))
        ph_sim = (Pp - rp) * 180.0 / np.pi
        while ph_sim > 0.0: ph_sim -= 360.0
        while ph_sim < -180.0: ph_sim += 360.0

        G_pt = bwr_transfer_function(w)
        g_th = 20.0 * np.log10(np.abs(G_pt))
        ph_th = np.angle(G_pt, deg=True)
        print(f"{T:6.1f} {w:9.4f} {g_sim:10.2f} {g_th:9.2f} {ph_sim:12.2f} {ph_th:11.2f}")

        sim_omega.append(w)
        sim_gain_dB.append(g_sim)
        sim_phase_deg.append(ph_sim)

    omega_th = np.logspace(np.log10(0.025), np.log10(45.0), 500)
    G_th = bwr_transfer_function(omega_th)

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8.5, 6.8), sharex=True)
    ax1.semilogx(omega_th, 20.0 * np.log10(np.abs(G_th)), 'k-', lw=1.5,
                 label=r'Analytical BWR $G(j\omega)\beta_{\rm eff}$ (Suzuki et al.)')
    ax1.semilogx(sim_omega, sim_gain_dB, 'ro', ms=6, label='Simulator ($T = 0.2$\u2013$160$ s)')
    ax1.set_ylabel(r'Gain [dB]: $20\log_{10}|G(j\omega)\beta_{\rm eff}|$')
    ax1.legend()
    ax1.set_title('Exercise 2: BWR Zero-Power Frequency Response (Bode Plot)')

    ax2.semilogx(omega_th, np.angle(G_th, deg=True), 'k-', lw=1.5, label='Analytical')
    ax2.semilogx(sim_omega, sim_phase_deg, 'ro', ms=6, label='Simulator')
    ax2.set_xlabel(r'Angular frequency $\omega$ [rad/s]')
    ax2.set_ylabel(r'Phase shift $\phi(\omega)$ [$^\circ$]')
    ax2.legend()

    plt.tight_layout()
    fig.savefig(os.path.join(FIG, 'fig_ex2_bode.png'))
    plt.close()
    print("Done fig_ex2_bode.png")

# ============================================================================
# Figure 3: Exercise 3.2.1 — Fuel Temperature Feedback
# ============================================================================
def fig_ex3_temp():
    d = load('ex3_temp.dat')
    t, rho, rho_ins, P, Tf, Tw = d[:,0], d[:,1], d[:,2], d[:,3], d[:,4], d[:,5]

    P_sat = P[-200:].mean()
    T_0 = Tf[0]
    T_sat = Tf[-200:].mean()
    dT = T_sat - T_0
    idx_post = np.searchsorted(t, 21.0)
    rho_step = rho_ins[idx_post] - rho_ins[0]
    alpha_f_icc = -rho_step / dT

    fig, axes = plt.subplots(1, 3, figsize=(13.5, 4.2))

    # (a) Self-limiting power excursion
    ax = axes[0]
    ax.semilogy(t, P, 'b-', label='Reactor power $P(t)$')
    ax.axvline(20.0, color='r', ls='--', lw=0.9, label=rf'+{rho_step:.0f} pcm step (+40 steps)')
    ax.axhline(P_sat, color='g', ls=':', lw=1.2, label=rf'$P_{{\rm sat}} = {P_sat/1000:.2f}$ kW')
    ax.set_xlabel('Time [s]')
    ax.set_ylabel('Power [W]')
    ax.set_title('(a) Self-limiting power excursion')
    ax.legend(loc='lower right')
    ax.set_xlim(0, t[-1])

    # (b) Fuel and water temperatures
    ax = axes[1]
    ax.plot(t, Tf, 'r-', label=r'Fuel temperature $T_{\rm fuel}$')
    ax.plot(t, Tw, 'b--', label=r'Pool water temperature $T_{\rm water}$')
    ax.axvline(20.0, color='gray', ls='--', lw=0.8)
    ax.axhline(T_sat, color='r', ls=':', lw=1.0, label=rf'$T_{{\rm sat}} = {T_sat:.2f}\,^\circ$C')
    ax.set_xlabel('Time [s]')
    ax.set_ylabel(r'Temperature [$^\circ$C]')
    ax.set_title('(b) Fuel vs. water temperature')
    ax.legend(loc='center right')
    ax.set_xlim(0, t[-1])

    # (c) Temperature feedback reactivity vs Delta T
    ax = axes[2]
    DT = Tf - T_0
    rho_fb = rho - rho_ins
    m = (t > 20.5) & (DT > 0.2)
    ax.plot(DT[m], rho_fb[m], 'b-', lw=1.5, label=r'Simulated $\rho_{\rm net} - \rho_{\rm rod}$')
    ax.plot([0, dT], [0, -rho_step], 'ro', ms=6, label=rf'ICC endpoints ($\alpha_f = {alpha_f_icc:.2f}$ pcm/$^\circ$C)')
    ax.set_xlabel(r'Fuel temperature rise $\Delta T_f = T_f - T_0$ [$^\circ$C]')
    ax.set_ylabel(r'Feedback reactivity $\rho_{\rm fb}$ [pcm]')
    ax.set_title(r'(c) Feedback worth vs. $\Delta T_f$')
    ax.legend(loc='upper right')

    fig.suptitle(r'Exercise 3.2.1: Prompt Negative Fuel Temperature Feedback ($T_0 = 22.00\,^\circ$C)', fontsize=12, y=1.02)
    plt.tight_layout()
    fig.savefig(os.path.join(FIG, 'fig_ex3_temp.png'))
    plt.close()
    print(f"Done fig_ex3_temp.png | P_sat={P_sat:.1f}W, T0={T_0:.2f}C, T_sat={T_sat:.2f}C, alpha_f={alpha_f_icc:.3f} pcm/C")

# ============================================================================
# Figure 4: Exercise 3.2.2 — Xenon-135 Poisoning over 90 hours
# ============================================================================
def fig_ex3_xe():
    d = load('ex3_xe_full.dat')
    t_s, rho_tot, rho_ins, P, Tf, Tw, Xe, I135, rod = \
        d[:,0], d[:,1], d[:,2], d[:,3], d[:,4], d[:,5], d[:,6], d[:,7], d[:,8]
    t_h = t_s / 3600.0

    # Analytical curves from JSI simulator constants at constant P = 50 kW
    P0 = 50000.0; E_fis = 3.20435e-11; V = 0.02543; Sigma_f = 0.56; sigma_Xe = 2.6e-22; nu_bar = 2.43
    gI, gX = 0.064, 0.0023; lI, lX = 0.1035 / 3600.0, 0.0753 / 3600.0
    NA, M_Xe, M_I = 6.0221409e23, 134.907, 135.0
    phi = (P0 / E_fis) / (Sigma_f * V)
    F = Sigma_f * phi
    leff = lX + sigma_Xe * phi
    I_an = (gI * F / lI) * (1.0 - np.exp(-lI * t_s))
    X_an = (gI + gX) * F / leff * (1.0 - np.exp(-leff * t_s)) + \
           (gI * F / (leff - lI)) * (np.exp(-leff * t_s) - np.exp(-lI * t_s))
    drho_an_pcm = 1e5 * X_an * sigma_Xe / (nu_bar * Sigma_f)  # compensating +rho_rod

    Xe_eq = Xe[-60:].mean()
    I_eq  = I135[-60:].mean()
    rod0, rod90 = rod[0], rod[-60:].mean()
    rins0, rins90 = rho_ins[0], rho_ins[-60:].mean()
    drho_sim = rins90 - rins0

    fig, axes = plt.subplots(2, 2, figsize=(12.5, 8.2))

    # (a) Reactor power & fuel temperature held steady by Automatic mode
    ax = axes[0, 0]
    ax.plot(t_h, P / 1000.0, 'tab:blue', lw=1.0, label='Power [kW]')
    ax.axhline(50.0, color='k', ls=':', lw=0.8)
    ax.set_xlabel('Time [h]')
    ax.set_ylabel('Reactor Power [kW]', color='tab:blue')
    ax.tick_params(axis='y', labelcolor='tab:blue')
    ax.set_ylim(47.0, 52.0)
    ax2 = ax.twinx()
    ax2.plot(t_h, Tf, 'tab:red', lw=1.0, alpha=0.8, label=r'Fuel Temp [$^\circ$C]')
    ax2.set_ylabel(r'Fuel Temperature [$^\circ$C]', color='tab:red')
    ax2.tick_params(axis='y', labelcolor='tab:red')
    ax2.set_ylim(70.0, 77.0)
    ax.set_title('(a) Automatic constant-power hold (50 kW, cooled)')
    ax.set_xlim(0, 90)

    # (b) 135I and 135Xe buildup vs analytical
    ax = axes[0, 1]
    ax.plot(t_h, I135 * 1e3, 'r-', lw=1.5, label=rf'Sim $^{{135}}\mathrm{{I}}$ (eq: {I_eq*1e3:.2f} mg/m$^3$)')
    ax.plot(t_h, Xe * 1e3, 'b-', lw=1.5, label=rf'Sim $^{{135}}\mathrm{{Xe}}$ (eq: {Xe_eq*1e3:.2f} mg/m$^3$)')
    ax.plot(t_h, (I_an / NA * M_I) * 1e3, 'k--', lw=1.0, alpha=0.75, label='Analytical Bateman eq.')
    ax.plot(t_h, (X_an / NA * M_Xe) * 1e3, 'k--', lw=1.0, alpha=0.75)
    ax.set_xlabel('Time [h]')
    ax.set_ylabel(r'Concentration [mg/m$^3$]')
    ax.set_title(r'(b) $^{135}\mathrm{I}$ and $^{135}\mathrm{Xe}$ buildup over 90 hours')
    ax.legend(loc='center right')
    ax.set_xlim(0, 90)

    # (c) Compensating rod reactivity insertion vs analytical -Delta rho_Xe
    ax = axes[1, 0]
    ax.plot(t_h, rho_ins - rins0, 'g-', lw=1.5,
            label=rf'Sim $\Delta\rho_{{\rm rod}} = +{drho_sim:.1f}$ pcm')
    ax.plot(t_h, drho_an_pcm, 'k--', lw=1.1,
            label=rf'Analytical $-\Delta\rho_{{\rm Xe}} = +{drho_an_pcm[-1]:.1f}$ pcm')
    ax.set_xlabel('Time [h]')
    ax.set_ylabel(r'Compensating reactivity $\Delta\rho_{\rm rod}$ [pcm]')
    ax.set_title(r'(c) Reactivity worth required to compensate $^{135}\mathrm{Xe}$')
    ax.legend(loc='lower right')
    ax.set_xlim(0, 90)

    # (d) Regulating rod withdrawal (steps)
    ax = axes[1, 1]
    ax.plot(t_h, rod, 'm-', lw=1.5, label=rf'Reg. rod position ({rod0:.1f} $\to$ {rod90:.1f} steps)')
    ax.set_xlabel('Time [h]')
    ax.set_ylabel('Regulating rod position [steps]')
    ax.set_title(rf'(d) Automatic rod withdrawal ($\Delta x = +{rod90-rod0:.1f}$ steps)')
    ax.legend(loc='lower right')
    ax.set_xlim(0, 90)

    fig.suptitle(r'Exercise 3.2.2: $^{135}\mathrm{Xe}$ Poisoning at Constant 50 kW Power (0' + '\u2013' + '90 Hours)', fontsize=12, y=0.99)
    plt.tight_layout()
    fig.savefig(os.path.join(FIG, 'fig_ex3_xenon.png'))
    plt.close()
    print(f"Done fig_ex3_xenon.png | rod: {rod0:.2f} -> {rod90:.2f} (+{rod90-rod0:.2f} steps), "
          f"drho_sim=+{drho_sim:.2f} pcm (an +{drho_an_pcm[-1]:.2f} pcm), Xe_eq={Xe_eq:.5f}, I_eq={I_eq:.5f}")

if __name__ == '__main__':
    fig_ex1()
    fig_ex2()
    fig_ex3_temp()
    fig_ex3_xe()
    print("\nAll figures generated successfully!")
