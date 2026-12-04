import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import math

    import altair as alt
    import marimo as mo
    import numpy as np
    import polars as pl

    import learn

    return alt, learn, math, mo, np, pl


@app.cell
def _(learn, mo):
    mo.vstack(
        [
            mo.md(r"""
            # M04 — Optimisation and descent

            Minimising $f(x) = \tfrac12 x^{\mathsf T} A x - b^{\mathsf T} x$ and solving
            $Ax = b$ are the same problem. Walking downhill is the cheapest way to do either
            when $A$ is large and sparse, and the shape of the bowl decides whether the walk
            takes ten steps or ten thousand. This notebook derives that speed, fixes it with
            conjugate gradients and with curvature (Newton), and ends where the S track
            starts: a fit to data, and a minimum with a constraint attached.

            Book pages: *Optimisation*, *A step has a direction and a length* and *Saddle
            point* in `books/numerical-methods`.
            """),
            learn.question(
                "Gradient descent and conjugate gradients both only ever multiply by $A$. Why "
                "does one need hundreds of times more of those products than the other, and "
                "what number predicts it?"
            ),
            learn.objectives(
                [
                    r"show that minimising a quadratic is solving $Ax = b$, and read the "
                    r"condition number $\kappa$ off the shape of its level sets",
                    r"derive the stable window $0 < t < 2/\lambda_{\max}$ for a fixed step "
                    r"from the error rule $e_{k+1} = (I - tA)e_k$",
                    r"predict and measure the speed of steepest descent, "
                    r"$(\kappa-1)/(\kappa+1)$ per step, and explain the zig-zag",
                    r"say why conjugate gradients finish in at most $n$ steps, and use the "
                    r"$(\sqrt\kappa-1)/(\sqrt\kappa+1)$ bound",
                    "use Newton and Gauss–Newton, and say what each needs and when each slows",
                    "write a constrained minimum as a KKT system, and treat a stiff spring "
                    "as its compliant approximation",
                ],
                before="M01 (measuring a rate) and M03 (the condition number); eigenvalues of "
                "a symmetric matrix; the gradient and Hessian of a function of several variables.",
            ),
        ]
    )


@app.cell
def _(learn):
    try_q = learn.Question(
        prompt="Try first: steepest descent with an exact line search on an SPD quadratic "
        "with $\\kappa = 100$, from the worst start. How many steps to cut the error by "
        "$10^{6}$?",
        options={
            "about 70": (
                "That is conjugate gradients: its factor $(\\sqrt\\kappa-1)/(\\sqrt\\kappa+1) "
                "= 9/11$ needs about 69 steps. Steepest descent's factor uses $\\kappa$, not "
                "$\\sqrt\\kappa$."
            ),
            "about 700": (
                "The factor per step is $(\\kappa-1)/(\\kappa+1) = 99/101$, so "
                "$\\ln 10^6 / \\ln(101/99) \\approx 690$ steps. A line search does not rescue a "
                "narrow valley."
            ),
            "about 7": (
                "That would need a factor of about $0.14$ per step. An exact line search picks "
                "the best length along the gradient, but the gradient points across the valley."
            ),
        },
        answer="about 700",
        revisit="m04 §3",
    )
    try_pred = learn.predict(try_q)
    try_pred
    return try_pred, try_q


@app.cell
def _(learn, mo):
    warm = learn.quiz(learn.bank.warmup("m04"))
    mo.vstack([mo.md("## Warm-up: remember"), warm])
    return (warm,)


@app.cell
def _(learn, warm):
    learn.feedback(learn.bank.warmup("m04"), warm.value)


@app.cell
def _(alt, learn, np, pl):
    def ellipses(A, centre, levels, m=121):
        lam, V = np.linalg.eigh(A)
        s = np.linspace(0, 2 * np.pi, m)
        circle = np.vstack([np.cos(s), np.sin(s)])
        frames = []
        for c in levels:
            pts = centre[:, None] + V @ (np.sqrt(2 * c / lam)[:, None] * circle)
            frames.append(pl.DataFrame({"x": pts[0], "y": pts[1], "i": np.arange(m), "level": [c] * m}))
        return pl.concat(frames)

    def descend(A, b, x0, step, n):
        path = [np.asarray(x0, dtype=float)]
        for _ in range(n):
            g = A @ path[-1] - b
            gg = float(g @ g)
            if gg == 0.0 or not np.isfinite(gg):
                break
            t = gg / float(g @ A @ g) if step is None else step
            path.append(path[-1] - t * g)
        return np.array(path)

    def plane(contours, path, centre, span):
        sx = alt.Scale(domain=[centre[0] - span, centre[0] + span])
        sy = alt.Scale(domain=[centre[1] - span, centre[1] + span])
        walk = pl.DataFrame({"x": path[:, 0], "y": path[:, 1], "k": np.arange(len(path))})
        base = alt.Chart(contours).mark_line(color=learn.charts.MUTED, strokeWidth=1, clip=True).encode(
            x=alt.X("x:Q", scale=sx, title="x"), y=alt.Y("y:Q", scale=sy, title="y"),
            detail="level:N", order="i:Q",
        )
        steps = alt.Chart(walk).mark_line(point=True, clip=True, color=learn.charts.SERIES[0]).encode(
            x="x:Q", y="y:Q", order="k:Q"
        )
        return base + steps

    return descend, ellipses, plane


@app.cell
def _(mo):
    kappa1 = mo.ui.slider(1, 50, value=10, step=1, label="condition number κ = λmax / λmin")
    mo.vstack(
        [
            mo.md(r"""
            ## 1. A minimum is a linear solve

            Take $A$ symmetric positive definite (SPD) and
            $f(x) = \tfrac12 x^{\mathsf T} A x - b^{\mathsf T} x$. Its gradient and Hessian are

            $$
            \nabla f(x) = Ax - b, \qquad \nabla^2 f = A .
            $$

            The gradient vanishes only at $x^* = A^{-1}b$, and $A$ positive definite makes that
            the unique minimum. So a minimiser of $f$ is a linear solver, and every linear SPD
            solver is a minimiser. Write $e = x - x^*$ and use $b = Ax^*$:

            $$
            f(x) - f(x^*) = \tfrac12 e^{\mathsf T} A e = \tfrac12 \|e\|_A^2,
            \qquad \nabla f(x) = A e = -r .
            $$

            The gap to the minimum is the error in the **$A$-norm**, and the gradient is minus
            the residual. A level set $\tfrac12 e^{\mathsf T}Ae = c$ is an ellipse whose
            semi-axes along the eigenvectors are $\sqrt{2c/\lambda_i}$, so the ratio of its
            axes is $\sqrt{\lambda_{\max}/\lambda_{\min}} = \sqrt\kappa$: the condition number
            of M03 is the bowl's narrowness. Move $\kappa$ and watch the steepest direction
            (orange) turn away from the direction to the minimum (green).
            """),
            kappa1,
        ]
    )
    return (kappa1,)


@app.cell
def _(alt, ellipses, kappa1, learn, math, mo, np, pl):
    _th = math.radians(30)
    _R = np.array([[math.cos(_th), -math.sin(_th)], [math.sin(_th), math.cos(_th)]])
    _A = _R @ np.diag([float(kappa1.value), 1.0]) @ _R.T
    _xs = np.array([1.0, 1.0])
    _x0 = _xs + np.array([-1.5, 0.8])
    _g = _A @ (_x0 - _xs)
    _to = _xs - _x0
    _cos = float(np.clip(-_g @ _to / (np.linalg.norm(_g) * np.linalg.norm(_to)), -1, 1))
    _angle = math.degrees(math.acos(_cos))
    _c0 = 0.5 * float((_x0 - _xs) @ _A @ (_x0 - _xs))
    _rings = ellipses(_A, _xs, [_c0 * s for s in (0.05, 0.2, 0.5, 1.0)])
    _arrows = pl.DataFrame(
        {
            "x": [_x0[0], _x0[0] - _g[0] / np.linalg.norm(_g), _x0[0], _xs[0]],
            "y": [_x0[1], _x0[1] - _g[1] / np.linalg.norm(_g), _x0[1], _xs[1]],
            "which": ["steepest descent", "steepest descent", "to the minimum", "to the minimum"],
        }
    )
    _sx = alt.Scale(domain=[-1.5, 3.5])
    _sy = alt.Scale(domain=[-1.5, 3.5])
    _chart = alt.Chart(_rings).mark_line(color=learn.charts.MUTED, strokeWidth=1, clip=True).encode(
        x=alt.X("x:Q", scale=_sx, axis=alt.Axis(tickCount=5)),
        y=alt.Y("y:Q", scale=_sy, axis=alt.Axis(tickCount=5)),
        detail="level:N",
        order="i:Q",
    ) + alt.Chart(_arrows).mark_line(point=True, strokeWidth=3).encode(
        x="x:Q",
        y="y:Q",
        color=alt.Color("which:N", scale=alt.Scale(range=list(learn.charts.SERIES[1:]))),
    )
    mo.vstack(
        [
            learn.style(_chart, width=340, height=340),
            mo.md(
                rf"""
                | $\kappa$ | axis ratio $\sqrt\kappa$ | angle between $-\nabla f$ and $x^* - x_0$ |
                |---|---|---|
                | {kappa1.value} | {math.sqrt(kappa1.value):.2f} | {_angle:.1f}° |

                At $\kappa = 1$ the bowl is round and the gradient points at the minimum. As
                $\kappa$ grows the gradient points across the valley, at nearly a right angle to
                where you want to go. Every method below is a different answer to that.
                """
            ),
        ]
    )


@app.cell
def _(learn):
    learn.breaks(learn.bank.breaks("m04", 1))


@app.cell
def _(learn, mo):
    step_q = learn.Question(
        prompt="On $f = 5x^2 + y^2$ (so $A = \\mathrm{diag}(10, 2)$, window $t < 0.2$), "
        "which fixed step converges fastest: $0.05$, $1/6$ or $0.19$?",
        options={
            "0.19, the largest step inside the window": (
                "Large is not fast. At $t = 0.19$ the stiff mode is multiplied by "
                "$1 - 1.9 = -0.9$ each step: it oscillates and decays slowly."
            ),
            "0.05, the cautious step": (
                "At $t = 0.05$ the soft mode is multiplied by $1 - 0.1 = 0.9$: it crawls. "
                "It ties with $0.19$, whose stiff mode decays by $0.9$ in size too."
            ),
            "1/6, which balances the two modes": (
                "$t = 2/(\\lambda_{\\min} + \\lambda_{\\max}) = 1/6$ makes the two factors "
                "$1 - 10/6 = -2/3$ and $1 - 2/6 = 2/3$ equal in size, the smallest possible "
                "worst case."
            ),
        },
        answer="1/6, which balances the two modes",
        revisit="m04 §2",
    )
    step_pred = learn.predict(step_q)
    mo.vstack(
        [
            mo.md(r"""
            ## 2. Gradient descent and the step window

            Gradient descent takes $x_{k+1} = x_k - t\,\nabla f(x_k)$ with a fixed step $t$.
            Subtract the fixed point $x^* = x^* - t\,\nabla f(x^*)$ and use $\nabla f = Ae$:

            $$
            e_{k+1} = (I - tA)\,e_k .
            $$

            The error is multiplied by the same matrix every step. Along eigenvector $i$ it is
            multiplied by $1 - t\lambda_i$, so every mode decays only if
            $|1 - t\lambda_i| < 1$ for all $i$:

            $$
            0 < t < \frac{2}{\lambda_{\max}} .
            $$

            The largest curvature sets the limit. The speed is set by the worst factor,
            $\max_i |1 - t\lambda_i|$.
            """),
            step_pred,
        ]
    )
    return step_pred, step_q


@app.cell
def _(mo):
    step2 = mo.ui.slider(0.01, 0.25, value=0.05, step=0.005, label="step t")
    return (step2,)


@app.cell
def _(alt, descend, ellipses, learn, mo, np, pl, plane, step2, step_pred, step_q):
    _A = np.diag([10.0, 2.0])
    _b = np.zeros(2)
    _x0 = np.array([1.0, 1.0])
    _path = descend(_A, _b, _x0, step2.value, 30)
    _rings = ellipses(_A, np.zeros(2), [0.05, 0.3, 1.0, 3.0, 6.0])
    _factors = [abs(1 - step2.value * lam) for lam in (10.0, 2.0)]
    _runs = []
    for _label, _t in (("t = 0.05", 0.05), ("t = 1/6", 1 / 6), ("t = 0.19", 0.19)):
        _p = descend(_A, _b, _x0, _t, 60)
        _runs.append(pl.DataFrame({"k": np.arange(len(_p)), "error": np.linalg.norm(_p, axis=1), "step": _label}))
    _race = alt.Chart(pl.concat(_runs)).mark_line().encode(
        x=alt.X("k:Q", title="iteration k"),
        y=alt.Y("error:Q", scale=alt.Scale(type="log"), title="|e_k|"),
        color=alt.Color("step:N", sort=["t = 0.05", "t = 1/6", "t = 0.19"]),
        strokeDash=alt.StrokeDash(
            "step:N",
            scale=alt.Scale(domain=["t = 0.05", "t = 1/6", "t = 0.19"], range=[[1, 0], [1, 0], [6, 4]]),
        ),
    )
    learn.reveal(
        step_q,
        step_pred.value,
        mo.vstack(
            [
                learn.style(_race),
                mo.md(
                    "Factors per step: $t = 0.05$ gives $\\max(0.5, 0.9) = 0.9$, $t = 0.19$ "
                    "gives $\\max(0.9, 0.62) = 0.9$, and $t = 1/6$ gives $2/3$. The worst factor is "
                    "smallest when the two extreme factors are equal and opposite, "
                    "$t^* = 2/(\\lambda_{\\min} + \\lambda_{\\max}) = 1/6$. The $0.05$ and "
                    "$0.19$ lines lie on top of each other (the dashed one is $0.19$): the same "
                    "rate, with the slow mode on opposite axes. "
                    "Now move the step and watch the path."
                ),
                step2,
                learn.style(plane(_rings, _path, np.zeros(2), 1.3), width=320, height=320),
                mo.md(
                    rf"""
                    | step $t$ | stiff mode $\lvert 1 - 10t\rvert$ | soft mode $\lvert 1 - 2t\rvert$ | error after 30 steps |
                    |---|---|---|---|
                    | {step2.value:.3f} | {_factors[0]:.3f} | {_factors[1]:.3f} | {np.linalg.norm(_path[-1]):.2e} |

                    Above $t = 0.2$ the stiff factor passes 1 and the $x$ coordinate grows
                    while it flips sign each step.
                    """
                ),
            ]
        ),
    )


@app.cell
def _(learn, mo):
    mo.vstack(
        [
            learn.source_file(
                "solvers/ot-solve/src/kernels/gradient.rs",
                start=95,
                end=126,
                note="The browser kernel behind the book's gradient figure: one-dimensional, "
                "$f = \\tfrac12 a x^2 - bx$, so the window is $0 < t < 2/a$. The step is two "
                "lines (`grad`, `next`); it flags `Unstable` once $|x| > 10^6$.",
            ),
            learn.breaks(learn.bank.breaks("m04", 2)),
        ]
    )


@app.cell
def _(mo):
    kappa3 = mo.ui.slider(2, 200, value=20, step=1, label="κ for the run below")
    mo.vstack(
        [
            mo.md(r"""
            ## 3. Conditioning sets the speed

            At the best fixed step the worst factor is

            $$
            |1 - t^*\lambda_{\min}| = 1 - \frac{2\lambda_{\min}}{\lambda_{\min} + \lambda_{\max}}
            = \frac{\kappa - 1}{\kappa + 1}.
            $$

            So the step count to cut the error by $1/\varepsilon$ is about
            $\ln(1/\varepsilon) / \ln\frac{\kappa+1}{\kappa-1} \approx \tfrac{\kappa}{2}\ln(1/\varepsilon)$:
            linear in $\kappa$.

            **Exact line search.** Choose $t$ each step to minimise $f(x_k - t g_k)$ along
            $g_k = \nabla f(x_k)$. Setting the derivative in $t$ to zero,
            $-g_k^{\mathsf T}(A(x_k - tg_k) - b) = 0$, gives

            $$
            t_k = \frac{g_k^{\mathsf T} g_k}{g_k^{\mathsf T} A g_k},
            \qquad g_{k+1}^{\mathsf T} g_k = 0 .
            $$

            The second equation is the same condition read at the new point: each new gradient
            is perpendicular to the last step, which in a narrow bowl is a zig-zag. The
            Kantorovich inequality bounds the $A$-norm error by the same
            $(\kappa-1)/(\kappa+1)$ per step, and the start $x_0 \propto (1/\lambda_1, 1/\lambda_2)$
            attains it. The line search removes the need to know $\lambda_{\max}$; it does not
            remove the dependence on $\kappa$.
            """),
        ]
    )
    return (kappa3,)


@app.cell
def _(alt, descend, ellipses, kappa3, learn, math, mo, np, pl, plane, try_pred, try_q):
    def _worst(kappa, eps=1e-6):
        A = np.diag([float(kappa), 1.0])
        x = np.array([1.0 / kappa, 1.0])
        start, n = math.sqrt(x @ A @ x), 0
        while math.sqrt(x @ A @ x) > eps * start:
            g = A @ x
            x = x - (g @ g) / (g @ A @ g) * g
            n += 1
        return n

    _k = float(kappa3.value)
    _A = np.diag([_k, 1.0])
    _path = descend(_A, np.zeros(2), [1.0 / _k, 1.0], None, 40)
    _errA = np.sqrt(np.einsum("ij,jk,ik->i", _path, _A, _path))
    _measured = (_errA[20] / _errA[0]) ** (1 / 20)
    _rho = (_k - 1) / (_k + 1)
    _rows = pl.DataFrame({"k": np.arange(len(_errA)), "A-norm error": _errA})
    _decay = alt.Chart(_rows).mark_line(point=True).encode(
        x=alt.X("k:Q", title="iteration k"), y=alt.Y("A-norm error:Q", scale=alt.Scale(type="log"))
    )
    _rings = ellipses(_A, np.zeros(2), [0.5 * s for s in (0.02, 0.1, 0.3, 0.6, 1.0)])
    _n100 = _worst(100)
    _sd100 = math.log(1e6) / math.log(101 / 99)
    _cg100 = math.log(1e6) / math.log(11 / 9)
    learn.reveal(
        try_q,
        try_pred.value,
        mo.vstack(
            [
                mo.md(
                    f"Measured at $\\kappa = 100$: **{_n100} steps** to cut the $A$-norm error "
                    f"by $10^6$; the factor predicts {_sd100:.0f}. Conjugate gradients' factor "
                    f"predicts {_cg100:.0f} (§4). Move $\\kappa$ to see the zig-zag and the rate."
                ),
                kappa3,
                mo.hstack(
                    [
                        learn.style(plane(_rings, _path, np.zeros(2), 1.05), width=300, height=300),
                        learn.style(_decay, width=300, height=300),
                    ]
                ),
                mo.md(
                    rf"""
                    | $\kappa$ | predicted factor $\frac{{\kappa-1}}{{\kappa+1}}$ | measured factor (20 steps) | steps to $10^{{-6}}$ |
                    |---|---|---|---|
                    | {kappa3.value} | {_rho:.4f} | {_measured:.4f} | {_worst(_k)} |

                    The measured factor is M01's observed rate: the slope of $\log$ error
                    against $k$, read over 20 steps. From the worst start it equals the bound.
                    """
                ),
            ]
        ),
    )


@app.cell
def _(learn, mo):
    mo.vstack(
        [
            learn.watch_out(
                "Stopping when the gradient is small, and reading that as a small error.",
                "The gradient is $Ae$, so $\\|e\\| \\le \\|\\nabla f\\| / \\lambda_{\\min}$. Along "
                "the floor of a narrow valley $\\lambda_{\\min}$ is small, and a tiny gradient "
                "sits beside a large error. Since also $\\|e\\| \\ge \\|\\nabla f\\| / \\lambda_{\\max}$, "
                "one gradient size can mean errors a factor $\\kappa$ apart. A residual in M03 "
                "behaves the same way.",
                "divide the gradient tolerance by an estimate of $\\lambda_{\\min}$, or confirm "
                "with the observed rate that the run is still contracting rather than stalled.",
            ),
            learn.breaks(learn.bank.breaks("m04", 3)),
        ]
    )


@app.cell
def _(learn, mo):
    cg_q = learn.Question(
        prompt="CG on the book's Poisson kernel with 64 cells: 62 unknowns, $\\kappa \\approx 1600$, "
        "constant load. How many iterations to cut the residual by $10^9$?",
        options={
            "about 430, from the square-root-of-kappa bound": (
                "The bound $2\\big((\\sqrt\\kappa-1)/(\\sqrt\\kappa+1)\\big)^k$ holds for any "
                "right-hand side, so it is pessimistic for this one. Finite termination comes first."
            ),
            "62, one per unknown": (
                "That is the general guarantee in exact arithmetic. This load is symmetric about "
                "the midpoint, so it only touches half of the eigenvectors."
            ),
            "31": (
                "CG finishes in as many steps as there are distinct eigenvalues present in the "
                "starting residual. A constant load is symmetric, so only the 31 symmetric sine "
                "modes appear."
            ),
        },
        answer="31",
        revisit="m04 §4",
    )
    cg_pred = learn.predict(cg_q)
    mo.vstack(
        [
            mo.md(r"""
            ## 4. Conjugate gradients

            Steepest descent forgets: a later step can undo progress along an earlier direction.
            Choose instead directions that are **$A$-conjugate**, $p_i^{\mathsf T} A p_j = 0$ for
            $i \ne j$. Then an exact line search along $p_k$ leaves the error's components along
            earlier directions untouched, so after $k$ steps $x_k$ minimises $f$ over the whole
            Krylov space $x_0 + \operatorname{span}\{r_0, Ar_0, \dots, A^{k-1}r_0\}$. Each new
            direction needs only the last one,
            $p_{k+1} = r_{k+1} + \beta_k p_k$ with $\beta_k = r_{k+1}^{\mathsf T}r_{k+1}/r_k^{\mathsf T}r_k$,
            so the cost per step is one product with $A$, as for steepest descent.

            Minimising over a Krylov space means the error is $e_k = P_k(A)e_0$ for the best
            polynomial of degree $k$ with $P_k(0) = 1$. Two consequences:

            - **Finite termination.** If $e_0$ involves $m$ distinct eigenvalues, a degree-$m$
              polynomial vanishes on all of them, so CG is exact after at most $m \le n$ steps.
            - **The rate.** A Chebyshev polynomial on $[\lambda_{\min}, \lambda_{\max}]$ gives

            $$
            \frac{\|e_k\|_A}{\|e_0\|_A} \le 2\left(\frac{\sqrt\kappa - 1}{\sqrt\kappa + 1}\right)^{k}.
            $$

            The square root is the whole gain: $\kappa = 10^4$ costs steepest descent about
            $5000$ steps per factor $e$ and CG about $50$.
            """),
            cg_pred,
        ]
    )
    return cg_pred, cg_q


@app.cell
def _(mo):
    cells4 = mo.ui.dropdown(["8", "16", "32", "64"], value="64", label="cells")
    return (cells4,)


@app.cell
def _(alt, cells4, cg_pred, cg_q, learn, math, mo, np, pl):
    _cells = int(cells4.value)
    _n = _cells - 2
    _h = 1.0 / (_cells - 1)
    _T = 2 * np.eye(_n) - np.eye(_n, k=1) - np.eye(_n, k=-1)
    _b = np.full(_n, _h * _h)
    _lam = np.linalg.eigvalsh(_T)
    _kappa = _lam[-1] / _lam[0]
    _x, _r, _p = np.zeros(_n), _b.copy(), _b.copy()
    _cg = [1.0]
    while _cg[-1] > 1e-9:
        _Ap = _T @ _p
        _rs = _r @ _r
        _alpha = _rs / (_p @ _Ap)
        _x, _r = _x + _alpha * _p, _r - _alpha * _Ap
        _p = _r + (_r @ _r) / _rs * _p
        _cg.append(math.sqrt(_r @ _r) / math.sqrt(_b @ _b))
    _r = _b.copy()
    _sd = [1.0]
    while _sd[-1] > 1e-9:
        _Ar = _T @ _r
        _r = _r - (_r @ _r) / (_r @ _Ar) * _Ar
        _sd.append(math.sqrt(_r @ _r) / math.sqrt(_b @ _b))
    _show = 4 * len(_cg)
    _frame = pl.concat(
        [
            pl.DataFrame({"k": np.arange(len(_cg)), "residual": _cg, "method": "conjugate gradients"}),
            pl.DataFrame({"k": np.arange(_show), "residual": _sd[:_show], "method": "steepest descent"}),
        ]
    )
    _chart = alt.Chart(_frame).mark_line().encode(
        x=alt.X("k:Q", title="iteration k"),
        y=alt.Y("residual:Q", scale=alt.Scale(type="log"), title="relative residual"),
        color="method:N",
    )
    _sq = math.sqrt(_kappa)
    _bound = math.log(2e9) / math.log((_sq + 1) / (_sq - 1))
    _modes = int(np.sum(np.abs(np.linalg.eigh(_T)[1].T @ _b) > 1e-12 * np.linalg.norm(_b)))
    learn.reveal(
        cg_q,
        cg_pred.value,
        mo.vstack(
            [
                cells4,
                learn.style(_chart),
                mo.md(
                    rf"""
                    | cells | unknowns | $\kappa$ | modes in $b$ | CG steps | $\sqrt\kappa$ bound | steepest descent steps |
                    |---|---|---|---|---|---|---|
                    | {_cells} | {_n} | {_kappa:.0f} | {_modes} | **{len(_cg) - 1}** | {_bound:.0f} | {len(_sd) - 1} |

                    CG stops when it has used one step per mode present in the load, here
                    half the unknowns, long before the bound bites. Steepest descent is
                    shown for four times as many steps and has barely started. Doubling the
                    cells roughly quadruples $\kappa$, so steepest descent's count grows
                    about fourfold and CG's bound about twofold: change the cells to compare.
                    """
                ),
            ]
        ),
    )


@app.cell
def _(learn, mo):
    mo.vstack(
        [
            learn.source_file(
                "solvers/ot-solve/src/kernels/cg.rs",
                start=139,
                end=157,
                note="One CG iteration in the browser kernel: one product with the Laplacian, "
                "two dot products ($p^{\\mathsf T}Ap$ and $r^{\\mathsf T}r$), two vector updates, "
                "and the new direction $p = r + \\beta p$. It stops at a relative residual of $10^{-9}$.",
            ),
            learn.breaks(learn.bank.breaks("m04", 4)),
        ]
    )


@app.cell
def _(math, mo, np):
    def _parts(p):
        D = np.array([[1.0, 3.0], [1.0, -3.0], [-1.0, 0.0]])
        e = np.exp(D @ p - 0.1)
        return D.T @ e, D.T @ (e[:, None] * D)

    _xs = np.array([-0.5 * math.log(2), 0.0])
    _p = np.array([2.0, 0.5])
    _err = []
    for _ in range(8):
        _err.append(float(np.linalg.norm(_p - _xs)))
        _g, _H = _parts(_p)
        _p = _p - np.linalg.solve(_H, _g)
    _lines = []
    for _k, _e in enumerate(_err):
        _order = (
            f"{math.log(_e / _err[_k - 1]) / math.log(_err[_k - 1] / _err[_k - 2]):.2f}"
            if _k >= 2 and _e > 1e-15
            else "—"
        )
        _lines.append(f"| {_k} | {_e:.2e} | {_order} |")
    _table = "| $k$ | error $\\|x_k - x^*\\|$ | observed order |\n|---|---|---|\n" + "\n".join(_lines)
    mo.vstack(
        [
            mo.md(r"""
            ## 5. Newton and Gauss–Newton

            Descent methods use the slope only. Newton also uses the curvature: minimise the
            quadratic model $f(x_k) + g_k^{\mathsf T} s + \tfrac12 s^{\mathsf T} H_k s$, whose
            minimiser solves

            $$
            H_k\, s_k = -\nabla f(x_k), \qquad x_{k+1} = x_k + s_k .
            $$

            On the quadratic of §1, $H = A$ and $s_0 = -A^{-1}(Ax_0 - b)$, so
            $x_1 = A^{-1}b$ in one step: the Newton step **is** the linear solve, and its cost is
            the solve. On a general smooth $f$ the model is exact to second order, and near a
            minimum with $H$ positive definite the error obeys $\|e_{k+1}\| \le C\|e_k\|^2$.

            Measure it as in M01. Below, Newton on the convex function
            $f(x, y) = e^{x+3y-0.1} + e^{x-3y-0.1} + e^{-x-0.1}$, minimum at
            $(-\tfrac12\ln 2, 0)$, from $(2, 0.5)$. The observed order is
            $p_k = \log(e_k/e_{k-1}) / \log(e_{k-1}/e_{k-2})$.
            """),
            mo.md(_table),
            mo.md(
                "The first rows are pre-asymptotic, far enough away that the model is poor. "
                "Then the order settles at 2: each step doubles the number of correct digits, "
                "until the error meets the floor of double precision."
            ),
        ]
    )


@app.cell
def _(learn, mo, np):
    def _rosen(p):
        return (1 - p[0]) ** 2 + 100 * (p[1] - p[0] ** 2) ** 2

    def _newton(p):
        x, y = p
        g = np.array([-2 * (1 - x) - 400 * x * (y - x * x), 200 * (y - x * x)])
        H = np.array([[2 - 400 * (y - x * x) + 800 * x * x, -400 * x], [-400 * x, 200.0]])
        return p - np.linalg.solve(H, g)

    _p = np.array([-1.2, 1.0])
    _fs = [_rosen(_p)]
    for _ in range(2):
        _p = _newton(_p)
        _fs.append(_rosen(_p))
    learn.watch_out(
        "Taking the full Newton step far from the minimum, as if it always went downhill.",
        f"On Rosenbrock's function from $(-1.2, 1)$ the pure Newton steps take $f$ from "
        f"{_fs[0]:.1f} to {_fs[1]:.2f} and then up to {_fs[2]:.0f}. The model is only "
        "trusted near its centre; far away it predicts a minimum that is not there, and "
        "where $H$ is not positive definite the step heads for a saddle or a maximum.",
        "accept a Newton step only if $f$ falls enough (a backtracking line search), or "
        "limit its length (a trust region). Close to the minimum the full step is accepted "
        "and the quadratic rate returns.",
    )


@app.cell
def _(mo):
    noise5 = mo.ui.slider(0.0, 5.0, value=1.0, step=0.5, label="size of the misfit in the data")
    mo.vstack(
        [
            mo.md(r"""
            **Gauss–Newton.** A fit is a minimum of $f(x) = \tfrac12\|r(x)\|^2$, with
            residuals $r_i = \text{model}_i(x) - \text{data}_i$ and Jacobian $J = \partial r/\partial x$.
            Differentiating twice,

            $$
            \nabla f = J^{\mathsf T} r, \qquad
            \nabla^2 f = J^{\mathsf T} J + \textstyle\sum_i r_i \nabla^2 r_i .
            $$

            Gauss–Newton drops the second term, which needs second derivatives and is small
            when the residuals are, and solves $J^{\mathsf T}J\,s = -J^{\mathsf T}r$. Those are
            the normal equations of the linear least-squares problem
            $\min_s \|Js + r\|$, and $\kappa(J^{\mathsf T}J) = \kappa(J)^2$ (M03), so a careful
            code solves that problem by QR on $J$ instead of forming $J^{\mathsf T}J$. With a
            zero residual at the fit the dropped term vanishes there and the rate is Newton's;
            with a misfit it is linear. Fitting a tyre model to rig data, a system the book's
            optimisation page lists, is this problem.

            Below: fit $y = c\,e^{\lambda t}$ to nine points from $c = 2$, $\lambda = -0.5$,
            plus a fixed misfit pattern you can scale, starting at $c = 1$, $\lambda = 0$.
            """),
            noise5,
        ]
    )
    return (noise5,)


@app.cell
def _(learn, mo, noise5, np):
    _t = np.linspace(0, 4, 9)
    _y = 2 * np.exp(-0.5 * _t) + noise5.value * np.array([0.05, -0.08, 0.06, -0.03, 0.07, -0.06, 0.02, -0.05, 0.04])
    _p = np.array([1.0, 0.0])
    _path = [_p]
    for _ in range(40):
        _e = np.exp(_p[1] * _t)
        _J = np.column_stack([_e, _p[0] * _t * _e])
        _p = _p - np.linalg.solve(_J.T @ _J, _J.T @ (_p[0] * _e - _y))
        _path.append(_p)
    _err = [float(np.linalg.norm(q - _p)) for q in _path[:9]]
    _lines = [
        f"| {k} | {e:.2e} | " + (f"{e / _err[k - 1]:.1e}" if k and _err[k - 1] > 0 and e > 1e-14 else "—") + " |"
        for k, e in enumerate(_err)
    ]
    _rows = "| $k$ | error to the fit | ratio $e_k / e_{k-1}$ |\n|---|---|---|\n" + "\n".join(_lines)
    _misfit = 0.5 * float(np.sum((_p[0] * np.exp(_p[1] * _t) - _y) ** 2))
    mo.vstack(
        [
            mo.md(_rows),
            mo.md(
                rf"""
                Fit $c = {_p[0]:.4f}$, $\lambda = {_p[1]:.4f}$, with residual
                $\tfrac12\|r\|^2$ = {_misfit:.2e}; $\kappa(J) = {np.linalg.cond(_J):.2f}$ and
                $\kappa(J^{{\mathsf T}}J) = {np.linalg.cond(_J.T @ _J):.2f}$. At zero misfit the
                ratio itself collapses towards zero: quadratic. With a misfit it levels off at a
                constant, which is linear convergence, and the constant grows with the misfit.
                """
            ),
            learn.breaks(learn.bank.breaks("m04", 5)),
        ]
    )


@app.cell
def _(learn, mo, np):
    _K = np.diag([2.0, 3.0])
    _B = np.array([[1.0, 1.0]])
    _M = np.block([[_K, _B.T], [_B, np.zeros((1, 1))]])
    _sol = np.linalg.solve(_M, np.array([1.0, 1.0, 0.84]))
    _eig = np.linalg.eigvalsh(_M)
    ladder_q = learn.Question(
        prompt="Replace the rigid rule by a bush of stiffness $k$ and raise $k$ from $10^4$ to "
        "$10^{14}$. The distance from the rigid answer",
        options={
            "keeps falling like 1/k": (
                "In exact arithmetic it would. In doubles the Hessian $K + kB^{\\mathsf T}B$ has "
                "condition number about $k$, and its rounding error grows with it."
            ),
            "falls like 1/k, then grows again": (
                "Model error about $C/k$ plus rounding about $\\epsilon\\,\\kappa \\propto \\epsilon k$. "
                "The sum is M01's V: a best stiffness, and worse on both sides of it."
            ),
            "falls like 1/k, then levels off at machine epsilon": (
                "A floor would need the rounding to stay fixed. It grows with $\\kappa$, which "
                "grows with $k$, so the curve turns up rather than flattening."
            ),
        },
        answer="falls like 1/k, then grows again",
        revisit="m04 §6",
    )
    ladder_pred = learn.predict(ladder_q)
    mo.vstack(
        [
            mo.md(
                rf"""
                ## 6. Constraints: the KKT system and the compliant spring

                Minimise $\tfrac12 u^{{\mathsf T}}Ku - f^{{\mathsf T}}u$ subject to $Bu = g$. Add a
                multiplier $p$ per constraint and make the Lagrangian
                $\mathcal L = \tfrac12 u^{{\mathsf T}}Ku - f^{{\mathsf T}}u + p^{{\mathsf T}}(Bu - g)$
                stationary in both:

                $$
                \begin{{pmatrix}} K & B^{{\mathsf T}} \\ B & 0 \end{{pmatrix}}
                \begin{{pmatrix}} u \\ p \end{{pmatrix}}
                = \begin{{pmatrix}} f \\ g \end{{pmatrix}} .
                $$

                This is the **KKT system**, and $B^{{\mathsf T}}p$ is the force the rule exerts:
                $p$ is the reaction. The book's example, $K = \mathrm{{diag}}(2, 3)$,
                $f = (1, 1)$, $B = (1\ \ 1)$, $g = 0.84$, gives $u = ({_sol[0]:.3f}, {_sol[1]:.3f})$
                and $p = {_sol[2]:.3f}$. The matrix is symmetric but its eigenvalues are
                {", ".join(f"{v:.3f}" for v in _eig)}: **indefinite**. The solution is a saddle
                point of $\mathcal L$, not a minimum, so CG does not apply; MINRES, a
                Schur-complement method or a direct factorisation with pivoting does.

                **The compliant version.** Replace the rigid rule by a stiff bush of stiffness $k$:
                $E_k(u) = \tfrac12 u^{{\mathsf T}}Ku - f^{{\mathsf T}}u + \tfrac{{k}}{{2}}\|Bu - g\|^2$.
                Its minimum solves the SPD system $(K + kB^{{\mathsf T}}B)u = f + kB^{{\mathsf T}}g$,
                and the bush force $p_k = k(Bu_k - g)$ is the multiplier. Writing
                $Bu_k - p_k/k = g$ gives the regularised KKT system with $-1/k$ in the corner:
                rigid is compliance zero. This is the S track's bushed suspension, and its
                stiffness ladder is the test below.
                """
            ),
            ladder_pred,
        ]
    )
    return ladder_pred, ladder_q


@app.cell
def _(mo):
    stiff6 = mo.ui.slider(0, 16, value=4, step=0.5, label="log10 of the bush stiffness k")
    return (stiff6,)


@app.cell
def _(alt, ladder_pred, ladder_q, learn, mo, np, pl, stiff6):
    _K = np.diag([2.0, 3.0])
    _f = np.array([1.0, 1.0])
    _B = np.array([[1.0, 1.0]])
    _rigid = np.linalg.solve(np.block([[_K, _B.T], [_B, np.zeros((1, 1))]]), np.r_[_f, 0.84])

    def _bushed(k):
        H = _K + k * _B.T @ _B
        u = np.linalg.solve(H, _f + k * 0.84 * _B[0])
        return u, k * float(_B[0] @ u - 0.84), float(np.linalg.cond(H))

    _ks = 10.0 ** np.arange(0, 16.01, 0.25)
    _dist = [max(float(np.linalg.norm(_bushed(k)[0] - _rigid[:2])), 1e-17) for k in _ks]
    _frame = pl.DataFrame({"k": _ks, "distance": _dist})
    _u, _pk, _cond = _bushed(10.0**stiff6.value)
    _chart = alt.Chart(_frame).mark_line(point=True).encode(
        x=alt.X("k:Q", scale=alt.Scale(type="log"), title="bush stiffness k"),
        y=alt.Y("distance:Q", scale=alt.Scale(type="log"), title="distance from the rigid answer"),
    ) + alt.Chart(pl.DataFrame({"k": [10.0**stiff6.value]})).mark_rule(strokeDash=[4, 4]).encode(x="k:Q")
    _best = _ks[int(np.argmin(_dist))]
    learn.reveal(
        ladder_q,
        ladder_pred.value,
        mo.vstack(
            [
                stiff6,
                learn.style(_chart),
                mo.md(
                    rf"""
                    | $k$ | $u_k$ | bush force $p_k$ | rigid $p$ | $\kappa(K + kB^{{\mathsf T}}B)$ |
                    |---|---|---|---|---|
                    | $10^{{{stiff6.value:g}}}$ | ({_u[0]:.6f}, {_u[1]:.6f}) | {_pk:.6f} | {_rigid[2]:.6f} | {_cond:.1e} |

                    The distance falls tenfold per decade of $k$ and is smallest near
                    $k = 10^{{{np.log10(_best):.2f}}}$; above that the conditioning, about $k$,
                    costs more than the bush's softness. The force $p_k$ loses its digits first,
                    because it is $k$ times a tiny violation $Bu_k - g$: the multiplier page's
                    "right displacements, wrong forces". A ladder of stiffnesses that keeps
                    falling is the evidence; one very stiff run is not.
                    """
                ),
                learn.breaks(learn.bank.breaks("m04", 6)),
            ]
        ),
    )


@app.cell
def _(learn, mo):
    faded_a = learn.numeric(
        "**Practice A (steps partly filled).** A quadratic's Hessian has eigenvalues $0.5$ and "
        "$8$. Then $\\kappa = 8 / 0.5 = \\;?$, and steepest descent at the best fixed step "
        "contracts the error by $(\\kappa - 1)/(\\kappa + 1)$ per step. Enter that factor.",
        step=0.001,
    )
    mo.vstack([mo.md("## Practice"), faded_a])
    return (faded_a,)


@app.cell
def _(faded_a, learn):
    learn.check(
        faded_a.value,
        answer=(8 / 0.5 - 1) / (8 / 0.5 + 1),
        tolerance=0.002,
        worked="$\\kappa = 16$, so the factor is $15/17 \\approx 0.882$, reached at "
        "$t^* = 2/(0.5 + 8) \\approx 0.235$.",
    )


@app.cell
def _(learn, mo):
    faded_b = learn.numeric(
        "**Practice B (with a hint).** An SPD system has $\\kappa = 400$. Using the CG bound "
        "$2\\big((\\sqrt\\kappa - 1)/(\\sqrt\\kappa + 1)\\big)^k \\le 10^{-6}$, enter the "
        "smallest whole number of iterations $k$ that guarantees a $10^{-6}$ reduction in "
        "the $A$-norm.",
        step=1,
    )
    mo.vstack(
        [
            faded_b,
            learn.hint(
                "$\\sqrt{400} = 20$, so the factor is $19/21$.",
                "Take logs: $k \\ge \\ln(2 \\times 10^{6}) / \\ln(21/19)$, then round up.",
            ),
        ]
    )
    return (faded_b,)


@app.cell
def _(faded_b, learn, math):
    learn.check(
        faded_b.value,
        answer=math.ceil(math.log(2e6) / math.log(21 / 19)),
        tolerance=1,
        worked="$\\ln(2 \\times 10^6) \\approx 14.51$ and $\\ln(21/19) \\approx 0.1001$, so "
        "$k \\ge 144.97$: **145** iterations. Steepest descent's factor $399/401$ would need "
        "about 2760.",
    )


@app.cell
def _(learn):
    faded_c = learn.numeric(
        "**Practice C (on your own).** With $K = \\mathrm{diag}(2, 3)$, $f = (1, 1)$ and the "
        "rule $u_1 + u_2 = 1$, solve the KKT system and enter the multiplier $p$.",
        step=0.001,
    )
    faded_c
    return (faded_c,)


@app.cell
def _(faded_c, learn, np):
    learn.check(
        faded_c.value,
        answer=float(np.linalg.solve([[2, 0, 1], [0, 3, 1], [1, 1, 0]], [1, 1, 1])[2]),
        tolerance=0.002,
        worked="From the first two rows $u_1 = (1 - p)/2$ and $u_2 = (1 - p)/3$. The rule gives "
        "$(1 - p)(1/2 + 1/3) = 1$, so $1 - p = 6/5$ and $p = -0.2$, with $u = (0.6, 0.4)$. "
        "That is the Schur complement $S = BK^{-1}B^{\\mathsf T} = 5/6$ at work.",
    )


@app.cell
def _(learn, mo):
    mixed = [
        learn.Question(
            prompt="A sparse SPD system with $10^6$ unknowns and $\\kappa \\approx 10^4$. Which method, and why?",
            options={
                "Newton's method, because it converges quadratically": (
                    "On a quadratic Newton's step is the solve itself, so it only renames the "
                    "problem: you still need a solver for $Ax = b$."
                ),
                "Conjugate gradients, preconditioned: about the square root of kappa steps": (
                    "One sparse product per step and $\\sqrt{\\kappa} = 100$ sets the scale; a "
                    "preconditioner shrinks the effective $\\kappa$ further."
                ),
                "Gradient descent at the best fixed step": (
                    "Its count grows like $\\kappa$: about $5000$ steps per factor $e$, a hundred "
                    "times CG's."
                ),
            },
            answer="Conjugate gradients, preconditioned: about the square root of kappa steps",
            revisit="m04 §4",
        ),
        learn.Question(
            prompt="An unknown solver's error goes $10^{-2}, 10^{-4}, 10^{-8}$ over three steps. Which is it most likely?",
            options={
                "Gradient descent on a well-conditioned problem": (
                    "A linear method multiplies by a fixed factor: $10^{-2}, 10^{-4}, 10^{-6}$. "
                    "Here the exponent doubles."
                ),
                "Conjugate gradients at its bound": (
                    "The CG bound is a fixed factor per step too, so it is linear in the M01 sense."
                ),
                "Newton's method near the minimum": (
                    "M01's observed order: $\\log(10^{-8}/10^{-4})/\\log(10^{-4}/10^{-2}) = 2$, "
                    "the signature of Newton."
                ),
            },
            answer="Newton's method near the minimum",
            revisit="m01 §3",
        ),
        learn.Question(
            prompt="A Gauss–Newton fit has $\\kappa(J) = 10^5$. How should each step's linear least-squares problem be solved?",
            options={
                "By QR on J, because the normal equations square the condition number": (
                    "$\\kappa(J^{\\mathsf T}J) = 10^{10}$ would leave about six digits in "
                    "doubles; QR works with $\\kappa(J)$ and keeps about eleven (M03)."
                ),
                "By Cholesky on the normal equations, because J-transpose-J is SPD": (
                    "It is SPD, but forming it squares $\\kappa$ to $10^{10}$ and throws "
                    "away digits before the solve starts."
                ),
                "By gradient descent on the sum of squares": (
                    "Its step count grows like $\\kappa(J^{\\mathsf T}J) = 10^{10}$; it would "
                    "never finish."
                ),
            },
            answer="By QR on J, because the normal equations square the condition number",
            revisit="m04 §5",
        ),
    ]
    mixed_form = learn.quiz(mixed, confidence=False)
    mo.vstack([mo.md("**Mixed practice.** Which method, and why?"), mixed_form])
    return mixed, mixed_form


@app.cell
def _(learn, mixed, mixed_form):
    learn.feedback(mixed, mixed_form.value)


@app.cell
def _(learn, mo):
    final = learn.quiz(learn.bank.questions("m04"))
    mo.vstack([mo.md("## Check yourself (closed book)"), final])
    return (final,)


@app.cell
def _(final, learn, mo):
    mo.vstack(
        [
            learn.feedback(learn.bank.questions("m04"), final.value),
            learn.takeaways(
                [
                    "Minimising $\\tfrac12 x^{\\mathsf T}Ax - b^{\\mathsf T}x$ with $A$ SPD is "
                    "solving $Ax = b$; the gap to the minimum is $\\tfrac12\\|e\\|_A^2$.",
                    "A fixed step needs $0 < t < 2/\\lambda_{\\max}$; the best one contracts by "
                    "$(\\kappa - 1)/(\\kappa + 1)$, so the step count grows like $\\kappa$.",
                    "A line search fixes the length, not the direction: steepest descent still "
                    "zig-zags at the same rate.",
                    "CG makes each direction $A$-conjugate: exact after as many steps as there "
                    "are eigenvalues in play, and about $\\sqrt\\kappa$ steps per factor otherwise.",
                    "Newton adds the curvature and converges with order 2; Gauss–Newton drops "
                    "the residual term and is as fast only when the fit is exact.",
                    "A constraint adds a multiplier and an indefinite KKT matrix; a stiff spring "
                    "approximates it with error $\\sim 1/k$ until conditioning $\\sim k$ wins.",
                ]
            ),
            learn.connection(
                "Pick one minimisation you have run or relied on (a fit, a training run, a "
                "solver's equilibrium). What was its condition number likely to be, and what "
                "told you it had converged?"
            ),
            learn.answers(
                {
                    "Practice A": "$\\kappa = 16$, factor $15/17 \\approx 0.882$.",
                    "Practice B": "$k = 145$.",
                    "Practice C": "$p = -0.2$, $u = (0.6, 0.4)$.",
                    "Mixed practice": "preconditioned CG; Newton (order 2); QR on $J$.",
                }
            ),
            learn.derivations(learn.bank.derived("m04")),
        ]
    )


if __name__ == "__main__":
    app.run()
