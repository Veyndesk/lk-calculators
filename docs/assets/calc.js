/* Sri Lanka Calculators by Veyndesk — calculation engine + UI helpers. Runs in the browser only.
 * RATES below are the single place to update when the government changes a rate.
 */
(() => {
  'use strict';

  const RATES = {
    apit: {
      label: 'Year of assessment 2025/26 and 2026/27 (IRD Table 01, in force since 1 April 2025)',
      relief: 1800000,                         // tax-free per year
      bands: [[1000000, 0.06], [500000, 0.18], [500000, 0.24], [500000, 0.30], [Infinity, 0.36]],
    },
    epf: { employee: 0.08, employer: 0.12, etf: 0.03 },
    ceb: {
      label: 'Domestic tariff approved by PUCSL, effective 11 May 2026',
      low: { limit: 60, blocks: [[30, 5], [30, 9]], fixed: [80, 210] },                               // total 0–60 units
      mid: { limit: 180, blocks: [[60, 14], [30, 20], [30, 28], [60, 44]], fixed: [null, 400, 1000, 1500] }, // 61–180
      high: { first: 180, rateFirst: 32.5, rateRest: 100, fixed: 2500 },                               // above 180
      sscl: 0.025,                                                                                     // Social Security Contribution Levy
    },
  };

  /* ---------------- NIC ---------------- */
  // The NIC day number counts every year as having 366 days: day 60 is always 29 February.
  const MONTH_DAYS = [31, 29, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
  const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
  const isLeap = (y) => (y % 4 === 0 && y % 100 !== 0) || y % 400 === 0;

  function decodeNIC(raw, today = new Date()) {
    const s = String(raw || '').replace(/[\s-]/g, '').toUpperCase();
    let format, year, code, serial, check, letter = null;
    if (/^\d{9}[VX]$/.test(s)) { format = 'old'; year = 1900 + +s.slice(0, 2); code = +s.slice(2, 5); serial = s.slice(5, 8); check = s[8]; letter = s[9]; }
    else if (/^\d{12}$/.test(s)) { format = 'new'; year = +s.slice(0, 4); code = +s.slice(4, 7); serial = s.slice(7, 11); check = s[11]; }
    else {
      if (!s) return { ok: false, error: '' };
      if (/^\d{9}$/.test(s)) return { ok: false, error: 'Add the letter at the end (V or X), e.g. 911042754V.' };
      return { ok: false, error: 'A NIC number is 9 digits followed by V or X (old), or 12 digits (new).' };
    }
    const female = code > 500;
    const day = female ? code - 500 : code;
    if (day < 1 || day > 366) return { ok: false, error: 'The day number in this NIC (' + String(code).padStart(3, '0') + ') is not valid. Check digits ' + (format === 'old' ? '3–5' : '5–7') + '.' };
    if (format === 'new' && (year < 1900 || year > today.getFullYear())) return { ok: false, error: 'The birth year in this NIC (' + year + ') is not valid.' };
    let m = 0, d = day;
    while (d > MONTH_DAYS[m]) { d -= MONTH_DAYS[m]; m++; }
    if (m === 1 && d === 29 && !isLeap(year)) return { ok: false, error: 'This NIC points to 29 February ' + year + ', which is not a leap year. Check the number.' };
    const dob = new Date(Date.UTC(year, m, d));
    let age = today.getFullYear() - year;
    const hadBirthday = today.getMonth() > m || (today.getMonth() === m && today.getDate() >= d);
    if (!hadBirthday) age--;
    const newNic = format === 'old' ? '19' + s.slice(0, 2) + s.slice(2, 5) + '0' + serial + check : s;
    const oldNic = format === 'old' ? s : (year >= 1900 && year <= 1999 && serial[0] === '0' ? String(year).slice(2) + s.slice(4, 7) + serial.slice(1) + check + 'V' : null);
    return {
      ok: true, format, year, month: m + 1, day: d, monthName: MONTHS[m], gender: female ? 'Female' : 'Male', genderSi: female ? 'ස්ත්‍රී' : 'පුරුෂ',
      dayOfYear: day, weekday: dob.toLocaleDateString('en-GB', { weekday: 'long', timeZone: 'UTC' }),
      dobText: d + ' ' + MONTHS[m] + ' ' + year, iso: year + '-' + String(m + 1).padStart(2, '0') + '-' + String(d).padStart(2, '0'),
      age, newNic, oldNic, letter, voter: letter === 'V' ? 'Eligible to vote when issued (V)' : letter === 'X' ? 'Not eligible to vote when issued (X)' : null,
    };
  }

  /* ---------------- Salary: APIT + EPF/ETF ---------------- */
  function apitAnnual(annualIncome) {
    let left = Math.max(0, annualIncome - RATES.apit.relief), tax = 0;
    for (const [width, rate] of RATES.apit.bands) { const part = Math.min(left, width); tax += part * rate; left -= part; if (left <= 0) break; }
    return tax;
  }
  function salary(grossMonthly, epfBaseMonthly) {
    const gross = Math.max(0, +grossMonthly || 0);
    const base = epfBaseMonthly === '' || epfBaseMonthly == null || isNaN(+epfBaseMonthly) ? gross : Math.min(gross, Math.max(0, +epfBaseMonthly));
    const apit = apitAnnual(gross * 12) / 12;
    const epf = base * RATES.epf.employee, epfEr = base * RATES.epf.employer, etf = base * RATES.epf.etf;
    // marginal band
    let left = Math.max(0, gross * 12 - RATES.apit.relief), marginal = 0;
    for (const [width, rate] of RATES.apit.bands) { if (left > 0) marginal = rate; left -= width; if (left <= 0) break; }
    return { gross, base, apit, epf, net: gross - apit - epf, epfEr, etf, costToCompany: gross + epfEr + etf,
      retirement: epf + epfEr + etf, marginal, effective: gross ? apit / gross : 0 };
  }

  /* ---------------- CEB domestic bill ---------------- */
  function cebBill(unitsIn, daysIn = 30, withSscl = true) {
    const units = Math.max(0, Math.round(+unitsIn || 0)), days = Math.min(92, Math.max(1, Math.round(+daysIn || 30)));
    const f = (n) => Math.floor(n * days / 30);
    const C = RATES.ceb, lines = [];
    let energy = 0, fixed = 0, band;
    if (units <= f(C.low.limit)) {
      band = '0–60 units'; let left = units, idx = 0;
      C.low.blocks.forEach(([w, r], i) => { const n = Math.min(left, f(w)); if (n > 0 || i === 0) { if (n > 0) lines.push({ units: n, rate: r, amount: n * r }); energy += n * r; idx = i; } left -= n; });
      fixed = C.low.fixed[idx];
    } else if (units <= f(C.mid.limit)) {
      band = '61–180 units'; let left = units, idx = 0;
      C.mid.blocks.forEach(([w, r], i) => { const n = Math.min(left, f(w)); if (n > 0) { lines.push({ units: n, rate: r, amount: n * r }); energy += n * r; idx = i; } left -= n; });
      fixed = C.mid.fixed[idx] ?? C.mid.fixed[1];
    } else {
      band = 'Above 180 units'; const first = f(C.high.first), rest = units - first;
      lines.push({ units: first, rate: C.high.rateFirst, amount: first * C.high.rateFirst }); lines.push({ units: rest, rate: C.high.rateRest, amount: rest * C.high.rateRest });
      energy = first * C.high.rateFirst + rest * C.high.rateRest; fixed = C.high.fixed;
    }
    const subtotal = energy + fixed;
    const sscl = withSscl ? subtotal * C.sscl / (1 - C.sscl) : 0;   // levy is 2.5% of the final amount
    const total = subtotal + sscl;
    return { units, days, band, lines, energy, fixed, subtotal, sscl, total, perUnit: units ? total / units : 0 };
  }

  /* ---------------- Loan / lease ---------------- */
  function loan(amountIn, annualRatePct, monthsIn) {
    const P = Math.max(0, +amountIn || 0), n = Math.max(1, Math.round(+monthsIn || 1)), r = Math.max(0, +annualRatePct || 0) / 1200;
    const emi = r === 0 ? P / n : P * r * Math.pow(1 + r, n) / (Math.pow(1 + r, n) - 1);
    const rows = []; let bal = P, totalInt = 0;
    for (let i = 1; i <= n; i++) { const int = bal * r, princ = Math.min(bal, emi - int); bal = Math.max(0, bal - princ); totalInt += int; rows.push({ i, interest: int, principal: princ, balance: bal }); }
    return { amount: P, months: n, emi, totalInterest: totalInt, totalPaid: P + totalInt, rows };
  }

  const money = (n, d = 2) => 'Rs ' + (Math.round((+n || 0) * 100) / 100).toLocaleString('en-LK', { minimumFractionDigits: d, maximumFractionDigits: d });
  window.LK = { RATES, decodeNIC, apitAnnual, salary, cebBill, loan, money };

  /* ---------------- UI helpers ---------------- */
  if (typeof document === 'undefined' || !document.getElementById) return;
  const $ = (id) => document.getElementById(id);
  const root = document.documentElement;
  try { const t = localStorage.getItem('theme'); if (t) root.dataset.theme = t; } catch {}
  document.addEventListener('click', (e) => {
    if (!e.target.closest('#themeBtn')) return;
    const dark = root.dataset.theme ? root.dataset.theme === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches;
    root.dataset.theme = dark ? 'light' : 'dark';
    try { localStorage.setItem('theme', root.dataset.theme); } catch {}
  });
  document.addEventListener('DOMContentLoaded', () => { const y = $('year'); if (y) y.textContent = new Date().getFullYear(); });
  let tt;
  function toast(msg) { const t = $('toast'); if (!t) return; t.textContent = msg; t.classList.add('show'); clearTimeout(tt); tt = setTimeout(() => t.classList.remove('show'), 1700); }
  async function copy(text, label = 'Result') {
    if (!text) { toast('Nothing to copy yet'); return; }
    try { await navigator.clipboard.writeText(text); toast(label + ' copied'); }
    catch { const a = document.createElement('textarea'); a.value = text; a.style.position = 'fixed'; a.style.opacity = '0'; document.body.appendChild(a); a.select();
      try { document.execCommand('copy'); toast(label + ' copied'); } catch { toast('Copy failed'); } a.remove(); }
  }
  const num = (id) => parseFloat(String($(id).value).replace(/,/g, '')) || 0;
  window.UI = { $, toast, copy, num };
})();
