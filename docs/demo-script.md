# Find where speech AI breaks

## 30 seconds

A booking bot can get most words right and still cancel a ticket by missing one negation. VoiceBench lets developers record an Indian language request, introduce a controlled amount of interference, and trace each changed word. Then they can rerun the same audio with different Sarvam settings and keep the report for their next release.

## Two minutes

1. First 25 seconds. Open Studio. Record “Kal morning mujhe Pune se Mumbai ki ticket book karni hai, budget fifteen hundred rupees hai, aur return ticket cancel mat karna.” Read it back and correct the reference for what was actually spoken. For Roman text use translit and verify spellings. Mark Pune, Mumbai, fifteen hundred and mat as critical. Explain that spelling variants count.
2. Next 25 seconds. Check signal and duration, select Live and confirm the clean estimate. Show strict and normalized WER, CER and request latency. If the connection fails use a previously saved consented run or openly switch to Explore Demo.
3. Next 40 seconds. Stress Lab → Quick. Preview 10 dB. Explain that pink noise models interference, not an actual street. Confirm the four-call sweep. Select a point. Read the actual edits and check whether the 25% threshold was exceeded. If none, report that. Do not attribute changes to dialect.
4. Last 30 seconds. Inspect the fingerprint, select Improve & retest, add only independent hints such as Pune and Mumbai on v4 and confirm the estimate. Compare the change on matched clips. Export JSON and print to PDF. Use a saved run if requests take longer than the demo.

At 15 s per clip, clean + quick + repeated quick totals nine calls, 135 s, about ₹1.10 at ₹0.49/min. Using a clean-only retest instead totals six calls and about ₹0.74. Sample and replay spend zero.

## Third minute

Show History and compare a second consenting speaker. Alternate prompt for codemix, subject to checking the recording

> आज माझी client meeting आहे, मुझे Pune का ticket चाहिए, पण return ticket cancel करू नका.

Explain how an Indian contact center, travel team or payments app could keep consented regression clips. A potential business model is paid private testing with release reports. Future work includes speaker-level statistics and private team workspaces.

## Judge questions

- Why two scores? Strict exposes formatting differences. Normalized reduces selected variations. Both preserve the original text when retention is enabled.
- Can one sample predict production quality? No. Use labeled, diverse recordings and report distributions.
- Is the analyst generative? No. Every flag comes from an alignment, phrase count or threshold.
- Does noise reproduce a street? No. It isolates one variable reproducibly. Field recordings need consent and validation.
- Is every result real? Live uses Sarvam. Sample is illustrative. Replay preserves the original source label.

The [event listing](https://luma.com/b6qvpfh5) describes online participation, registration, Discord updates, use of a Sarvam product and a December 30 close. Confirm the current submission channel and time in the organizer announcements. No submission was made.
