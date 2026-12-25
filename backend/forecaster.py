import numpy as np
from sklearn.linear_model import BayesianRidge
from sklearn.preprocessing import PolynomialFeatures
from typing import Dict, List, Any, Optional

class ResourceForecaster:
    """
    Phase 2 Advanced AI/ML Probabilistic Forecasting Engine.
    Uses Bayesian Polynomial Ridge Regression (scikit-learn BayesianRidge)
    to model non-linear trajectory curvature (acceleration / saturation)
    and compute mathematically rigorous 95% Bayesian Credible Fan Intervals.
    """
    def __init__(self):
        self.poly_degree = 2
        self.poly = PolynomialFeatures(degree=self.poly_degree, include_bias=False)

    def forecast(self, history: List[Dict[str, Any]]) -> Dict[str, Any]:
        if len(history) < 5:
            return {
                "status": "CALIBRATING",
                "model_name": "Bayesian Polynomial Ridge Regressor",
                "message": "Collecting telemetry samples to train Bayesian prior distribution...",
                "trend_curvature": "CALIBRATING",
                "bayesian_alpha": 0.0,
                "bayesian_lambda": 0.0,
                "disk_tte_hours": None,
                "memory_trend_slope": 0.0,
                "cpu_trend_direction": "STABLE",
                "projections": []
            }

        timestamps = [h["timestamp"] for h in history]
        t_raw = np.array(timestamps)
        t_relative = (t_raw - t_raw[0]).reshape(-1, 1)  # Seconds from start of window

        # Ensure non-zero time progression
        if np.ptp(t_relative) <= 0.0:
            t_relative = np.arange(len(history), dtype=float).reshape(-1, 1)

        # -------------------------------------------------------------
        # 1. Bayesian Ridge Regression on Storage Trajectory
        # -------------------------------------------------------------
        disk_used = np.array([h["disk"]["used_gb"] for h in history], dtype=float)
        disk_total = float(history[-1]["disk"]["total_gb"])
        disk_free = float(history[-1]["disk"]["free_gb"])

        X_disk_poly = self.poly.fit_transform(t_relative)
        disk_model = BayesianRidge(compute_score=True, max_iter=300)
        disk_model.fit(X_disk_poly, disk_used)

        # Rate of change at current time t_now
        t_now_sec = float(t_relative[-1][0])
        t_now_poly = self.poly.transform([[t_now_sec]])
        t_next_poly = self.poly.transform([[t_now_sec + 1.0]])
        disk_slope_gb_sec = float(disk_model.predict(t_next_poly)[0] - disk_model.predict(t_now_poly)[0])

        disk_tte_hours = None
        disk_tte_text = "Stable (No exhaustion risk)"

        if disk_slope_gb_sec > 0.00001:
            seconds_to_full = max(0.0, disk_free / disk_slope_gb_sec)
            hours_to_full = seconds_to_full / 3600.0
            disk_tte_hours = round(hours_to_full, 1)

            if hours_to_full < 24.0:
                disk_tte_text = f"CRITICAL: Storage full in ~{hours_to_full:.1f} hours"
            elif hours_to_full < 72.0:
                disk_tte_text = f"WARNING: Storage full in ~{hours_to_full / 24.0:.1f} days"
            else:
                disk_tte_text = f"Storage full in ~{hours_to_full / 24.0:.1f} days"
        elif disk_free < 5.0:
            disk_tte_text = "URGENT: Low space (<5 GB remaining)"

        # -------------------------------------------------------------
        # 2. Bayesian Polynomial Ridge Regression on Memory Trajectory
        # -------------------------------------------------------------
        mem_pcts = np.array([h["memory"]["percent"] for h in history], dtype=float)
        current_mem = float(mem_pcts[-1])

        X_mem_poly = self.poly.fit_transform(t_relative)
        mem_model = BayesianRidge(compute_score=True, max_iter=300)
        mem_model.fit(X_mem_poly, mem_pcts)

        # Instantaneous velocity (% per min) and non-linear acceleration curvature
        mem_now = float(mem_model.predict(t_now_poly)[0])
        mem_plus_60s = float(mem_model.predict(self.poly.transform([[t_now_sec + 60.0]]))[0])
        mem_slope_pct_min = round(mem_plus_60s - mem_now, 2)

        # Quadratic curvature coefficient w2
        # w = [w1, w2] for degree=2 without bias
        coefs = mem_model.coef_
        curvature = "LINEAR"
        if len(coefs) >= 2:
            w2 = coefs[1]
            if abs(w2) > 1e-5:
                curvature = "ACCELERATING (Quadratic Leak)" if w2 > 0 else "DECELERATING (Saturating)"

        if mem_slope_pct_min > 0.4:
            mem_trend_text = f"Trending UP (+{mem_slope_pct_min}%/min, {curvature})"
        elif mem_slope_pct_min < -0.4:
            mem_trend_text = f"Trending DOWN ({mem_slope_pct_min}%/min)"
        else:
            mem_trend_text = "Stable trajectory (Nominal)"

        # -------------------------------------------------------------
        # 3. CPU Momentum Direction
        # -------------------------------------------------------------
        cpu_vals = [h["cpu"]["total_percent"] for h in history]
        recent_avg = float(np.mean(cpu_vals[-5:]) if len(cpu_vals) >= 5 else np.mean(cpu_vals))
        older_avg = float(np.mean(cpu_vals[:5]) if len(cpu_vals) >= 10 else recent_avg)

        if recent_avg - older_avg > 15.0:
            cpu_trend = "RISING"
        elif older_avg - recent_avg > 15.0:
            cpu_trend = "FALLING"
        else:
            cpu_trend = "STABLE"

        # -------------------------------------------------------------
        # 4. Generate 60-Minute Bayesian Posterior Predictions (Fan Chart)
        # -------------------------------------------------------------
        projections = []
        future_minutes = [0, 10, 20, 30, 40, 50, 60]
        future_times_sec = np.array([[t_now_sec + (m * 60.0)] for m in future_minutes])
        future_poly = self.poly.transform(future_times_sec)

        # Bayesian predictive distributions with exact posterior variance
        mem_preds_mean, mem_preds_std = mem_model.predict(future_poly, return_std=True)
        disk_preds_mean, _ = disk_model.predict(future_poly, return_std=True)

        # Calculate exact Non-Linear RAM TTE in minutes
        ram_tte_minutes = None
        if mem_slope_pct_min > 0.3:
            for m_step in range(1, 180):
                step_poly = self.poly.transform([[t_now_sec + (m_step * 60.0)]])
                val = float(mem_model.predict(step_poly)[0])
                if val >= 98.0:
                    ram_tte_minutes = float(m_step)
                    break
            if ram_tte_minutes is None:
                remaining_pct = max(0.0, 98.0 - current_mem)
                ram_tte_minutes = round(remaining_pct / max(0.1, mem_slope_pct_min), 1)

        for i, m in enumerate(future_minutes):
            proj_mem = min(100.0, max(0.0, round(float(mem_preds_mean[i]), 1)))
            std_err = float(mem_preds_std[i])
            uncertainty_spread = round(1.96 * max(1.2, std_err), 1)
            
            ram_upper = min(100.0, round(proj_mem + uncertainty_spread, 1))
            ram_lower = max(0.0, round(proj_mem - uncertainty_spread, 1))

            proj_disk_gb = min(disk_total, max(0.0, float(disk_preds_mean[i])))
            proj_disk_pct = round((proj_disk_gb / disk_total) * 100.0, 1)

            projections.append({
                "minute": f"+{m}m" if m > 0 else "Now",
                "projected_ram_percent": proj_mem,
                "projected_disk_percent": proj_disk_pct,
                "ram_upper_bound": ram_upper,
                "ram_lower_bound": ram_lower,
                "uncertainty_spread": uncertainty_spread
            })

        return {
            "status": "ACTIVE",
            "model_name": "Bayesian Polynomial Ridge Regressor (scikit-learn)",
            "model_type": "Probabilistic Bayesian ML",
            "trend_curvature": curvature,
            "bayesian_alpha": round(float(mem_model.alpha_), 4),
            "bayesian_lambda": round(float(mem_model.lambda_), 4),
            "disk_tte_hours": disk_tte_hours,
            "disk_tte_text": disk_tte_text,
            "ram_tte_minutes": ram_tte_minutes,
            "memory_slope_pct_min": mem_slope_pct_min,
            "memory_trend_text": mem_trend_text,
            "cpu_trend_direction": cpu_trend,
            "confidence_level": "95% Bayesian Credible Interval",
            "projections": projections
        }
