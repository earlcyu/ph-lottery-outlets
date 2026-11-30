"""
Count models of the association between wealth and PCSO lotto outlet density.

Each count model is an NB2 negative binomial with estimated dispersion: outlets per unit, the
log of the unit's people as the offset (so it compares outlets per person), area intercepts,
and wealth as the RWI in national tile SDs. exp(wealth coefficient) is the wealth rate ratio:
how many times as many outlets per person a unit one SD richer has, holding the other terms
fixed. Above 1, richer places have more outlets per person; below 1, poorer places do. It
describes where outlets are relative to wealth and says nothing about why they are there.

Variants, each with and without commerce:
  wealth only          wealth + area intercepts
  + urban share        + GHSL urban share
  + shops              + log(1 + OSM and Overture shops)
  + shops and roads    + log(1 + OSM road km)

Scopes (SCOPES):
  national_tiles      province intercepts, errors clustered by province          (main)
  national_barangays  province intercepts, errors clustered by RWI tile          (barangays alongside)
  ncr_barangays       city/municipality intercepts, errors clustered by RWI tile (city main)
  cebu_barangays, davao_barangays
                      the same for Metro Cebu and Metro Davao (src/shared/common.py defines them)
A count model is skipped where fewer than 20 units have an outlet, and the skip is printed.

Used by notebooks/02_count_models.ipynb and notebooks/03_within_cities.ipynb:
fit_scope() fits one scope, and write_tables() writes results/tables/models.csv and
coefficients.csv.
"""
import numpy as np
import pandas as pd

from analysis_samples import BARANGAYS, RWI_SD, TABLES, TILES, city
from common import WORK
from stats_tools import design, fit_nb2

VARIANTS = {
    "wealth only": ["wealth"],
    "+ urban share": ["wealth", "urban_share"],
    "+ shops": ["wealth", "urban_share", "log_shops"],
    "+ shops and roads": ["wealth", "urban_share", "log_shops", "log_road_km"],
}
MIN_COUNT_CASES = 20  # a count model needs at least this many units with an outlet

SCOPES = {  # name -> (scope, unit, rows, intercepts, cluster column, role)
    "national_tiles": ("National", "tile", TILES, "province_pcode", "province_pcode", "main"),
    "national_barangays": ("National", "barangay", BARANGAYS, "province_pcode", "main_tile", "check"),
}
for _key, _scope in (("ncr", "NCR"), ("cebu", "Metro Cebu"), ("davao", "Metro Davao")):
    SCOPES[f"{_key}_barangays"] = (_scope, "barangay", city(BARANGAYS, _scope), "adm3_pcode", "main_tile", "city main")


def _new_part():
    return {"models": [], "coefs": []}


def _record(part, key, variant, res, df, terms):
    scope, unit, _, fe, cl, role = SCOPES[key]
    ci = np.exp(res.conf_int().loc["wealth"].to_numpy())
    row = {"scope": scope, "unit": unit, "role": role, "model": "count", "variant": variant,
           "outcome": "outlets", "controls": " ".join(t for t in terms if t != "wealth"),
           "intercepts": fe, "clustered_by": cl, "n": int(res.nobs), "clusters": int(df[cl].nunique()),
           "outlets": int(df.outlets.sum()), "units_with_outlet": int((df.outlets > 0).sum()),
           "estimate": "rate ratio",
           "wealth_ratio": float(np.exp(res.params["wealth"])), "ci_low": ci[0], "ci_high": ci[1],
           "p_value": float(res.pvalues["wealth"]), "nb2_alpha": res.nb2_alpha}
    part["models"].append(row)
    for term in terms:
        lo, hi = res.conf_int().loc[term]
        part["coefs"].append({"scope": scope, "unit": unit, "model": "count", "variant": variant,
                              "outcome": "outlets", "term": term, "coef": res.params[term], "se": res.bse[term],
                              "ci_low": lo, "ci_high": hi, "exp_coef": np.exp(res.params[term]),
                              "p_value": res.pvalues[term]})
    return row


def fit_scope(key, verbose=True):
    """Every count variant for one scope, as {"models", "coefs"} row lists for write_tables()."""
    scope, unit, df, fe, cl, _ = SCOPES[key]
    say = print if verbose else (lambda *a, **k: None)
    with_outlet = int((df.outlets > 0).sum())
    say(f"{scope} {unit}s: {len(df):,} units, {int(df.outlets.sum()):,} outlets, {with_outlet:,} units with one")
    part = _new_part()
    if with_outlet < MIN_COUNT_CASES:
        say(f"  count models not estimable: only {with_outlet} of {len(df)} units have an outlet")
        return part
    for variant, terms in VARIANTS.items():
        res = fit_nb2(df.outlets, design(df, terms, fe), np.log(df["pop"]), df[cl])
        r = _record(part, key, variant, res, df, terms)
        say(f"  count {variant:18s} rate ratio {r['wealth_ratio']:.3f} ({r['ci_low']:.3f}-{r['ci_high']:.3f})")
    return part


def save_part(part, name):
    """Keep one notebook's model rows in data/work/ until write_tables() combines them."""
    pd.to_pickle(part, WORK / f"model_rows_{name}.pkl")


def load_part(name):
    path = WORK / f"model_rows_{name}.pkl"
    if not path.exists():
        raise SystemExit(f"missing {path}: run notebooks/02_count_models.ipynb first")
    return pd.read_pickle(path)


def write_tables(parts):
    """models.csv and coefficients.csv from the parts, in the order given."""
    tables = {k: pd.DataFrame([row for p in parts for row in p[k]]) for k in ("models", "coefs")}
    tables["models"].insert(0, "wealth_unit", f"1 national tile SD of RWI = {RWI_SD:.4f}")
    tables["models"].to_csv(TABLES / "models.csv", index=False, float_format="%.6g")
    tables["coefs"].to_csv(TABLES / "coefficients.csv", index=False, float_format="%.6g")
    return tables


def summary(*parts):
    """The wealth ratio of every model in the parts, rounded for reading."""
    m = pd.DataFrame([row for p in parts for row in p["models"]])
    cols = ["scope", "unit", "model", "variant", "estimate", "n", "wealth_ratio", "ci_low", "ci_high", "p_value"]
    return m[cols].round({"wealth_ratio": 3, "ci_low": 3, "ci_high": 3, "p_value": 4})
