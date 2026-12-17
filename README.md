# dayly
How many days until the deadline, how many working days of it, and what is the date forty-five days from now: dayly answers those three questions in one small window.

## Contents

1. What it calculates
2. Date formats it understands
3. The counting rules
4. Shortcuts
5. Install, data, limits
6. Q and A

## 1. What it calculates

The window has two panels.

**Between two dates.** Enter a From and a To. You get:

- the number of days between them,
- the same span as whole weeks plus leftover days,
- the number of workdays (Monday to Friday), and
- a calendar-style breakdown in years, months and days.

Tick "Count both end dates" if you want the span to include the first and last day, which is how many people count a holiday or a contract term. **Swap** exchanges the two fields, and **Today** drops the current date into the To field. If To is earlier than From, dayly measures the gap the other way round and adds a note to say so instead of printing a negative number.

**Add or subtract days.** Enter a start date and a whole number such as `30`, `+90` or `-14`. The answer shows the resulting date and its weekday, so "invoice due in 45 days" immediately tells you whether it lands on a Sunday.

## 2. Date formats

| Example | Style |
|---|---|
| `2026-12-17` | year-month-day (ISO) |
| `17/12/2026` | day/month/year |
| `17.12.2026` | day.month.year |
| `17 Dec 2026` or `17 December 2026` | day, month name, year |
| `Dec 17 2026` or `December 17, 2026` | month name, day, year |
| `today` | the current date |

Numeric dates with slashes are always read as day first. `03/04/2026` is the third of April, never the fourth of March. Month names are matched according to your system's language, so English names are the safe choice on an English system. Anything that does not match shows a plain message rather than an error.

## 3. The counting rules

- A plain difference is the end date minus the start date. Monday to Tuesday is 1 day.
- Workdays are counted over the same half-open range, so the start day is included and the end day is not, unless you tick both end dates.
- Public holidays are not known. A week with a bank holiday still reports five workdays.
- The year-month-day breakdown moves the start date forward by whole months first, clamping to the end of a short month (31 January plus one month lands on 28 February), then counts leftover days. For 31 January to 1 March 2026 you get 1 month and 1 day.
- Leap years are handled by Python's standard `datetime` module, which covers years 1 to 9999.

## Worked examples

Suppose today is 17 December 2026.

- **Time to year end.** From `today` to `31 Dec 2026` gives 14 days, 2 weeks and 0 days, 10 workdays, and 0 years 0 months 14 days.
- **Project window.** From `2026-12-17` to `2027-03-01` is 74 days, which is 10 weeks and 4 days. The calendar line reads 2 months and 12 days, and the workdays figure removes the weekends but not the holiday week at the end of the year.
- **Invoice terms.** Start `2026-12-17`, days `45`, gives 31 January 2027, a Sunday. The weekday line makes that obvious before you promise anything.
- **Looking back.** Start `today`, days `-100`, gives the date 100 days ago.

These come straight from the rules in section 3, so you can reproduce them in the window and compare.

## Saved state

Both panels keep their last inputs, so reopening dayly shows the previous question again. If you would rather start clean each time, delete `state.json`, or simply overwrite the fields.

## 4. Shortcuts

| Keys | Does |
|---|---|
| Enter in a field | Recalculate that panel |
| Ctrl+Enter | Recalculate both panels |
| Ctrl+T | Set To to today and recalculate |
| Ctrl+S | Swap From and To |
| Ctrl+Q | Save and quit |

## 5. Install, data, limits

You need Python 3.8 or later with tkinter.

```
python3 app.py
```

The packaged release runs with `python3 dayly.pyz`.

dayly remembers the dates and settings you used last, in `state.json`:

- Linux and macOS: `~/.config/dayly/state.json`
- Windows: `%APPDATA%\dayly\state.json`

Limits worth knowing:

- Only Monday-to-Friday weeks. No custom weekend, no holiday lists.
- No time of day and no time zones. Everything is a whole calendar date.
- No way to calculate "business days from a date"; adding days always adds calendar days.
- Results can be selected but there is no copy button; use the mouse and your system's copy shortcut.
- The prefilled values are today's date the first time you run it, and whatever you used last afterwards, so the To field may be a stale date on a later day. Press Ctrl+T to refresh it.

## 6. Q and A

**Why does 1 January to 31 December say 364 days?**
Because that is the difference. Tick "Count both end dates" for 365.

**Is the last day of a month handled well in the calendar breakdown?**
Yes, with the clamping rule described above, but different tools resolve month arithmetic differently. Where the exact answer matters for a contract, check the wording of the agreement.

**Can it handle dates before 1900?**
Yes, anything the Python calendar supports. Remember that older dates use the modern calendar projected backward.

**What if I type a number with a decimal in the days box?**
It asks for a whole number.

## Later, maybe

- Business-day addition.
- Holiday lists loaded from a file.
- Copy buttons for each result.
- A countdown mode that pins one target date.

MIT, see LICENSE.
