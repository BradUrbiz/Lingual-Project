# Korea Teacher Contact Discovery

This is the Korea-market companion to `docs/sales/teacher_dmv.csv`. The immediate goal is not a polished sales list; it is a customer-discovery list for a five-minute teacher survey about whether Lingual solves a real school pain and can eventually open budget.

## Files

- `docs/sales/korea_teacher_contacts.csv` — starter lead list for Korean public/private targets and Korea-based independent/international schools.
- `docs/sales/korea_public_school_route_targets.csv` — education-office program-owner routes that can help distribute a teacher survey into public-school English/world-language networks.

## Collection Rules

- Prefer official sources: NEIS `schoolInfo`, school websites, official contact pages, staff directories.
- Do not infer Korean teacher emails unless separately verified. Public Korean school sites often expose office phone and staff pages but not direct teacher email.
- Treat Korean public-school collection as **route discovery**, not email-pattern discovery. A good row can be a verified school office, published general inbox, staff-directory phone extension, or education-office program owner if it gives a credible path to the English/world-language teacher.
- Keep `contact_type` honest:
  - `teacher_direct` — a named teacher with a published direct email.
  - `department_or_program` — language, upper-school, professional-learning, or program office.
  - `school_office` — official school phone/email/contact route.
  - `contact_form` — no email, but official form/inquiry route exists.
- For survey outreach, ask the office/contact to forward to the English, world-language, EAL, or curriculum lead. Do not pitch procurement in the first message.
- `email_verified=Y` means the email was visibly published on the source page. It does not mean deliverability has been checked.

## Public-School Route Research

Direct public-school teacher inboxes are not a reliable primary collection target in Korea. A research pass on public international/foreign-language high schools found a consistent pattern:

- NEIS `schoolInfo` is useful for official school discovery: public/private foundation, education office, homepage, phone, fax, and address.
- Public school homepages often expose `교직원소개` staff pages, but those pages usually publish roles, subjects, departments, masked names, or phone extensions rather than direct teacher emails.
- Some staff pages are permission-gated. Incheon International High School's `교직원소개` route displays a member-only alert.
- Multiple public-school CMS pages publish `이메일무단수집거부` / email-address collection refusal notices. Do not use automated teacher-email scraping on pages that carry this notice.
- A minority of public schools publish a general school inbox. Jeju Foreign Language High School publishes `jejuoego@korea.kr`, but this should be treated as `school_general`, not `teacher_direct`.

The better route is therefore:

1. Use NEIS to build the public special-purpose school universe: international high schools, foreign-language high schools, IB/innovation schools, and any schools with explicit language-program identity.
2. Visit each official homepage and staff page to capture routing metadata: `교직원소개`, English/foreign-language department, `국제교육부`, `입학홍보부`, `교육과정부`, phone extensions, general email, and whether the page is gated.
3. For schools with no public inbox, call the school office or relevant staff-page extension and ask for the preferred way to send a five-minute teacher survey to the English/world-language/conversation-practice lead.
4. Track the route in the CSV as `school_office`, `school_general`, or `department_or_program` until a teacher or school explicitly confirms a direct survey recipient.

The Seoul Metropolitan Office of Education is especially useful one level above the school: its public `부서별 업무검색` directory can be searched for `영어`, `외국어`, and `국제`. The search results identify the `학생역량·혁신교육과 / IB·외국어교육` team and phone numbers tied to English public education, second-language education, international/foreign-language high-school evaluation, teacher training, native English assistant teachers, and school-level teacher learning communities. This is a strong route for requesting survey distribution or warm introductions into public-school language-teacher networks.

Seed Seoul office routes are captured in `docs/sales/korea_public_school_route_targets.csv`.

## First Segment Logic

1. **Korean foreign-language high schools** — best fit for validating the core pain: scalable speaking practice tied to teacher-designed curriculum. Current public data usually supports phone/contact-route outreach, not direct teacher email.
2. **Korea-based independent/international schools** — easier English outreach, more visible contact channels, and likely faster pilot/budget motion. They are not identical to Korean public schools, but they are useful for early paid-pilot signal.
3. **Public international/foreign-language high schools** — best fit for public-sector route validation. They usually require office-first or education-office routing, but the pain should be highly relevant because language practice and international curriculum are central to the school identity.

## Next Pass

- Expand the Korean foreign-language high-school list beyond the first five NEIS rows by querying known school names individually or using a NEIS API key.
- For each public school with only a phone number, call or send a Korean-language website inquiry asking for the English/world-language lead's preferred survey contact.
- Add an education-office routing list for Seoul and other city/provincial offices: English education, foreign-language education, international exchange, IB, teacher training, and native English assistant teacher program owners.
- Add `teacher_direct` rows only when a school page clearly publishes the teacher email or the school confirms the forwarding address.
- Create a Korean five-minute survey with separate questions for classroom pain, willingness to try, budget path, and who owns purchase approval.
