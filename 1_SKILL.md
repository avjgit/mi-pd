---
name: flight-finder
description: Finds cheap flight tickets using a flexible date range (±2 days) and multiple departure airports (Riga by default, plus nearby airports such as Vilnius, Kaunas, Tallinn). Use this skill whenever the user asks about flights, plane tickets, aviobiļetes, lidojumi, "kur lētāk palidot", cheap fares, flying from Riga/Latvia, or comparing dates or airports for a trip, even if they don't say "flexible". Replies in Latvian with a short list of the 3-5 best options.
---

# Flight Finder (flexible dates, Riga + nearby airports)

Goal: find the cheapest sensible flight options for the user's trip, checking a window of about ±2 days around the preferred dates and several departure airports, then present a SHORT list of the 3-5 best options in **Latvian**.

This skill only searches and compares. It cannot book or pay. Say so if the user asks to buy.

## 1. Gather inputs (ask only for what is missing, in one short message)

Required:
- Destination (city or country)
- Preferred departure date (and return date, or "one-way")

Assume unless told otherwise:
- Departure airport: Riga (RIX). Also check Vilnius (VNO); add Kaunas (KUN) or Tallinn (TLL) if the destination is served well from there.
- Flexibility: ±2 days on both departure and return
- Passengers: 2 adults + 2 children, economy. The children are 9 years old, so each needs their own seat (low-cost carriers usually charge them the full adult fare; use child fares where the airline offers them).
- Baggage: each passenger takes the free hand/cabin baggage allowance (no extra cost), plus ONE 10 kg checked suitcase for the whole party, which is normally paid. State this assumption in the answer.
- Travel to Vilnius/Kaunas/Tallinn is by the family's own car, parked at the airport for the whole trip.

Change these defaults only if the user says otherwise in the current request.

## 2. Search

Use web_search (and web_fetch on promising result pages). Use today's date from context for all queries; never search for past dates.

- Search per airport and per date combination, not one combined query. Keep queries short, e.g. `Riga to Lisbon flights 12 January 2027`.
- Cover: Google Flights, Skyscanner, Kayak, and the airlines that fly the route (airBaltic, Ryanair, Wizz Air, Lufthansa group, Finnair, etc.).
- Check direct low-cost routes first (Ryanair/Wizz from RIX/VNO/KUN/TLL), then one-stop options if they are much cheaper.
- Use at least 4-6 searches for a real comparison. If results are thin, try the other mode of search or other aggregators.

Never invent prices or schedules. If a price is not found in the results, say it was not confirmed.

## 3. Compare fairly

Compute a realistic total, not just the headline fare:
- ALWAYS price a round trip (turp un atpakaļ) for the whole party of 4 (2 adults + 2 children), and show that total up front. Never headline a one-way or per-person fare. If sources only give one-way fares or per-person "from" prices, add both legs and multiply by 4, and label the figure "aptuveni" (approximate), noting which part is estimated.
- Hand baggage: count only what the fare includes for free. Do not add a fee for it, but if a carrier's free allowance is just a small personal item, note that it is smaller than a standard cabin bag.
- Add the cost of the one 10 kg checked suitcase for the whole booking (normally paid). Low-cost carriers (Ryanair, Wizz Air) charge for hold bags, so include that fee in the total; check the weight tier offered (e.g. 10 kg vs 20 kg) and use the cheapest one that fits 10 kg. If the fare already includes a hold bag, add nothing and note that.
- For departures from Vilnius/Kaunas/Tallinn, the family drives there by car. Add airport parking at €5 per day for the full length of the trip (departure day through return day, count each calendar day), e.g. 8 days = €40. Mention this line explicitly so the user sees why a cheaper fare may not be cheaper overall. 
- Also add the car running cost for the drive to that airport and back from it: €12 per 100 km all-in (about 6 l petrol at €1.65/l plus other car costs). Use the round-trip road distance from Riga (look it up if unsure; roughly 600 km round trip to Vilnius, ~620 km to Kaunas, ~620 km to Tallinn, so about €72-75 each). Show it as its own line, e.g. `auto 620 km × €0.12 = €74`.
- For Riga departures, neither parking nor car costs are added unless the user asks.
- Penalize very long layovers (>5 h), overnight connections, or early-morning departures that make transport impractical, and note them.

Pick 3-5 best options mixing: cheapest overall, best price/convenience balance, and best alternative airport or date.

## 4. Output format (Latvian, table)

Start with one line summarizing what was searched (route, date window, airports, 4 personas).

Then present the 3-5 best options in ONE table with exactly these columns, in this order:

| No kurienes | Uz kurieni | Datumi | Cena (4 personām, turp un atpakaļ) |
|---|---|---|---|
| Rīga (RIX) | Lisabona (LIS) | 12.–19. janv. | ~€400 |
| Viļņa (VNO) | Lisabona (LIS) | 11.–18. janv. | ~€452 (ar ceļa izdevumiem) |

Rules for the table:
- One row per option. Sort by price, cheapest first.
- The price column is always the TOTAL for all 4 people, round trip, including the paid 10 kg suitcase. Never show a one-way or per-person fare as the price. Add "aptuveni" or "~" when any part is an estimate (e.g. one-way fares added together, or a "from" price).
- For departures from any airport other than Riga, the price must already INCLUDE parking (€5 per day) and car costs (€12 per 100 km, round trip from Riga), and the cell says "(ar ceļa izdevumiem)".
- If the real price for the exact dates was not found, write "nav apstiprināta" in the price cell instead of guessing.
- Do not add extra columns; put details (airline, direct or not, times, price breakdown, source link) in a short line below the table.

Below the table, in this order:
- **Cenu sadalījums:** for each row that is not from Riga, one line with the breakdown, e.g. `VNO: biļetes ~€300 + čemodāns ~€40 + stāvvieta 8 dienas × €5 = €40 + auto 600 km × €0,12 = €72`. For Riga rows, mention the suitcase if it is a separate fee.
- **Ieteikums:** one sentence on which to pick and why, comparing the TOTAL prices (so a cheaper fare from another airport is not recommended if the extra travel costs cancel the saving).
- **Piezīme:** prices are indicative from search results and can change; recheck on the airline/aggregator site before buying. State assumptions (2 pieaugušie + 2 bērni 9 gadi, rokas bagāža bez maksas, viens maksas 10 kg čemodāns, stāvvieta €5/dienā un auto izmaksas €12/100 km, ja lido ne no Rīgas). Include source links.
- Offer to widen the date window, add airports, or set a budget limit. At most one question.

Keep it tight: no long intros, no more than 5 rows.