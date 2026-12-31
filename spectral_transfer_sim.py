import numpy as np
import matplotlib.pyplot as plt


def schur_complement_greens_functions(omega, delta_c, g_metric, eta=0.015):
    omega_in = -0.18 + 0.12 * delta_c
    omega_out = 0.28 - 0.08 * delta_c
    v_coupling = 0.14 * np.sqrt(np.clip(g_metric * (1.0 + 0.6 * delta_c), 0.0, None))

    z = omega + 1j * eta
    g_out_bare = 1.0 / (z - omega_out)
    self_energy_in = (v_coupling ** 2) * g_out_bare
    g_in = 1.0 / (z - omega_in - self_energy_in)

    g_in_bare = 1.0 / (z - omega_in)
    self_energy_out = (v_coupling ** 2) * g_in_bare
    g_out = 1.0 / (z - omega_out - self_energy_out)

    return g_in, g_out


def compute_superfluid_stiffness(delta_c, g_metric, temp_k=300.0):
    k_b_mev = 0.0861733
    bkt_floor = (2.0 * k_b_mev * temp_k) / np.pi
    loop_gain = 0.96 / (1.0 + np.exp(-6.5 * (delta_c - 0.15)))
    ds_geom = 8.5 + 14.5 * g_metric * loop_gain
    return ds_geom, bkt_floor, loop_gain


def run_simulation(output_png="pole_zero_spectral_transfer.png"):
    omega = np.linspace(-0.6, 0.6, 1200)
    detuning_vals = np.linspace(-0.5, 0.8, 300)
    g_metric = 1.05
    temp_k = 300.0

    spectral_map_in = np.zeros((len(detuning_vals), len(omega)))
    spectral_map_out = np.zeros((len(detuning_vals), len(omega)))

    for idx, dc in enumerate(detuning_vals):
        g_in, g_out = schur_complement_greens_functions(omega, dc, g_metric)
        spectral_map_in[idx, :] = -np.imag(g_in) / np.pi
        spectral_map_out[idx, :] = -np.imag(g_out) / np.pi

    ds_curve, bkt_floor, loop_gain = compute_superfluid_stiffness(
        detuning_vals, g_metric, temp_k=temp_k
    )

    fig, axes = plt.subplots(1, 3, figsize=(16, 5.2), dpi=180)
    fig.patch.set_facecolor("#0f172a")

    for ax in axes:
        ax.set_facecolor("#1e293b")
        ax.tick_params(colors="#e2e8f0", labelsize=9)
        for spine in ax.spines.values():
            spine.set_color("#475569")

    im0 = axes[0].imshow(
        spectral_map_in,
        aspect="auto",
        origin="lower",
        extent=[omega[0], omega[-1], detuning_vals[0], detuning_vals[-1]],
        cmap="magma",
        vmin=0,
        vmax=np.percentile(spectral_map_in, 98),
    )
    axes[0].axhline(0.15, color="#38bdf8", linestyle="--", linewidth=1.2, label="Bifurcation Threshold")
    axes[0].set_title(r"Favored Sector $A_{\mathrm{in}}(\omega) = -rac{1}{\pi}\mathrm{Im}\,G_{\mathrm{in}}(\omega)$", color="#f8fafc", fontsize=10.5, pad=10)
    axes[0].set_xlabel(r"Frequency $\omega$ (eV)", color="#cbd5e1", fontsize=9.5)
    axes[0].set_ylabel(r"Cavity Detuning Parameter $\delta_c$", color="#cbd5e1", fontsize=9.5)
    axes[0].legend(loc="upper left", frameon=True, facecolor="#0f172a", edgecolor="#38bdf8", labelcolor="#f8fafc", fontsize=8)
    cb0 = plt.colorbar(im0, ax=axes[0], fraction=0.046, pad=0.04)
    cb0.ax.yaxis.set_tick_params(color="#e2e8f0", labelcolor="#e2e8f0", labelsize=8)

    im1 = axes[1].imshow(
        spectral_map_out,
        aspect="auto",
        origin="lower",
        extent=[omega[0], omega[-1], detuning_vals[0], detuning_vals[-1]],
        cmap="viridis",
        vmin=0,
        vmax=np.percentile(spectral_map_out, 98),
    )
    axes[1].axhline(0.15, color="#38bdf8", linestyle="--", linewidth=1.2, label="Luttinger Zero Track")
    axes[1].set_title(r"Excluded Sector $A_{\mathrm{out}}(\omega) = -rac{1}{\pi}\mathrm{Im}\,G_{\mathrm{out}}(\omega)$", color="#f8fafc", fontsize=10.5, pad=10)
    axes[1].set_xlabel(r"Frequency $\omega$ (eV)", color="#cbd5e1", fontsize=9.5)
    axes[1].set_ylabel(r"Cavity Detuning Parameter $\delta_c$", color="#cbd5e1", fontsize=9.5)
    axes[1].legend(loc="upper left", frameon=True, facecolor="#0f172a", edgecolor="#38bdf8", labelcolor="#f8fafc", fontsize=8)
    cb1 = plt.colorbar(im1, ax=axes[1], fraction=0.046, pad=0.04)
    cb1.ax.yaxis.set_tick_params(color="#e2e8f0", labelcolor="#e2e8f0", labelsize=8)

    axes[2].plot(detuning_vals, ds_curve, color="#34d399", linewidth=2.4, label=r"$D_s^{\mathrm{geom}}(300\,\mathrm{K})$")
    axes[2].axhline(bkt_floor, color="#f87171", linestyle="--", linewidth=1.6, label=f"BKT Floor ({bkt_floor:.2f} meV)")
    axes[2].axvline(0.15, color="#38bdf8", linestyle=":", linewidth=1.4, label="Saddle-Node Lock")
    axes[2].fill_between(
        detuning_vals,
        bkt_floor,
        ds_curve,
        where=(ds_curve >= bkt_floor),
        color="#34d399",
        alpha=0.18,
    )
    axes[2].set_title("Geometric Superfluid Stiffness vs. BKT Floor", color="#f8fafc", fontsize=10.5, pad=10)
    axes[2].set_xlabel(r"Cavity Detuning Parameter $\delta_c$", color="#cbd5e1", fontsize=9.5)
    axes[2].set_ylabel(r"Superfluid Stiffness $D_s$ (meV)", color="#cbd5e1", fontsize=9.5)
    axes[2].set_ylim(5, 28)
    axes[2].grid(color="#334155", linestyle="-", linewidth=0.6, alpha=0.7)
    axes[2].legend(loc="lower right", frameon=True, facecolor="#0f172a", edgecolor="#475569", labelcolor="#f8fafc", fontsize=8.5)

    plt.suptitle(
        "Tunable Quantum Continuum (v3.3) — Pole–Zero Spectral Transfer & 300 K Stiffness Stabilization",
        color="#f8fafc",
        fontsize=12.5,
        fontweight="bold",
        y=0.99,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.94])
    plt.savefig(output_png, dpi=180, facecolor=fig.get_facecolor())
    plt.close(fig)

    idx_locked = np.argmin(np.abs(detuning_vals - 0.65))
    print(f"BKT Melting Floor at {temp_k:.0f} K: {bkt_floor:.2f} meV")
    print(f"Locked Geometric Stiffness Ds(delta_c=0.65): {ds_curve[idx_locked]:.2f} meV")
    print(f"Saved diagnostic plot to: {output_png}")


if __name__ == "__main__":
    run_simulation()
