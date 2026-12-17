# See who you actually elected

MPView shows how much real-world experience state MPs and candidates bring before parliament. Public facts only, every one sourced. Victoria first, then New South Wales.

We track real-world experience before parliament

MPView

Victoria · parliament elected 28 Nov 2026

Median years outside politics **11** ▲ 2 vs last

Career politicians **31%** ▼ 4 pts vs last

Held a senior role outside **46%** ▲ 3 pts vs last

MPs by years outside politics

Under 5

5–15

Over 15

Sample numbers to show the layout, not real data.

[MP cards](#cards) [Measures](#measures) [Pages](#pages) [Sources](#sources) [Updates and stack](#updates) [First steps](#steps)

## One card per MP, read in ten seconds

A photo, one big bar of years in politics against years outside, and three plain facts. Everything else sits behind a tap, with a source on every line. These three people are made up.

SE

### Sam Example

Sample District A

14%

of working life in politics

4 yrs politics 24 yrs outside

- Civil engineer, 24 years
- Led a $40m bridge upgrade (news source)
- First term in parliament

AS

### Alex Sample

Sample District B

57%

of working life in politics

16 yrs politics 12 yrs outside

- Small business owner, 12 years
- Local council, 4 years
- Shadow minister

JD

### Jordan Demo

Sample District C

91%

of working life in politics

Career politician

20 yrs politics 2 yrs outside

- Ministerial adviser, 9 years
- Party official, 6 years
- In parliament since 2018

## Politics share is the headline number

Years in politics (parliament, staffer, adviser, party job) divided by total working years. Worked 35 years, 31.5 of them in politics, gives 90%. Every MP is compared with the parliament median, never scored.

| Measure | What it is | Source |
| --- | --- | --- |
| Politics share | Years in politics ÷ total working years | Bios, LinkedIn, parliament |
| Years outside politics | Shown in bands: under 5, 5–15, over 15 | Bios, LinkedIn |
| Career politician flag | Politics share above a set line, eg 70% | Worked out |
| Senior role outside | Manager, director, owner or partner, yes or no | Bios, company records |
| Track record | Projects or results led before politics, only with an outside source | News, company reports |
| Basics | Age, gender, district, party | Electoral commission |
| Education | Highest qualification and field | Bios |
| Roles in parliament | Minister, shadow, committees, years in | Parliament |
| Attendance | Share of recorded votes attended | Division records |
| Interests | Property, shares, other roles | Register of interests |
| Own words | Slogans and promises, sorted by topic, labelled as theirs | Campaign material |

## Seven pages, drill down from state to MP

### Front page

State map by district, three headline numbers, up or down since last election

### MP card

Photo, politics share bar, three facts

### MP detail

Career timeline, education, roles, interests, own words, sources

### District

The MP, or the candidates side by side before an election

### Party view

Votes by bill topic, share of career politicians, median years outside

### Search

By MP name or district

### Method

How each measure works, corrections form, suggest a new measure

## Public sources only

- Victorian Electoral Commission: results, candidates, district boundaries
- Parliament of Victoria: bios, bills, divisions, register of interests
- MP and party sites, LinkedIn: career dates, cross-checked
- News and company reports: outside proof of past roles and results
- NSW Electoral Commission and NSW Parliament for phase 2

### Known gaps

Many bills pass on the voices, with no names recorded. MPs nearly always vote with their party, so voting lives on the party view.

Small business owners and teachers leave little public trail. The site shows "not found", never a blank that looks like nothing.

## Updated before and after each election

### Before the election

Candidates by district, side by side.

### Election day

Each election starts a new snapshot.

### After the election

Who got in, and the change since last time. By-elections patched in.

### Web

Next.js, bold and mobile first

### Database

SQLite, small and mostly read-only

### Data work

Python scripts, with AI to sort bills and summarise promises, checked by a person

### Repo

auslei/mpview · hosting to decide

## First steps

1. Confirm the data sources and what each gives
2. Build the data model: MP, district, party, job, education, role, bill, vote, source
3. Collect 5 Victorian MPs by hand to test the measures
4. Build the MP card and front page with that sample
5. Fill in the rest of Victoria and write the method page
6. Start NSW candidates ahead of that election

### Open questions

- Where to set the career politician line, eg 70%?
- Do union and party jobs count as politics?
- Upper house in phase 1 or later?
- Site name and domain?