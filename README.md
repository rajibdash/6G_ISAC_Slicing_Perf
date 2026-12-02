# 6G ISAC Slicing Performance analysis (FR2/mmWave)
>  Performance analysis of ISAC Slicing with Sensing-Assisted Communication and Communication-Assisted Sensing


## 1. Introduction to Interdependent 6G ISAC Slicing
In **6G networks**, **Integrated Sensing and Communication (ISAC)** transforms mobile infrastructure from a simple data pipe into a spatially aware platform. 
While traditional network slicing treats **Sensing-as-a-Service (SaaS)** and **Communication-as-a-Service (CaaS)** as distinct, isolated slices competing for hardware and spectrum, modern 6G paradigms utilize an interdependent slicing framework. 

Rather than working against each other, the two slices create a reciprocal ecosystem driven by **Sensing-Assisted Communication (SAC)** and **Communication-Assisted Sensing (CAS)**.

---

## 2. The Two Pillars of Interdependent ISAC Slicing

Instead of traditional, hard-partitioned resource allocation, 6G ISAC slicing optimizes the network by exploiting the cross-slice synergies between SAC and CAS.

```layout

                  ┌──────────────────────────────┐
                  │  6G ISAC Slicing Framework   │
                  └──────────────┬───────────────┘
                                 │
         ┌───────────────────────┴───────────────────────────────┐
         |                                                       |
         ▼                                                       ▼
┌───────────────────────────────-──┐             ┌─────────────────────────────────-┐
│  Sensing-Assisted Comm. (SAC)    │             │ Communication-Assisted Sen. (CAS)│
├─────────────────────────────────-┤             ├─────────────────────────────────-┤
│ • Objective: Enhance Data Links  │             │ • Objective: Enhance Precision   │
│ • Uses radar data for beamforming│             │ • Passes sensing data over       │
│    & handover/Mobility.          │             │   communication channels         |
|                                  |             |   for fusion.                    │
└─────────────────────────────────-┘             └────────────────────────────────-─┘

```

## Overview of ISAC trigger
To get an overview of DCI Trigger ISAC. need to verify with TS 38.212 spec.

```text

[Step 1: RRC Pre-Configuration]
  gNB defines SRS-ResourceSet for Sensing (Comb type, Symbol mapping 3, 7, 11)
  Mapped to "Aperiodic Trigger State 01" via Radio Resource Control (RRC)
              │
              ▼
[Step 2: PDCCH Dynamic Triggering]
  gNB transmits DCI Format 0_1 on CC0
  ├── CIF: Points to CC1
  ├── TDRA: Allocates PUSCH for symbols 0-2, 4-6, 8-10, 12-13
  └── SRS Request: Sets bits to "01" (Fires the sensing burst)
              │
              ▼
[Step 3: Slot Execution (The Grid)]
  UE transmits standard data on scheduled PUSCH symbols.
  At symbols 3, 7, and 11, the UE instantly switches to high-power 
  wideband ISAC waveform transmission across CC1 for target illumination.

```

```
┌────────────────────────────────────────────────────────────────────────┐
│                        DCI FORMAT 0_1 / 0_2                            │
└───────────┬───────────────────┬────────────────────────┬───────────────┘
            │                   │                        │
            ▼                   ▼                        ▼
     [ CIF Field ]        [ TDRA Field ]          [ SRS/ISAC Trigger ]
     Maps to CC1          Maps PUSCH Data         Maps Sensing Waveform
   (Wideband Carrier)   (Symbols 0-2, 4-6...)     (Symbols 3, 7, 11)
            │                   │                        │
            └───────────────────┼────────────────────────┘
                                ▼
         ┌──────────────────────────────────────────────┐
         │ COMBINED ISAC SLOT RESOURCE GRID (TS 38.211) │
         │   Symbol 0-2  : PUSCH Data Block             │
         │   Symbol 3    : ISAC Waveform Burst          │
         │   Symbol 4-6  : PUSCH Data Block             │
         │   Symbol 7    : ISAC Waveform Burst          │
         │   Symbol 11   : ISAC Waveform Burst          │
         └──────────────────────────────────────────────┘
```

### 2.1 Sensing-Assisted Communication (SAC)
In the SAC paradigm, the **sensing slice gathers real-time physical environmental context to optimize data links**.
* **Mechanics:** The network uses radar-like RF reflections to track physical target positions, user equipment (UE) movements, and environmental obstacles in real time.
* **Slicing Synergies:** By passing this spatial context to the communication slice, the network can perform ultra-fast beamforming, instant beam-failure recovery, and predictive handovers without relying on heavy pilot signal overhead. This significantly reduces latency and increases the throughput of the communication slice.

### 2.2 Communication-Assisted Sensing (CAS)
In the CAS paradigm, the **communication slice serves as the data transport and coordination mechanism to enhance sensing capability**.
* **Mechanics:** High-resolution sensing typically requires bi-static or multi-static configurations, where multiple distributed base stations and UEs coordinate to sense a target.
* **Slicing Synergies:** The communication slice provides the ultra-low latency, high-bandwidth links required for these distributed sensors to exchange raw RF/IQ data, coordinate flash synchronization, and execute sensor fusion algorithms. Without the communication slice routing this data, the sensing slice would be limited to low-resolution, short-range monostatic configurations.

__NOTE__: Ultimately, successful 6G ISAC slicing relies on Dynamic Resource Allocation frameworks (often managed via AI/ML at the orchestration layer). Instead of treating spectrum as a fixed pie split between two competing services, the network dynamically tilts resources based on environmental demand allocating wider bands to sensing when target tracking is **critical** to prevent communication dropouts, and shifting it back to data transmission once a stable, sensing-assisted connection is locked in.

---

## 3. Mathematical Optimization and Waveform Architecture

### 3.1 Joint Resource Allocation Framework (!! Under construction !!)
To optimize the shared resource allocation between the communication throughput R and the sensing precision (measured via Cramér-Rao Bound or Mean Squared Error E), 
we need to define a multi-objective utility maximization problem under a strict total power constraint \(P_{\max}\):

```text

\[\max_{\rho} \quad \mathcal{U}(\rho) = \alpha \cdot \bar{R}(\rho, E) + (1-\alpha) \cdot \bar{S}(\rho, R)\]

Where:
* \(\rho \in [0, 1]\) represents the power allocation factor dedicated to communication channels.
* 1-ρ represents the power remaining for radar/sensing emissions.
* α is the prioritization coefficient balancing user traffic demands against tracking resolution.
* R̄ and S̄ represent the normalized communication throughput and sensing precision scores, respectively, factoring in cross-slice alignment bonuses.

```

### 3.2 Waveform Comparison Matrix
Choosing the right physical layer (L1) waveform is critical for managing high-mobility scenarios (e.g., connected autonomous vehicles, drones) without causing severe cross-slice degradation:

| Waveform Type | Communication Efficiency | Sensing Resolution | Doppler/Mobility Resilience | Algorithmic Complexity | Implementation & Processing Complexity |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **CP-OFDM** | High spectral efficiency, native 5G compatibility. | Moderate; prone to range-Doppler coupling ambiguities. | Low; suffers from Inter-Carrier Interference (ICI) under high mobility. | Low | Low: Utilizes standard low-complexity FFT/IFFT processing pipelines. |
| **DFT-s-OFDM** | High spectral efficiency, native 5G compatibility. | Moderate; prone to range-Doppler coupling ambiguities. | Low; suffers from Inter-Carrier Interference (ICI) under high mobility. | Low | Low: Utilizes standard low-complexity FFT/IFFT processing pipelines. |
| **OTFS (Delay-Doppler)** | High; converts time-varying channels into time-invariant structures. | Exceptionally high range and velocity resolution. | Full resilience; cleanly maps directly to physical coordinate geometries. | High (Requires Symplectic Finite Fourier Transforms) | High: Requires complex Symplectic Finite Fourier Transforms (SFFT) and advanced equalizers. |

---

## 4. End-to-End Resource Simulation Script (draft) - WIP
The following draft complete, executable Python script simulates the power sharing and performance trade-offs between the two slices, 
incorporating cross-slice alignment bonuses (SAC alignment bonus and CAS fusion gain).

```python

import numpy as np

def simulate_isac_tradeoff(rho, P_max_dbm=46.0, B_hz=100e6, N0_dbm_hz=-174.0):
    """
    Simulates the performance metrics for a 6G ISAC Slicing Framework.
    
    Parameters:
        rho (float): Power allocation factor for communication (0.0 to 1.0).
        P_max_dbm (float): Maximum transmit power in dBm.
        B_hz (float): Total shared system bandwidth in Hz.
        N0_dbm_hz (float): Noise spectral density in dBm/Hz.
    """
    # Convert powers from log scale to linear Watts
    P_total = 10**((P_max_dbm - 30) / 10)
    P_comm = rho * P_total
    P_sense = (1.0 - rho) * P_total
    
    # Path loss and noise floor models
    noise_power = 10**((N0_dbm_hz + 10 * np.log10(B_hz) - 30) / 10)
    h_comm = 1e-4  # Baseline channel attenuation factor
    h_sense = 5e-5 # Baseline radar cross-section reflection coefficient
    
    # Baseline Signal-to-Noise Ratios
    snr_comm_base = (P_comm * h_comm) / noise_power
    snr_sense_base = (P_sense * h_sense) / noise_power if P_sense > 0 else 1e-6
    
    # Cross-Slice Mutual Alignment Dependencies
    # 1. CAS Fusion Gain: Sensing precision benefits from high communication data routing
    cas_gain = 1.0 + 0.5 * np.log10(1.0 + snr_comm_base)
    sensing_precision = np.sqrt(snr_sense_base) * cas_gain if P_sense > 0 else 0.0
    
    # 2. SAC Alignment Bonus: Communication tracking overhead drops with precise physical state info
    sac_bonus = 1.0 + 0.3 * (1.0 - 1.0 / (1.0 + sensing_precision)) if sensing_precision > 0 else 1.0
    comm_throughput = B_hz * np.log2(1.0 + snr_comm_base) * sac_bonus
    
    return comm_throughput / 1e6, sensing_precision

if __name__ == "__main__":
    print("=" * 65)
    print(f"{'Comm Power (Rho)':<18}{'Throughput (Mbps)':<25}{'Sensing Precision':<20}")
    print("=" * 65)
    
    # Loop over the trade-off continuum from sensing-heavy to communication-heavy configurations
    for r in np.linspace(0.1, 0.9, 9):
        throughput_mbps, precision_score = simulate_isac_tradeoff(r)
        print(f"{r:<18.2f}{throughput_mbps:<25.2f}{precision_score:<20.2f}")
    print("=" * 65)
```

## References
1. https://arxiv.org/html/2610.03879v1
2. https://github.com/DanteCampos/2026-ISAC-DJ
3. https://research.samsung.com/blog/Integrated-Sensing-and-Communication-ISAC-New-monetization-opportunities-for-5G-and-beyond
4. https://ieeexplore.ieee.org/document/11302780
   
__NOTE__: UL/DL CA + ISAC slicing needs to be defined later. Because the CA combines multiple component carriers (CCs) across different frequency bands (e.g., FR1, mmWave, or Sub-THz), performance measurement must account for cross-slice resource trade-offs and the mutual dependencies of **Sensing-Assisted Communication (SAC)** and **Communication-Assisted Sensing (CAS)** 
and the evaluation of an ISAC slice with CA performance cannot be done using isolated metrics. Maybe one thought CA anomalies can degrade ISAC slice performance.

__*Disclaimer*__: Above informations needs to be refined as long as understanding is matured...

## Repository Tree

```text
6G_ISAC_Slicing_Perf/
├── README.md
├── LICENSE
├── .gitignore
├── requirements.txt
├── tests/
│   └── test_pdf_alignment.py
├── simulation/
│   ├── __init__.py
│   ├── sim_class.py
│   ├── sim_interface.py
│   ├── plotter.py
│   ├── settings.py
│   └── utils.py
├── notebooks/
│   ├── 0_scenario.ipynb
│   ├── 1_sensing_performance.ipynb
│   ├── 2_communication_performance.ipynb
│   └── 3_slice_performance.ipynb
├── results/
│   ├── 1_sensing_performance_metric_values.pkl
│   ├── 2_communication_performance_metric_values.pkl
│   ├── 2_communication_performance_raw_ue_values.pkl
│   └── 3_slice_performance_metric_values.pkl
└── docs/
    └── papers/
        ├── 2202.09969.pdf
        ├── Bharat 6G Alliance ISAC.pdf
        ├── ISAC Slicing.pdf
        ├── 0_scenario.pdf
        ├── 1_sensing_performance.pdf
        ├── 2_communication_performance.pdf
        └── 3_slice_performance.pdf
```

## Simulation and Model Code Information

This repository is an analytical 6G ISAC slicing performance simulator; it does not contain a machine-learning training pipeline or a trained model artifact.

| Component | Role |
| :--- | :--- |
| `simulation/sim_class.py` | Implements vectorized simulation calculations and stores generated variables in the `Simulation.data` dictionary. |
| `simulation/sim_interface.py` | Provides high-level functions for positioning, allocation, interference derivation, and pre/post-assignment processing. |
| `simulation/settings.py` | Defines scenario densities, mmWave carrier settings, slicing weights, SLA targets, and derived system parameters. |
| `simulation/utils.py` | Provides dB/linear, coordinate, and angle utility calculations. |
| `simulation/plotter.py` | Contains reusable plotting helpers for visualization notebooks. |
| `notebooks/0_scenario.ipynb` | Builds and visualizes the simulation scenario. |
| `notebooks/1_sensing_performance.ipynb` | Evaluates sensing performance and writes the sensing metric results. |
| `notebooks/2_communication_performance.ipynb` | Evaluates communication performance and writes metric and raw UE result data. |
| `notebooks/3_slice_performance.ipynb` | Evaluates combined slice performance and writes aggregate metric results. |
| `results/*.pkl` | Historical serialized reference results from the document's published notebook runs. Regenerate them after implementation changes. |
| `tests/test_pdf_alignment.py` | Regression tests for the document's equations, geometry, allocation rules, pipeline shapes, and notebook syntax. |

## Reference Document Details: `ISAC Slicing.pdf`

### Document Identification

The source document is **"Performance Analysis of ISAC Slicing with Sensing-Assisted Communication and Communication-Assisted Sensing"** by **Daniel "Dante" Campos** and **Jacek Kibilda**. It is associated with the arXiv identifier **2610.03879v1** and is dated **2 October 2026**.

The document studies a system-level ISAC cell in which sensing and communication are delivered as interdependent slices. Its main purpose is to determine how resource allocation, sensor deployment, and traffic demand affect sensing, communication, and network-level Service-Level Agreement (SLA) satisfaction.

### Research Objective

Conventional network slicing treats Communication as a Service (CaaS) and Sensing as a Service (SaaS) as independent services that compete for shared resources. The document instead models:

- **Sensing-Assisted Communication (SAC):** sensing-derived position estimates reduce UE beam misalignment and improve communication performance.
- **Communication-Assisted Sensing (CAS):** sensors use communication links to send sensing measurements back to the ISAC base station.

The resulting resource-allocation problem is characterized by a trade-off: sensing needs bandwidth and processing resources to resolve and localize vehicles, while communication needs the same spectrum to satisfy CaaS throughput requirements.

### Contributions

1. A system model that jointly captures resource allocation, sensor deployment, SAC, and CAS.
2. A public simulation workflow for evaluating SaaS, CaaS, and network-level performance over multiple bandwidth splits, sensor densities, and demand scenarios.
3. A hierarchy of ISAC design conclusions: resolve all vehicles first, dimension sensor density for sensing accuracy second, and then select the sensing-communication bandwidth split according to demand, especially CaaS demand.

### Network and Service Model

The document considers:

- A **single Urban Microcell (UMi)** with the ISAC base station at the origin.
- A cell divided into \(K\) non-overlapping sectors.
- One Uniform Linear Array (ULA) with \(A_M\) elements per sector at the ISAC base station.
- A set of vehicles \(V\), partitioned into active UEs \(U\) for CaaS and targets \(T\) for SaaS. The evaluation assumes \(U \cap T = \varnothing\).
- A set of fixed, known sensing receivers \(N\), each equipped with a ULA of \(A_N\) elements and a random orientation.
- Independent homogeneous Poisson Point Process deployments for sensors, UEs, and targets.
- Bistatic sensing: the ISAC base station transmits and a sensor receives the reflected signal.
- An OFDM waveform with a frame of \(T_{\text{slots}}\) time slots and operating bandwidth \(B\).
- Frequency-Division Duplexing (FDD), with uplink bandwidth reserved for sensor reporting and downlink bandwidth shared by sensing and communication.
- LOS paths for the two legs of the bistatic sensing channel and the 3GPP UMi Street Canyon LOS model for communication.

The SaaS slice provides vehicle localization. Its SLA is a maximum position-estimation error \(Q_S\). The CaaS slice provides a Guaranteed Bit Rate service, with a minimum per-frame throughput \(Q_C\).

### Link Budget and Estimation Models

#### Sensing SNR and Processing Gain

For vehicle \(v\) tracked by sensor \(n\), the document defines the sensing SNR as:

$$
\gamma_S(v,n)=
\frac{
P_M G_P(v) G_1(M,v) G_1(n,v)\lambda^2\sigma_{\mathrm{rcs}}(v,n)
}{
(4\pi)^3(D_vD_{v,n})^\alpha N_0\varrho_v\varrho_{v,n}
}
$$

The OFDM processing gain is:

$$
G_P(v)=A_NN_B\min(l_v\tau,\tau_{\mathrm{CPI}}),
\qquad
N_B=\frac{B_S}{\Delta f}
$$

Here, \(D_v\) is the base-station-to-vehicle distance, \(D_{v,n}\) is the vehicle-to-sensor distance, \(\alpha\) is the sensing path-loss exponent, \(\sigma_{\mathrm{rcs}}\) is the radar cross-section, \(l_v\) is the number of allocated beam slots, and \(\tau\) is the number of OFDM symbols per slot.

#### Downlink and Uplink Communication SNR

The downlink SNR for UE \(u\) tracked by sensor \(n\) is:

$$
\gamma_U(u,n)=\frac{P_MG_B(u,n)G_U}{L(D_u)N_0\varrho_u}
$$

The sensing-based beamforming gain is:

$$
G_B(u,n)=
\begin{cases}
G_1(M,u)10^{-\frac{3}{10}\left(\frac{2\sigma_B(u,n)}{\phi_A}\right)^2},
& \sigma_B(u,n)\leq\Theta_u \\
G_2,
& \text{otherwise}
\end{cases}
$$

with:

$$
\phi_A=\pi-2\arccos\left(\frac{1.391\lambda}{\pi A_Md}\right),
\qquad
G_2=\left[A_M\sin^2\left(\frac{3\pi}{2A_M}\right)\right]^{-1}
$$

$$
\Theta_u=\frac{\phi_A}{2}
\sqrt{\frac{10}{3}\log_{10}\left(\frac{G_1(M,u)}{G_2}\right)}
$$

The beam misalignment error used for SAC is:

$$
\sigma_B(u,n)=\arctan\left(\frac{\sigma_P(u,n)}{D_u}\right)
$$

The uplink SNR from sensor \(n\) to the base station is:

$$
\gamma_N(n)=\frac{P_NG_1(n,M)G_1(M,n)}
{L(D_n)N_0\varrho_n}
$$

#### Communication Throughput

The sensor uplink rate and UE downlink rate are:

$$
\psi_N(n)=\frac{l_n}{T_{\text{slots}}}b_n\log_2(1+\gamma_N(n))
$$

$$
\psi_U(u,n)=\frac{l_u}{T_{\text{slots}}}b_u\log_2(1+\gamma_U(u,n))
$$

#### Sensing Accuracy

Position error combines the range and angle estimates:

$$
\sigma_P(v,n)=
\sqrt{\sigma_R(v,n)^2+\left[\sigma_A(v,n)D_{v,n}\right]^2}
$$

Using efficient, unbiased estimator bounds, the range and angle errors are:

$$
\sigma_R(v,n)=
\frac{c}{4\pi B_S\sqrt{2\gamma_S(v,n)}}
$$

$$
\sigma_A(v,n)=
\frac{\lambda\sqrt{6}}
{2\pi d\max(\epsilon,|\cos\theta_{v,n}|)
\sqrt{\gamma_S(v,n)A_N(A_N^2-1)}}
$$

The \(\epsilon\) term lower-bounds the cosine so the far-field angle estimate remains stable as the target approaches \(90^\circ\) relative to a sensor ULA.

### SAC, CAS, and Sensing Capacity

For SAC, the estimated UE position is used opportunistically to align a communication beam. CAS requires enough sensor throughput to send one position estimate per vehicle to the ISAC base station.

Let \(I(v,n)\in\{0,1\}\) indicate the assignment of vehicle \(v\) to sensor \(n\), let \(Z\) be the sensing-data demand per vehicle, and let \(Y\) be the maximum number of resolvable vehicles. The paper defines sensing capacity as:

$$
\rho=
\frac{\min(|V|,Y)}{|V|^2}
\sum_{n\in N}
\min\left(
\left\lfloor\frac{\psi_N(n)}{Z}\right\rfloor,
\sum_{v\in V}I(v,n)
\right)
$$

The maximum number of resolvable vehicles is:

$$
Y=\frac{\pi R^2}{\Delta c},
\qquad
\Delta c=\frac{c}{2B_S}\cdot R\cdot\frac{\lambda}{A_Nd}
$$

Thus, sensing capacity is jointly constrained by spatial resolution and CAS transmission capacity.

### Slice Performance Metrics

The mean target position-estimation error is:

$$
\sigma_T=(1-\rho)R+
\frac{\rho}{|T|}
\sum_{t\in T}\sum_{n\in N}
I(t,n)\sigma_P(t,n)
$$

The mean UE throughput is:

$$
\psi_U=
\frac{1-\rho}{|U|}
\sum_{u\in U}\psi_{U2}(u)
+
\frac{\rho}{|U|}
\sum_{u\in U}\sum_{n\in N}
I(u,n)\psi_U(u,n)
$$

where \(\psi_{U2}(u)\) is the UE throughput obtained using the sidelobe gain when tracking is unsuccessful.

The network-level SLA Satisfaction Rate (SSR), with normalized slice weights \(W_S\) and \(W_C\), is:

$$
Q=
\frac{\rho W_S}{|T|}
\sum_{t\in T}
\mathbf{1}\left[
\sum_{n\in N}I(t,n)\sigma_P(t,n)\leq Q_S
\right]
+
\frac{\rho W_C}{|U|}
\sum_{u\in U}
\mathbf{1}\left[
\sum_{n\in N}I(u,n)\psi_U(u,n)\geq Q_C
\right]
+
\frac{(1-\rho)W_C}{|U|}
\sum_{u\in U}
\mathbf{1}\left[
\psi_{U2}(u)\geq Q_C
\right]
$$

### Resource Allocation Rules

#### Bandwidth

FDD bandwidth is divided as:

$$
B=B_{\mathrm{DL}}+B_{\mathrm{UL}},
\qquad
B_{\mathrm{DL}}=B_S+B_C
$$

The evaluation defines the **Normalized Sensing Bandwidth (NSB)** as:

$$
\mathrm{NSB}=\frac{B_S}{B_{\mathrm{DL}}}
$$

- The entire sensing bandwidth is available to each simultaneous sensing beam.
- UEs start with the full communication bandwidth \(B_C\).
- If overlapping UEs cannot be separated in time, their channels are made non-overlapping and the communication bandwidth is split accordingly.
- One uplink PRB is allocated to sensors because the large subcarrier spacing permits the assumed CAS demand to be met while the remaining PRBs are retained for downlink.

#### Beam Time Slots

- Each sector has an \(A_MT_{\text{slots}}\) downlink and uplink beam-slot budget.
- Each vehicle is limited to at most \(T_{\text{slots}}\) slots.
- Target allocations are capped at \(\tau_{\mathrm{CPI}}/\tau\), with remaining slots assigned to UEs.
- Sensor slots begin at \(T_{\text{slots}}\) and are reduced among overlapping sensors to maintain time-domain orthogonality.

#### Sensor Assignment

To isolate allocation effects from assignment strategy, the document uses an upper-bound exhaustive selection in which every vehicle is assigned to the sensor that produces the **minimum position-estimation error**. Practical low-complexity assignment algorithms are outside the document's evaluation scope.

### Simulation Parameters

| Parameter | Value used in the document |
| :--- | ---: |
| Cell radius | 400 m |
| Number of sectors | 3 |
| Carrier frequency | 28 GHz |
| Wavelength | 10.71 mm |
| Effective system bandwidth | 60 MHz |
| Subcarrier spacing | 120 kHz |
| Slots per frame | 80 |
| OFDM symbols per slot | 14 |
| OFDM symbols in the CPI | 512 |
| Base-station ULA elements | 16 |
| Sensor ULA elements | 16 |
| ULA element spacing | \(\lambda/2\), or 5.35 mm |
| UE antenna gain | 0 dBi |
| Sensing path-loss exponent | 2.4 |
| Base-station power per beam | 23 dBm |
| Sensor transmit power | 23 dBm |
| Noise power spectral density | -174 + 9 dBm/Hz |
| Large-scale fading parameter | 4 dB |
| Sensing data generated per vehicle | 29.72 kbps |
| Angle cosine lower bound | \(\cos(75^\circ)\) |
| CaaS and SaaS slice weights | 0.5 and 0.5 |
| SaaS maximum position-error requirement | 0.1 m |
| CaaS minimum throughput requirement | 24 Mbps |

The repository represents the mmWave settings with 42 PRBs at 120-kHz subcarrier spacing and 12 subcarriers per PRB, giving 60.48 MHz. One PRB is reserved for uplink, leaving 41 downlink PRBs. The discrete NSB values used by the analysis notebooks are therefore generated as \(0/41,1/41,\ldots,41/41\).

### Demand and Deployment Scenarios

| Scenario in `simulation/settings.py` | Targets | UEs |
| :--- | ---: | ---: |
| `LOW_UE_LOW_TARGET` | 150/km^2 | 50/km^2 |
| `LOW_UE_HIGH_TARGET` | 300/km^2 | 50/km^2 |
| `HIGH_UE_LOW_TARGET` | 150/km^2 | 150/km^2 |
| `HIGH_UE_HIGH_TARGET` | 300/km^2 | 150/km^2 |

Each demand scenario is evaluated at sensor densities of **5 sensors/km^2** and **15 sensors/km^2**. The result notebooks use 10 batches of 100 realizations, providing 1,000 independent realizations per scenario and sensor-density combination.

### Results Reported in the Document

> [!NOTE]
> The values in this subsection are transcribed from the reference document. The checked-in `.pkl` files and generated PDFs preserve those historical notebook results. The corrected implementation applies the document's stated uniform PPP geometry, beam-overlap, beam-misalignment, and allocation formulas, so a fresh run can differ from the published numbers.

#### Network-Level ISAC Slicing

- At 100% NSB, CaaS receives no communication bandwidth and its SLA is not satisfied.
- At 0% NSB, the SaaS SLA is not satisfied because sensing resolution is absent.
- In the low-demand scenario at 5 sensors/km^2, the peak network SSR is approximately **79% at 27% NSB**. The SSR remains within 2 percentage points of the peak over approximately **10%-54% NSB**.
- In the high-demand scenario at 5 sensors/km^2, the peak network SSR falls to approximately **47% at 15% NSB**, with a much narrower **7%-20% NSB** near-peak interval.
- Increasing only UE density reduces peak SSR by approximately **18 percentage points**.
- Increasing only target density reduces peak SSR by approximately **4 percentage points**.
- Increasing sensor density from 5 to 15 sensors/km^2 gives an almost uniform increase of about **12 percentage points** without substantially changing the trade-off curve shape.

#### CaaS Performance and the SAC Trade-off

- At 0% NSB, communication is degraded by beam misalignment because SAC is unavailable.
- Beyond the smallest NSB that resolves all vehicles, extra sensing bandwidth is generally outweighed by the loss of communication bandwidth.
- At low demand, mean UE throughput peaks near **152 Mbps at 5% NSB**.
- At high demand, mean UE throughput peaks near **29 Mbps at 7% NSB**.
- Increasing only UE density decreases peak throughput by about **73%** relative to the low-demand case.
- Increasing only target density decreases peak throughput by about **39%**.
- CaaS performance is mainly shaped by communication demand and vehicle-resolution requirements, not by sensor density once the CAS and resolution requirements are met.

#### SaaS Performance

- At low sensing bandwidth, SaaS is limited by resolution.
- Once all vehicles are resolved, larger sensing bandwidth provides only marginal gains because increased receiver noise offsets much of the processing gain.
- At 5 sensors/km^2, the mean position error at 100% NSB is approximately **0.62 m** for low demand and **0.81 m** for high demand.
- At 15 sensors/km^2, the corresponding error falls to approximately **0.08 m** for low demand and **0.11 m** for high demand.
- SaaS is therefore less sensitive to demand than CaaS and is primarily affected by sensor density after the resolution requirement is met.

### Main Findings

1. **Sensing resolution is the first bottleneck.** Insufficient resolution affects both slices by preventing successful tracking and eliminating the SAC benefit.
2. **CaaS demand determines the useful bandwidth split.** Higher UE demand forces the best operating point toward the smallest sensing allocation that still resolves all vehicles.
3. **Sensor density scales SaaS accuracy.** Denser deployments shorten target-sensor distances, improve the sensing link budget, and reduce cross-range position error.
4. **More sensing bandwidth is not always better.** After resolution is achieved, assigning additional downlink bandwidth to sensing primarily reduces communication throughput while providing limited extra sensing improvement.
5. **The recommended dimensioning sequence is:** allocate enough sensing bandwidth to resolve all vehicles, deploy enough sensors to meet the SaaS accuracy SLA, and then optimize the remaining sensing-communication split for the demand scenario.

### Document-to-Code Traceability

| Document concept | Repository implementation |
| :--- | :--- |
| Scenario parameters | `simulation/settings.py` |
| PPP position generation | `gen_sensor_pos_random()` and `gen_vehicle_pos()` in `simulation/sim_class.py` |
| Sensing path loss, RCS, SNR, and processing gain | `der_vehicle_sensing_pl_mat()`, `der_vehicle_rcs_mat()`, `der_vehicle_processing_gain()`, and `der_vehicle_sensing_snr_mat()` |
| Range, angle, and position errors | `der_vehicle_range_error_mat()`, `der_vehicle_angle_error_mat()`, and `der_vehicle_position_error_mat()` |
| Beamforming and sidelobe behavior | `der_vehicle_beamforming_gain_mat()`, `der_broadside_hpbw()`, and `der_sidelobe_gain()` |
| Communication SNR and throughput | `der_vehicle_comm_snr_mat()`, `der_sensor_comm_snr()`, `der_vehicle_comm_thr_mat()`, and `der_sensor_comm_thr()` |
| Resolution and resolvable-vehicle capacity | `der_range_resolution()`, `der_resolution_cell_area()`, and `der_max_resolved_vehicles()` |
| Orthogonal beam and bandwidth allocation | `dec_beam_allocation_vehicles_full()`, `dec_beam_allocation_sensors_orthogonal()`, and `dec_bandwidth_allocation_orthogonal_split_equal()` |
| Minimum-error sensor assignment | `dec_assign_sensor_lowest_position_error()` |
| CAS demand and successful transmission ratio | `der_sensor_demand()`, `der_sensor_demand_satisfied()`, and `der_successfully_transmitted_vehicles_ratio()` |
| Sensing capacity, slice SSR, and network SSR | `der_sensing_capacity()`, `der_sensing_ssr()`, `der_comm_ssr()`, and `der_ssr()` |
| Model execution sequence | `simulation/sim_interface.py` |
| Scenario heatmap in Figure 1 | `notebooks/0_scenario.ipynb` and `simulation/plotter.py` |
| Sensing analysis in Figure 4 | `notebooks/1_sensing_performance.ipynb` |
| Communication analysis in Figure 3 | `notebooks/2_communication_performance.ipynb` |
| Network slicing analysis in Figure 2 | `notebooks/3_slice_performance.ipynb` |

### Reproducing the Document's Analyses

1. Install the declared Python dependencies with `python -m pip install -r requirements.txt`.
2. Open `notebooks/0_scenario.ipynb` for the illustrative SLA-coverage heatmap.
3. Run `notebooks/1_sensing_performance.ipynb` for sensing SNR, CAS demand, and position-error analysis.
4. Run `notebooks/2_communication_performance.ipynb` for CaaS throughput and SAC trade-off analysis.
5. Run `notebooks/3_slice_performance.ipynb` for slice-specific and network-level SSR.
6. Treat the files currently under `results/` as historical reference data. Rerun the performance notebooks to regenerate outputs from the corrected implementation before using new curves for validation.

The three performance notebooks share the same parameter definitions and allocation workflow so that SaaS, CaaS, and network-level conclusions are directly comparable.

### Document Assumptions and Scope Limits

- The model is limited to a single cell and does not model inter-cell interference or handover.
- The sensing paths are assumed LOS, and the communication paths follow the 3GPP UMi Street Canyon LOS model.
- Each vehicle is assigned to one sensor; cooperative multi-sensor fusion is not part of the evaluated sensor-assignment procedure.
- The evaluation treats the minimum-position-error assignment as an upper bound and does not implement a practical distributed assignment algorithm.
- The base station, UEs, targets, and sensors use the fixed antenna, power, channel, and bandwidth assumptions summarized above.
- The document evaluates static statistical configurations rather than a dynamic online resource allocator.
- The proposed model is intended to expose system-level trade-offs; its conclusions are specific to the selected mmWave, demand, and SLA settings.
- Future work identified by the authors is to design adaptive resource-allocation algorithms that dynamically preserve both SaaS and CaaS SLA satisfaction.

### Implementation Verification

Run the equation- and workflow-alignment regression tests from the repository root with:

```bash
python -m unittest discover -s tests -v
```

The tests cover spatially uniform PPP sampling, beam-misalignment gain, allocated sensing bandwidth, sensor uplink power, wrapped beam overlap, base beam-slot allocation, CRLB error handling, zero-sensor realizations, the end-to-end pipeline, and notebook Python syntax.
