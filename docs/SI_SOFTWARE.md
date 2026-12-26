# Software and numerical data

**Table S20. Software and data versions.** The identifiers designate source revisions except where a release, date or checksum is specified.

| Component | Version or identifier | Application |
|---|---|---|
| Gas solver | PLUTO 4.4, patch 4 [@PLUTO] | Axisymmetric compressible flow |
| Target and plume exchange | 83b49f23 | Main stepwise calculation |
| Equation of state and optical tables | e7f9db81 | Includes the mixture diffusion model in Sec. 1.3 |
| Molecular wall law | 4b847d22 | Stepwise cases |
| Molecular wall law | f7a530dd | Prescribed-source cases |
| Compiler | GCC 5.1 | Stepwise cases and the defective prescribed-source build |
| Compiler | GCC 16.2 | Conducting prescribed-source builds |
| Spectral transfer | Version 3 | NIST and observed copper lines [@ASD] [@KuruczCu] |
| Population table | 995cb4787a6d5a16 | SHA-256 prefix of the archived table used by the camera procedure |
| Liquid solver | 1a52476e | Local Basilisk implementation [@VOF] [@Tension] |
| Liquid source and executable | ce34aeab and e2039548 | SHA-256 prefixes, respectively |

All 29 saved main-case gate arrays match the radiances used for comparison. The table checksum identifies the archived input. The gate files themselves record neither the software revision nor a checksum. The upstream Basilisk revision has not been established. The difference in compiler and runtime between prescribed-source builds is a limitation of the transport comparison.
