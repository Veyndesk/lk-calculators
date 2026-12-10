# Sri Lanka Calculators by Veyndesk

**Live:** https://veyndesk.github.io/lk-calculators/

Free calculators for Sri Lanka. Everything runs in the browser; nothing you enter is uploaded. Results are estimates.

| Calculator | Link |
|---|---|
| 🪪 NIC number decoder (birthday, gender, old ↔ new NIC) | https://veyndesk.github.io/lk-calculators/nic/ |
| 💰 Salary, APIT (PAYE), EPF & ETF calculator | https://veyndesk.github.io/lk-calculators/salary-calculator/ |
| 💡 CEB / LECO electricity bill calculator | https://veyndesk.github.io/lk-calculators/ceb-bill-calculator/ |
| 🏦 Loan & lease instalment calculator | https://veyndesk.github.io/lk-calculators/loan-calculator/ |

## Updating rates

All rates live in one place: the `RATES` object at the top of `docs/assets/calc.js`.

- **APIT**: IRD Table 01 in force since 1 April 2025 (relief Rs 1,800,000; 6 / 18 / 24 / 30 / 36%).
- **EPF / ETF**: 8% employee, 12% employer, 3% ETF.
- **CEB domestic tariff**: PUCSL schedule effective 11 May 2026; SSCL 2.5%.

After changing a rate, also update the wording and tables in `scripts/build.py` (answers, FAQ, tariff table, `UPDATED`),
then run `python3 scripts/build.py`. The example tables on the pages are generated from the same engine.

GitHub Pages serves `docs/` from `main`. Font: Noto Sans Sinhala (SIL Open Font License).

© Veyndesk
