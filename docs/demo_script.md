# Five-minute demo script

**Before you start:** open the demo link (or run `streamlit run website.py` on your laptop) a few minutes early,
because free Streamlit apps sleep when nobody has visited. Keep the two-minute backup video ready.
Use demo mode so the sample month is already filled in.

| Time | What you do on screen | What you say |
|---|---|---|
| 0:00 to 0:30 | Show the Dashboard. | "Students often find out too late that their monthly budget is gone. My app lets you type an expense the way you would text a friend, and warns you before you go over." |
| 0:30 to 1:30 | Go to **Add expense**. Type `500 ka petrol dalwaya`, press **Check**. | "It found Rs 500 and chose transport. Nothing is saved until I confirm." Press **Save expense**. |
| 1:30 to 2:15 | Type `dhai hazar ke naye jootay`, press **Check**, then save. | "Amounts can be in words: dhai hazar is 2,500. The category model reads letter patterns, so it copes with different spellings." |
| 2:15 to 2:45 | Type something unclear: `kal kuch diya 300`, press **Check**. | "When the model is not confident, it asks me to choose instead of guessing. It saves whether I corrected it." |
| 2:45 to 3:45 | Go to the **Dashboard**. Point at the first sentence, the four numbers and both charts. | "The first sentence tells me where I stand. The month-end total is what I have spent, plus rent and bills still due, plus the everyday spending Linear Regression expects. Rent is counted once, which a simple average gets badly wrong." |
| 3:45 to 4:15 | Open **History**, search `petrol`, then **Settings**. | "I can find, correct or delete expenses, set my budget and fixed costs, and download my data. Real data stays on the user's computer; this demo keeps nothing." |
| 4:15 to 5:00 | Show the results table from the README. | "On 100 sentences written by friends, the amount was right 100% of the time and the category macro F1 was 0.836, above my 0.80 target, though the interval goes down to 0.754. The prediction is about Rs 3,800 off by day 20. The main limitation is that training sentences were AI-generated and months were simulated." |

**If something goes wrong:** stay calm, say "let me show the recording", and play the backup video.
