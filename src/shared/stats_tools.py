"""
Model helpers for the analysis (phase 3).

Every model here estimates an association between wealth and outlet density: how many
outlets per person sit in richer against poorer places, holding the listed controls fixed.
Every estimate describes where outlets sit relative to wealth; none says why they are there.

  design           design matrix of named terms plus area intercepts
  fit_nb2          negative binomial (NB2) count model with estimated dispersion
"""
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import optimize
from scipy.special import gammaln

def design(df, terms, fe=None):
    """Design matrix: a constant, the named terms and one dummy per level of `fe` but the first."""
    parts = [pd.Series(1.0, index=df.index, name="const"), df[terms].astype(float)]
    if fe is not None:
        parts.append(pd.get_dummies(df[fe], prefix="fe", drop_first=True, dtype=float))
    return pd.concat(parts, axis=1)


def _nb2_loglik(y, mu, alpha):
    r = 1.0 / alpha
    return (gammaln(y + r) - gammaln(r) - gammaln(y + 1)
            - r * np.log1p(alpha * mu) + y * np.log(alpha * mu / (1 + alpha * mu))).sum()


def fit_nb2(y, X, offset, groups):
    """
    NB2 count model, Var(y) = mu + alpha mu^2, with alpha estimated by maximum likelihood.

    alpha is profiled: for each alpha the coefficients come from the GLM fit, and alpha is the
    value that maximises the full NB2 likelihood. This gives the joint maximum-likelihood
    estimates (the NB2 information matrix is block-diagonal in coefficients and alpha), and it
    converges reliably with ~90 province intercepts where a joint Newton fit does not.
    Standard errors are clustered on `groups`.
    """
    y = np.asarray(y, dtype=float)

    def negll(log_alpha):
        a = np.exp(log_alpha)
        mu = sm.GLM(y, X, family=sm.families.NegativeBinomial(alpha=a), offset=offset).fit().mu
        return -_nb2_loglik(y, mu, a)

    opt = optimize.minimize_scalar(negll, bounds=(-8, 4), method="bounded", options={"xatol": 1e-4})
    alpha = float(np.exp(opt.x))
    res = sm.GLM(y, X, family=sm.families.NegativeBinomial(alpha=alpha), offset=offset).fit(
        cov_type="cluster", cov_kwds={"groups": pd.factorize(np.asarray(groups))[0]})
    res.nb2_alpha = alpha
    res.nb2_loglik = -opt.fun
    return res
