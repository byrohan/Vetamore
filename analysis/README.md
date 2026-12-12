# Reproducing the Vedamore reconstruction

Run from the root of this repository. The pipeline downloads the two inventories, the survey catalogue, one depth raster, the catalogue preview and the magnetic model coefficients. Allow about 55 MB of downloads and 1.5 GB of free space including dependencies and scratch files. Tested with Python 3.13.

```sh
git clone https://github.com/byrohan/Vetamore.git
cd Vetamore
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m unittest discover -s analysis -v
.venv/bin/python analysis/run.py
```

[The driver](run.py) writes four PNGs to [figures](../figures), three CSV tables and an input manifest to [results](../results). The downloaded files stay under the ignored `cache/` directory. Keep this directory private because it includes precise positions. To reuse an existing set of inputs, set `WRECK_CACHE` to its absolute path. The [input checksums](../results/sources.sha256) document the releases used here. Public catalogues change over time. Compare the checksums if a regression check fails. Typefaces vary by system.

## 1. Select a site from the archive

[The shortlist](losses.py) pairs unnamed surveyed wrecks with named historical UKHO records carrying the status “dead”. It searches the text of the survey history for previous positions. For each pairing within 5 km it combines the closest reported distance with differences in vessel length and width. [The original screen](https://github.com/byrohan/wonder/blob/240745e9885e08ed3c874c0fb3162edb9a3d5cf3/discover-a-lost-shipwreck/HISTORY.md) documents the selection and sensitivity to the ranking weights.

*Vedamore* was selected for follow-up after that search. Size and proximity entered the selection, so they cannot serve as two independent confirmations. The sonar footprint includes the full distribution of material and can extend beyond a surviving hull.

## 2. Reconstruct the directions without a wreck position

The [telegram](https://history.state.gov/historicaldocuments/frus1917Supp01v01/d132) reports the 7 February loss. Use the modern reference points for Fastnet and Bull Rock from [Commissioners of Irish Lights, entries 37 and 45](https://www.irishlights.ie/media/53364/AIS-2019.pdf#page=2). Use west and south as 270° and 180°. [The navigation code](navigation.py) tests 20 nautical miles and 20 statute miles with both true and magnetic north.

The [IGRF-14 coefficients](https://www.ngdc.noaa.gov/IAGA/vmod/coeffs/igrf14coeffs.txt) yield declinations of −19.31° at Fastnet and −19.73° at Bull Rock. A numerical gradient of the magnetic potential checks the ppigrf result to within 0.001° at both lights. The implementations share the same field model. The model estimates magnetic north independently of the vessel and cannot recover compass error aboard the ship.

Project the two distances as WGS84 geodesics. Measure local separations in UTM zone 29N. The endpoint gap falls from 18.43616 to 1.26374 km, a 93.15% reduction. This percentage measures the change in separation. The reported ranges and directions may be rounded.

[See all four combinations](../results/bearings.csv). The gap is the separation of the two endpoints. The midpoint, ray and reciprocal columns give distances to the selected site. The RMS column measures angular error in degrees from this site.

## 3. Check every surveyed position

[The comparison](run.py) uses only distance to rank all 608 GSI records for each of three position estimates.

- **Bearing intersection.** Extend directions from the lights without fixing a range. The intersection lies 20.64 nautical miles from Fastnet and 20.25 nautical miles from Bull Rock.
- **Reciprocal bearings.** Solve for the location from which the directions back to the lights match the reversed bearings. The curvature of the Earth changes the answer slightly.
- **Endpoint midpoint.** Average the two projected points at the stated 20 nautical miles.

The [nearest-site table](../results/nearest.csv) also reports the nearest UKHO entry. That separate inventory includes historical contacts. An unnamed 1945 contact lies 2.70 km from the bearing intersection. Its recorded position lies 1.85 km from the leading GSI site. [A comparison with other historical contacts](https://github.com/byrohan/wonder/blob/240745e9885e08ed3c874c0fb3162edb9a3d5cf3/discover-a-lost-shipwreck/CONTACT.md) examines whether the two records could describe one object. The 608-site ranking applies to the GSI survey inventory only.

## 4. Measure the seabed and check the salvage history

The [INFOMAR catalogue](https://data.gov.ie/dataset/infomar-shipwrecks) credits KRY21_03. An overlapping [Mallet survey](https://www.infomar.ie/data), MAL21_01, supplies the covering 5 m raster. [The relief calculation](seabed.py) fits a plane by least squares to a ring 95–175 m from the survey point. The peak rises 6.58 m above that plane. The catalogue image uses its own colour scale. No height is inferred from image colour.

The [UKHO survey record](https://www.admiralty.co.uk/access-data/marine-data) contains four historical positions. [Their distances](../results/salvage.csv) are WGS84 geodesic distances to the site. The 1983 entry cites a 1952 fix. The 1986 note records the unsuccessful search in 1985. The two salvage positions differ by 17 minutes of longitude. [Testing whole-minute rounding](https://github.com/byrohan/wonder/blob/240745e9885e08ed3c874c0fb3162edb9a3d5cf3/discover-a-lost-shipwreck/SALVAGE.md) leaves a minimum separation of 487 m even for the nearer report.

Research use only. The [main report](../README.md) includes data credits and licences.
