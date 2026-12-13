"""
Projet 7 - Optimisation des hyperparamètres des modèles de séries temporelles
Microsoft Stock Price Forecasting
Methods: ARIMA, LSTM, Bayesian Optimization
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import warnings
warnings.filterwarnings('ignore')

from scipy.optimize import minimize
from scipy.stats import norm

# ─────────────────────────────────────────────
# 1. DATA LOADING & PREPROCESSING
# ─────────────────────────────────────────────

print("=" * 60)
print("  Projet 7 — Séries Temporelles : ARIMA + LSTM")
print("=" * 60)

df = pd.read_csv('MicrosoftStock.csv', parse_dates=['date'])
df = df.sort_values('date').reset_index(drop=True)
series = df['close'].values.astype(float)
dates  = df['date'].values

print(f"\n[Données] {len(series)} observations — {df['date'].min().date()} → {df['date'].max().date()}")
print(f"  Close min={series.min():.2f}  max={series.max():.2f}  mean={series.mean():.2f}")

# Train / Test split  (80/20)
split = int(len(series) * 0.8)
train, test = series[:split], series[split:]
train_dates, test_dates = dates[:split], dates[split:]
print(f"  Train: {split} pts  |  Test: {len(test)} pts")

# ─────────────────────────────────────────────
# 2. HELPER UTILITIES
# ─────────────────────────────────────────────

def rmse(y_true, y_pred):
    return np.sqrt(np.mean((np.array(y_true) - np.array(y_pred))**2))

def mae(y_true, y_pred):
    return np.mean(np.abs(np.array(y_true) - np.array(y_pred)))

def mape(y_true, y_pred):
    y_true, y_pred = np.array(y_true), np.array(y_pred)
    return np.mean(np.abs((y_true - y_pred) / y_true)) * 100

# ─────────────────────────────────────────────
# 3. ARIMA (from scratch with scipy)
# ─────────────────────────────────────────────

class ARIMA:
    """ARIMA(p,d,q) implemented with scipy optimization."""

    def __init__(self, p=1, d=1, q=1):
        self.p = p
        self.d = d
        self.q = q
        self.phi   = None  # AR params
        self.theta = None  # MA params
        self.mu    = None  # intercept
        self.residuals_ = None

    def _difference(self, x, d):
        for _ in range(d):
            x = np.diff(x)
        return x

    def _integrate(self, diff_series, first_vals, d):
        result = diff_series.copy()
        for i in range(d):
            result = np.cumsum(np.concatenate([[first_vals[d - 1 - i]], result]))
        return result

    def _neg_log_likelihood(self, params, y):
        p, q = self.p, self.q
        mu    = params[0]
        phi   = params[1:1+p]
        theta = params[1+p:1+p+q]
        sigma2 = max(params[-1]**2, 1e-6)

        n = len(y)
        errors = np.zeros(n)
        for t in range(n):
            pred = mu
            for i in range(p):
                if t - i - 1 >= 0:
                    pred += phi[i] * y[t - i - 1]
            for j in range(q):
                if t - j - 1 >= 0:
                    pred += theta[j] * errors[t - j - 1]
            errors[t] = y[t] - pred

        nll = 0.5 * n * np.log(2 * np.pi * sigma2) + 0.5 * np.sum(errors**2) / sigma2
        return nll

    def fit(self, series):
        self.orig_series = series.copy()
        self.first_vals  = series[:self.d].copy() if self.d > 0 else []
        y = self._difference(series, self.d)

        n_params = 1 + self.p + self.q + 1  # mu + phi + theta + sigma
        x0 = np.zeros(n_params)
        x0[-1] = np.std(y)

        result = minimize(
            self._neg_log_likelihood, x0, args=(y,),
            method='Nelder-Mead',
            options={'maxiter': 5000, 'xatol': 1e-4, 'fatol': 1e-4}
        )
        params = result.x
        self.mu    = params[0]
        self.phi   = params[1:1+self.p]
        self.theta = params[1+self.p:1+self.p+self.q]

        # Compute residuals
        errors = np.zeros(len(y))
        for t in range(len(y)):
            pred = self.mu
            for i in range(self.p):
                if t - i - 1 >= 0:
                    pred += self.phi[i] * y[t - i - 1]
            for j in range(self.q):
                if t - j - 1 >= 0:
                    pred += self.theta[j] * errors[t - j - 1]
            errors[t] = y[t] - pred
        self.residuals_  = errors
        self.fitted_diff_ = y
        return self

    def forecast(self, steps):
        y    = self.fitted_diff_.copy()
        errs = self.residuals_.copy()
        preds_diff = []
        for _ in range(steps):
            pred = self.mu
            for i in range(self.p):
                if len(y) - i - 1 >= 0:
                    pred += self.phi[i] * y[-i-1]
            for j in range(self.q):
                if len(errs) - j - 1 >= 0:
                    pred += self.theta[j] * errs[-j-1]
            preds_diff.append(pred)
            y    = np.append(y, pred)
            errs = np.append(errs, 0)

        # Re-integrate
        preds = np.array(preds_diff)
        if self.d > 0:
            last_val = self.orig_series[-1]
            for _ in range(self.d):
                preds = np.cumsum(np.concatenate([[last_val], preds]))[1:]
        return preds

# ─────────────────────────────────────────────
# 4. LSTM (numpy — single-layer)
# ─────────────────────────────────────────────

class SimpleLSTM:
    """Minimal LSTM cell + linear output, trained via BPTT approximation."""

    def __init__(self, hidden_size=32, seq_len=20, epochs=200, lr=0.001):
        self.H  = hidden_size
        self.L  = seq_len
        self.epochs = epochs
        self.lr = lr
        self._init_weights()

    def _sigmoid(self, x): return 1.0 / (1.0 + np.exp(-np.clip(x, -15, 15)))
    def _tanh(self, x):    return np.tanh(np.clip(x, -15, 15))

    def _init_weights(self):
        H, I = self.H, 1
        scale = 0.1
        # Gates: forget, input, gate, output  (rows = 4*H, cols = H+I)
        self.W  = np.random.randn(4*H, H+I) * scale
        self.b  = np.zeros(4*H)
        # Output layer
        self.Wy = np.random.randn(1, H) * scale
        self.by = np.zeros(1)

    def _forward(self, x_seq):
        """x_seq: (T, 1) → returns h_seq (T, H), c_seq (T, H)"""
        T, H = len(x_seq), self.H
        h = np.zeros(H)
        c = np.zeros(H)
        h_seq, c_seq = [], []
        for t in range(T):
            inp = np.concatenate([h, x_seq[t]])
            z   = self.W @ inp + self.b
            f   = self._sigmoid(z[:H])
            i   = self._sigmoid(z[H:2*H])
            g   = self._tanh(z[2*H:3*H])
            o   = self._sigmoid(z[3*H:])
            c   = f * c + i * g
            h   = o * self._tanh(c)
            h_seq.append(h.copy())
            c_seq.append(c.copy())
        return np.array(h_seq), np.array(c_seq)

    def _predict_from_h(self, h):
        return (self.Wy @ h + self.by)[0]

    def _normalize(self, arr):
        self.mu_  = arr.mean()
        self.std_ = arr.std() + 1e-8
        return (arr - self.mu_) / self.std_

    def _denorm(self, arr):
        return arr * self.std_ + self.mu_

    def _make_sequences(self, series):
        X, y = [], []
        for i in range(len(series) - self.L):
            X.append(series[i:i+self.L])
            y.append(series[i+self.L])
        return np.array(X), np.array(y)

    def fit(self, series, verbose=False):
        norm_s = self._normalize(series)
        X, y = self._make_sequences(norm_s)
        losses = []
        for epoch in range(self.epochs):
            total_loss = 0
            # Stochastic gradient — one random mini-batch per epoch
            idx = np.random.permutation(len(X))[:32]
            # Numerical gradient (finite differences on a few key params)
            # — simplified but stable for demonstration
            for k in idx:
                x_seq = X[k].reshape(-1, 1)
                h_seq, _ = self._forward(x_seq)
                h_last   = h_seq[-1]
                pred     = self._predict_from_h(h_last)
                err      = pred - y[k]
                total_loss += err**2

                # Output layer grad
                dWy = (err * h_last).reshape(1, -1)
                dby = np.array([err])
                # Back to LSTM last step — gradient w.r.t h_last
                dh = (self.Wy.T * err).flatten()

                # Simple gradient step (truncated BPTT depth=1)
                inp = np.concatenate([h_seq[-2] if len(h_seq) > 1 else np.zeros(self.H),
                                      x_seq[-1]])
                z   = self.W @ inp + self.b
                H   = self.H
                f, i_g, g, o = (self._sigmoid(z[:H]), self._sigmoid(z[H:2*H]),
                                 self._tanh(z[2*H:3*H]), self._sigmoid(z[3*H:]))
                c_prev = np.zeros(H)
                c_t    = f * c_prev + i_g * g

                do   = dh * self._tanh(c_t)
                dh_c = dh * o * (1 - self._tanh(c_t)**2)
                df   = dh_c * c_prev
                di   = dh_c * g
                dg   = dh_c * i_g
                dc   = np.zeros(H)

                dz = np.concatenate([
                    df * f * (1-f),
                    di * i_g * (1-i_g),
                    dg * (1-g**2),
                    do * o * (1-o)
                ])
                dW = np.outer(dz, inp)
                db = dz

                self.W  -= self.lr * dW
                self.b  -= self.lr * db
                self.Wy -= self.lr * dWy
                self.by -= self.lr * dby

            losses.append(total_loss / len(idx))
            if verbose and (epoch + 1) % 50 == 0:
                print(f"    Epoch {epoch+1:3d}/{self.epochs}  loss={losses[-1]:.4f}")
        self.losses_ = losses
        self.norm_series_ = norm_s
        return self

    def predict(self, series):
        norm_s = (series - self.mu_) / self.std_
        X, _ = self._make_sequences(norm_s)
        preds = []
        for k in range(len(X)):
            x_seq = X[k].reshape(-1, 1)
            h_seq, _ = self._forward(x_seq)
            preds.append(self._predict_from_h(h_seq[-1]))
        return self._denorm(np.array(preds))

    def forecast(self, history, steps):
        norm_h = (np.array(history) - self.mu_) / self.std_
        preds  = []
        buf    = list(norm_h[-self.L:])
        for _ in range(steps):
            x_seq = np.array(buf[-self.L:]).reshape(-1, 1)
            h_seq, _ = self._forward(x_seq)
            p = self._predict_from_h(h_seq[-1])
            preds.append(p)
            buf.append(p)
        return self._denorm(np.array(preds))

# ─────────────────────────────────────────────
# 5. BAYESIAN OPTIMIZATION (Gaussian Process)
# ─────────────────────────────────────────────

class GaussianProcessBO:
    """
    Simple Bayesian optimization using a Gaussian Process surrogate
    and Expected Improvement acquisition.
    """

    def __init__(self, bounds, n_init=5, n_iter=10):
        self.bounds = np.array(bounds)   # shape (n_params, 2)
        self.n_init = n_init
        self.n_iter = n_iter
        self.X_obs  = []
        self.y_obs  = []

    def _rbf_kernel(self, X1, X2, length_scale=1.0, sigma_f=1.0):
        X1 = np.atleast_2d(X1)
        X2 = np.atleast_2d(X2)
        diff = X1[:, None, :] - X2[None, :, :]
        sq_dist = np.sum(diff**2, axis=-1)
        return sigma_f**2 * np.exp(-0.5 * sq_dist / length_scale**2)

    def _gp_predict(self, X_test, noise=1e-4):
        X_obs = np.array(self.X_obs)
        y_obs = np.array(self.y_obs)
        K     = self._rbf_kernel(X_obs, X_obs) + noise * np.eye(len(X_obs))
        K_s   = self._rbf_kernel(X_obs, X_test)
        K_ss  = self._rbf_kernel(X_test, X_test) + 1e-8 * np.eye(len(X_test))
        try:
            L       = np.linalg.cholesky(K)
            alpha   = np.linalg.solve(L.T, np.linalg.solve(L, y_obs))
            mu      = K_s.T @ alpha
            v       = np.linalg.solve(L, K_s)
            sigma   = np.sqrt(np.maximum(np.diag(K_ss - v.T @ v), 0))
        except np.linalg.LinAlgError:
            mu    = np.zeros(len(X_test))
            sigma = np.ones(len(X_test))
        return mu, sigma

    def _expected_improvement(self, X_test, xi=0.01):
        mu, sigma = self._gp_predict(X_test)
        best_y    = min(self.y_obs)
        Z = (best_y - mu - xi) / (sigma + 1e-9)
        EI = (best_y - mu - xi) * norm.cdf(Z) + sigma * norm.pdf(Z)
        EI[sigma < 1e-10] = 0.0
        return EI

    def _random_sample(self, n):
        return np.random.uniform(self.bounds[:, 0], self.bounds[:, 1], size=(n, len(self.bounds)))

    def _next_point(self, n_candidates=200):
        candidates = self._random_sample(n_candidates)
        ei = self._expected_improvement(candidates)
        return candidates[np.argmax(ei)]

    def optimize(self, objective, verbose=True):
        """Minimize `objective(params)`."""
        history = {'params': [], 'scores': []}
        # Initial random exploration
        X_init = self._random_sample(self.n_init)
        for x in X_init:
            score = objective(x)
            self.X_obs.append(x)
            self.y_obs.append(score)
            history['params'].append(x.copy())
            history['scores'].append(score)
            if verbose:
                print(f"  [Init]  params={np.round(x,2)}  score={score:.4f}")

        # Bayesian iterations
        for it in range(self.n_iter):
            x_next = self._next_point()
            score  = objective(x_next)
            self.X_obs.append(x_next)
            self.y_obs.append(score)
            history['params'].append(x_next.copy())
            history['scores'].append(score)
            best_so_far = min(self.y_obs)
            if verbose:
                print(f"  [BO {it+1:2d}] params={np.round(x_next,2)}  score={score:.4f}  best={best_so_far:.4f}")

        best_idx    = np.argmin(self.y_obs)
        history['best_params'] = history['params'][best_idx]
        history['best_score']  = history['scores'][best_idx]
        return history

# ─────────────────────────────────────────────
# 6. ARIMA WITH BAYESIAN OPTIMIZATION
# ─────────────────────────────────────────────

print("\n" + "=" * 60)
print("  [ARIMA] Bayesian Optimization des hyperparamètres p, q")
print("=" * 60)

# Use a rolling validation window for ARIMA
VAL_SIZE = 50
val_train = train[:-VAL_SIZE]
val_test  = train[-VAL_SIZE:]

def arima_objective(params):
    p = max(1, int(round(params[0])))
    q = max(0, int(round(params[1])))
    try:
        model = ARIMA(p=p, d=1, q=q)
        model.fit(val_train)
        preds = model.forecast(VAL_SIZE)
        return rmse(val_test, preds)
    except Exception:
        return 999.0

print("\nRecherche des meilleurs hyperparamètres ARIMA(p,1,q)...")
bo_arima = GaussianProcessBO(bounds=[[1,5],[0,4]], n_init=4, n_iter=8)
arima_history = bo_arima.optimize(arima_objective, verbose=True)

best_p = max(1, int(round(arima_history['best_params'][0])))
best_q = max(0, int(round(arima_history['best_params'][1])))
print(f"\n  ✓ Meilleurs paramètres ARIMA → p={best_p}, d=1, q={best_q}")
print(f"  ✓ Meilleur RMSE validation   → {arima_history['best_score']:.4f}")

# Fit final ARIMA on all training data
print("\nAjustement ARIMA final sur les données d'entraînement...")
arima_model = ARIMA(p=best_p, d=1, q=best_q)
arima_model.fit(train)
arima_preds = arima_model.forecast(len(test))
print(f"  RMSE test  : {rmse(test, arima_preds):.4f}")
print(f"  MAE  test  : {mae(test, arima_preds):.4f}")
print(f"  MAPE test  : {mape(test, arima_preds):.2f}%")

# ─────────────────────────────────────────────
# 7. LSTM WITH BAYESIAN OPTIMIZATION
# ─────────────────────────────────────────────

print("\n" + "=" * 60)
print("  [LSTM] Bayesian Optimization des hyperparamètres")
print("=" * 60)

def lstm_objective(params):
    hidden = max(8, int(round(params[0])))
    seq    = max(5,  int(round(params[1])))
    lr     = float(params[2])
    try:
        model = SimpleLSTM(hidden_size=hidden, seq_len=seq, epochs=80, lr=lr)
        model.fit(val_train)
        preds = model.forecast(val_train, VAL_SIZE)
        return rmse(val_test[:len(preds)], preds[:len(val_test)])
    except Exception:
        return 999.0

print("\nRecherche des meilleurs hyperparamètres LSTM...")
bo_lstm = GaussianProcessBO(bounds=[[8,64],[5,30],[0.0005,0.01]], n_init=4, n_iter=8)
lstm_history = bo_lstm.optimize(lstm_objective, verbose=True)

best_h   = max(8, int(round(lstm_history['best_params'][0])))
best_seq = max(5, int(round(lstm_history['best_params'][1])))
best_lr  = float(lstm_history['best_params'][2])
print(f"\n  ✓ Meilleurs params LSTM → hidden={best_h}, seq_len={best_seq}, lr={best_lr:.5f}")
print(f"  ✓ Meilleur RMSE validation → {lstm_history['best_score']:.4f}")

# Fit final LSTM
print("\nAjustement LSTM final...")
lstm_model = SimpleLSTM(hidden_size=best_h, seq_len=best_seq, epochs=150, lr=best_lr)
lstm_model.fit(train, verbose=True)
lstm_preds = lstm_model.forecast(train, len(test))
print(f"  RMSE test  : {rmse(test, lstm_preds):.4f}")
print(f"  MAE  test  : {mae(test, lstm_preds):.4f}")
print(f"  MAPE test  : {mape(test, lstm_preds):.2f}%")

# ─────────────────────────────────────────────
# 8. RESULTS SUMMARY
# ─────────────────────────────────────────────

print("\n" + "=" * 60)
print("  RÉSUMÉ DES PERFORMANCES")
print("=" * 60)
print(f"  {'Modèle':<30} {'RMSE':>8} {'MAE':>8} {'MAPE':>8}")
print("-" * 60)
print(f"  {'ARIMA('+str(best_p)+',1,'+str(best_q)+')':<30} {rmse(test,arima_preds):>8.4f} {mae(test,arima_preds):>8.4f} {mape(test,arima_preds):>7.2f}%")
print(f"  {'LSTM (optimisé)':<30} {rmse(test,lstm_preds):>8.4f} {mae(test,lstm_preds):>8.4f} {mape(test,lstm_preds):>7.2f}%")
print("=" * 60)

# ─────────────────────────────────────────────
# 9. VISUALIZATIONS
# ─────────────────────────────────────────────

plt.style.use('seaborn-v0_8-darkgrid')
fig = plt.figure(figsize=(18, 22))
gs  = gridspec.GridSpec(4, 2, figure=fig, hspace=0.45, wspace=0.3)

BLUE   = '#2E86AB'
ORANGE = '#E84855'
GREEN  = '#3BB273'
PURPLE = '#7B2D8B'
GRAY   = '#AAAAAA'

# ── Plot 1: Full time series
ax1 = fig.add_subplot(gs[0, :])
ax1.plot(dates[:split], train, color=BLUE, lw=1.2, label='Données entraînement')
ax1.plot(dates[split:], test,  color=GRAY, lw=1.2, label='Données test')
ax1.set_title('Microsoft (MSFT) — Prix de clôture historique', fontsize=14, fontweight='bold')
ax1.set_xlabel('Date')
ax1.set_ylabel('Prix (USD)')
ax1.legend()
ax1.axvline(x=dates[split], color='red', linestyle='--', alpha=0.6, label='Train/Test split')

# ── Plot 2: ARIMA forecast
ax2 = fig.add_subplot(gs[1, :])
ax2.plot(dates[split-50:split], train[-50:], color=BLUE, lw=1.5, label='Train (fin)')
ax2.plot(dates[split:], test,         color=GRAY,   lw=1.5, label='Valeurs réelles')
ax2.plot(dates[split:], arima_preds,  color=ORANGE, lw=1.8, linestyle='--', label=f'ARIMA({best_p},1,{best_q}) prévisions')
ax2.fill_between(dates[split:],
                 arima_preds - 1.96*rmse(test,arima_preds),
                 arima_preds + 1.96*rmse(test,arima_preds),
                 alpha=0.15, color=ORANGE, label='IC 95%')
ax2.set_title(f'ARIMA({best_p},1,{best_q}) — Prévisions vs Réel  |  RMSE={rmse(test,arima_preds):.2f}', fontsize=13, fontweight='bold')
ax2.set_xlabel('Date')
ax2.set_ylabel('Prix (USD)')
ax2.legend()

# ── Plot 3: LSTM forecast
ax3 = fig.add_subplot(gs[2, :])
ax3.plot(dates[split-50:split], train[-50:], color=BLUE,   lw=1.5, label='Train (fin)')
ax3.plot(dates[split:], test,                color=GRAY,   lw=1.5, label='Valeurs réelles')
ax3.plot(dates[split:], lstm_preds,          color=GREEN,  lw=1.8, linestyle='--', label='LSTM prévisions')
ax3.fill_between(dates[split:],
                 lstm_preds - 1.96*rmse(test,lstm_preds),
                 lstm_preds + 1.96*rmse(test,lstm_preds),
                 alpha=0.15, color=GREEN, label='IC 95%')
ax3.set_title(f'LSTM (optimisé) — Prévisions vs Réel  |  RMSE={rmse(test,lstm_preds):.2f}', fontsize=13, fontweight='bold')
ax3.set_xlabel('Date')
ax3.set_ylabel('Prix (USD)')
ax3.legend()

# ── Plot 4: Bayesian Optimization convergence - ARIMA
ax4 = fig.add_subplot(gs[3, 0])
scores_arima = arima_history['scores']
best_so_far  = [min(scores_arima[:i+1]) for i in range(len(scores_arima))]
ax4.plot(scores_arima, 'o-', color=ORANGE, alpha=0.6, label='Score par itération')
ax4.plot(best_so_far, 's--', color='darkred', lw=2, label='Meilleur score')
ax4.axvline(x=bo_arima.n_init-1, color='gray', linestyle=':', label='Fin init. aléatoire')
ax4.set_title('Convergence BO — ARIMA', fontsize=12, fontweight='bold')
ax4.set_xlabel('Itération')
ax4.set_ylabel('RMSE (validation)')
ax4.legend(fontsize=8)

# ── Plot 5: Bayesian Optimization convergence - LSTM
ax5 = fig.add_subplot(gs[3, 1])
scores_lstm = lstm_history['scores']
best_lstm   = [min(scores_lstm[:i+1]) for i in range(len(scores_lstm))]
ax5.plot(scores_lstm, 'o-', color=GREEN, alpha=0.6, label='Score par itération')
ax5.plot(best_lstm, 's--', color='darkgreen', lw=2, label='Meilleur score')
ax5.axvline(x=bo_lstm.n_init-1, color='gray', linestyle=':', label='Fin init. aléatoire')
ax5.set_title('Convergence BO — LSTM', fontsize=12, fontweight='bold')
ax5.set_xlabel('Itération')
ax5.set_ylabel('RMSE (validation)')
ax5.legend(fontsize=8)

fig.suptitle(
    'Projet 7 — Optimisation des hyperparamètres des modèles de séries temporelles\nMicrosoft Stock Price (MSFT)',
    fontsize=15, fontweight='bold', y=0.98
)

# Change the output path to fit your needs:
plt.savefig('/home/uns/Desktop/tmp_projects/STATISTIQUES MULTIVARIEES ET SERIES CHRONOLOGIQUES/code/msft_timeseries_results.png', dpi=150, bbox_inches='tight')
print("\n[Graphique enregistré] msft_timeseries_results.png")

# ─────────────────────────────────────────────
# 10. METRICS COMPARISON CHART
# ─────────────────────────────────────────────

fig2, axes = plt.subplots(1, 3, figsize=(14, 5))
models = ['ARIMA', 'LSTM']
rmse_vals = [rmse(test,arima_preds), rmse(test,lstm_preds)]
mae_vals  = [mae(test,arima_preds),  mae(test,lstm_preds)]
mape_vals = [mape(test,arima_preds), mape(test,lstm_preds)]
colors_bar = [ORANGE, GREEN]

for ax, metric, vals, title in zip(
    axes,
    ['RMSE', 'MAE', 'MAPE (%)'],
    [rmse_vals, mae_vals, mape_vals],
    ['RMSE — Erreur quadratique', 'MAE — Erreur absolue', 'MAPE — % erreur']
):
    bars = ax.bar(models, vals, color=colors_bar, edgecolor='white', width=0.5)
    ax.set_title(title, fontsize=12, fontweight='bold')
    ax.set_ylabel(metric)
    for bar, val in zip(bars, vals):
        ax.text(bar.get_x() + bar.get_width()/2., bar.get_height() + max(vals)*0.02,
                f'{val:.3f}', ha='center', va='bottom', fontsize=11, fontweight='bold')
    ax.set_ylim(0, max(vals)*1.2)

fig2.suptitle('Comparaison des performances — ARIMA vs LSTM', fontsize=14, fontweight='bold')
plt.tight_layout()
# Change the output path to fit your needs:
plt.savefig('/home/uns/Desktop/tmp_projects/STATISTIQUES MULTIVARIEES ET SERIES CHRONOLOGIQUES/code/msft_metrics_comparison.png', dpi=150, bbox_inches='tight')
print("[Graphique enregistré] msft_metrics_comparison.png")

plt.close('all')
print("\n✅ Projet terminé avec succès!")
