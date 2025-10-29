#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Converted from Jupyter Notebook: notebook.ipynb
Conversion Date: 2025-10-29T06:07:44.585Z
"""

from flask import Flask, request, jsonify
import math

app = Flask(__name__)

def analyze_loan(P, balances):
    def round_to_nearest_quarter(num):
        return round(num * 4) / 4

    def clean_balance(balances):
        if not balances:
            return []
        cleaned = [balances[0]]
        for i in range(1, len(balances)):
            if balances[i] != balances[i - 1]:
                cleaned.append(balances[i])
        return cleaned

    def get_valid_last_three(balances):
        if len(balances) < 4:
            return -1, -1, -1

        for i in range(len(balances) - 3, -1, -1):
            Pi = balances[i]
            Pi1 = balances[i + 1]
            Pi2 = balances[i + 2]

            if (Pi - Pi1) <= 0 or (Pi1 - Pi2) <= 0:
                continue

            try:
                r = ((Pi1 - Pi2) / (Pi - Pi1)) - 1
                r_percent = r * 100
            except ZeroDivisionError:
                continue

            if 0.67 <= r_percent <= 6.67:
                return Pi, Pi1, Pi2

        return -1, -1, -1

    def calculate_interest_rate(Pi, Pi1, Pi2):
        if Pi == -1:
            return -1
        try:
            r = ((Pi1 - Pi2) / (Pi - Pi1)) - 1
            r_percent = r * 100
            if not (0.67 <= r_percent <= 6.67):
                return -1
            return r_percent
        except ZeroDivisionError:
            return -1

    def calculate_emi(Pi, Pi1, rate):
        if rate <= 0:
            return -1
        emi = (Pi - Pi1) + (Pi * rate / 100)
        return round(emi)

    def calculate_tenure(P, E, rate):
        if rate <= 0 or E <= 0:
            return -1
        r = rate / 100
        try:
            n = -math.log(1 - (P * r / E)) / math.log(1 + r)
            return round(n)
        except (ValueError, ZeroDivisionError):
            return -1

    # ---- Main Execution ----
    balances = clean_balance(balances)
    Pi, Pi1, Pi2 = get_valid_last_three(balances)
    roi = calculate_interest_rate(Pi, Pi1, Pi2)

    if roi == -1:
        return None

    annual_rate = round_to_nearest_quarter(roi * 12)
    monthly_rate = annual_rate / 12

    emi = calculate_emi(Pi1, Pi2, monthly_rate)
    if emi == -1:
        return None

    tenure = calculate_tenure(P, emi, monthly_rate)
    if tenure == -1:
        return None

    return {
        "annual_rate": annual_rate,
        "emi": emi,
        "tenure_months": tenure
    }

# --- Flask Routes ---
@app.route("/", methods=["GET"])
def home():
    return "Loan Analyzer API is running ✅"

@app.route("/analyze", methods=["POST"])
def analyze():
    data = request.get_json()
    P = data.get("P")
    balances = data.get("balances")

    if not isinstance(P, (int, float)) or not isinstance(balances, list):
        return jsonify({"error": "Invalid input"}), 400

    result = analyze_loan(P, balances)
    if result is None:
        return jsonify({"error": "Could not determine loan details."}), 400

    return jsonify(result)

if __name__ == "__main__":
    # Important for Render — bind to 0.0.0.0 and use port 5000
    app.run(host="0.0.0.0", port=5000)