# Transport stage 2 inputs

`hse_gap/{Ca,Sr,Ba}_qHP`: HSE06 single points on the relaxed alkaline-earth qHP networks
(same settings as the pristine qHP HSE run, including the D3(BJ)-HSE parameters
`VDW_A1/VDW_A2/VDW_S8`). Purpose: decide whether these networks are narrow-gap
semiconductors or semimetals, which sets their thermoelectric potential.
Read the gap from EIGENVAL / OUTCAR (highest occupied vs lowest unoccupied over all k).
