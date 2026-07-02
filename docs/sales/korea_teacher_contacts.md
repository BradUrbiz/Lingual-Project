# Korea Teacher Contact Discovery

This is the Korea-market companion to `docs/sales/teacher_dmv.csv`. The immediate goal is not a polished sales list; it is a customer-discovery list for a five-minute teacher survey about whether Lingual solves a real school pain and can eventually open budget.

## Files

- `docs/sales/korea_teacher_contacts.csv` — starter lead list for Korean public/private targets and Korea-based independent/international schools.

## Collection Rules

- Prefer official sources: NEIS `schoolInfo`, school websites, official contact pages, staff directories.
- Do not infer Korean teacher emails unless separately verified. Public Korean school sites often expose office phone and staff pages but not direct teacher email.
- Keep `contact_type` honest:
  - `teacher_direct` — a named teacher with a published direct email.
  - `department_or_program` — language, upper-school, professional-learning, or program office.
  - `school_office` — official school phone/email/contact route.
  - `contact_form` — no email, but official form/inquiry route exists.
- For survey outreach, ask the office/contact to forward to the English, world-language, EAL, or curriculum lead. Do not pitch procurement in the first message.
- `email_verified=Y` means the email was visibly published on the source page. It does not mean deliverability has been checked.

## First Segment Logic

1. **Korean foreign-language high schools** — best fit for validating the core pain: scalable speaking practice tied to teacher-designed curriculum. Current public data usually supports phone/contact-route outreach, not direct teacher email.
2. **Korea-based independent/international schools** — easier English outreach, more visible contact channels, and likely faster pilot/budget motion. They are not identical to Korean public schools, but they are useful for early paid-pilot signal.

## Next Pass

- Expand the Korean foreign-language high-school list beyond the first five NEIS rows by querying known school names individually or using a NEIS API key.
- For each school with only a phone number, call or send Korean-language website inquiry asking for the English/world-language lead's preferred survey contact.
- Add `teacher_direct` rows only when a school page clearly publishes the teacher email or the school confirms the forwarding address.
- Create a Korean five-minute survey with separate questions for classroom pain, willingness to try, budget path, and who owns purchase approval.
