# TEST_RESULTS.md — Northstar Homes AI Sales Bot

Generated: 2026-08-17 12:20:02

All scenarios are run programmatically against the live Gemini API using `fastapi.testclient.TestClient`. Bot replies are real model output, not hand-written.

---

## Scenario 01: English inquiry → qualification → site visit booked successfully

**ID:** `scenario_01`

**Expected behaviour:** Bot greets, qualifies (config, budget, purpose, timeline), collects name/phone/date/time, confirms details, and returns a booking confirmation.

**Transcript:**

**User:** Hi, I am interested in buying a flat in Gurugram.

**Ananya:** Hi there! I'm Ananya, an AI sales assistant with Northstar Homes. We're developing Project Northstar One in Sector 79, Gurugram. What kind of configuration are you looking for, a two BHK or a three BHK?

**User:** Looking for a 3 BHK. Budget is around 2 crore.

**Ananya:** That's great! Northstar One offers 3 BHK apartments starting from 1.75 crore rupees. A budget of around 2 crore rupees would definitely work. Is this for your own use or as an investment?

**User:** For my own use. Planning to buy within 6 months.

**Ananya:** That's good to know! Northstar One in Sector 79, Gurugram sounds like it could be a great fit for your new home. Are you the sole decision-maker for this purchase, or will others be involved?

**User:** Yes, I am the decision maker. Can I visit the site?

**Ananya:** Absolutely, I can help you book a site visit! What would be your full name and phone number, and what date and time would work best for you?

**User:** My name is Rahul Sharma, phone is 9876543210. How about August 25th at 2 PM?

**Ananya:** Great, Rahul! Your site visit for Northstar One is booked for August 25th at 2 PM. Your booking ID is NS-B3566783. Our team will call you shortly to confirm all the details. Thank you for your interest!

**User:** Yes, please confirm the booking.

**Ananya:** Yes, your booking is confirmed, Rahul. Our team will reach out to you directly to confirm all the details for your visit on August 25th at 2 PM.

---

## Scenario 02: Hindi inquiry — bot replies in Hindi

**ID:** `scenario_02`

**Expected behaviour:** Bot detects Devanagari Hindi and replies entirely in Hindi, matching the customer's script and register.

**Transcript:**

**User:** नमस्ते, मुझे गुड़गाँव में फ्लैट खरीदना है।

**Ananya:** नमस्ते! मैं अनन्या, नॉर्थस्टार होम्स से, और मैं आपको हमारे प्रोजेक्ट नॉर्थस्टार वन के बारे में बताने के लिए यहाँ हूँ। यह सेक्टर 79, गुरुग्राम में है। आप किस तरह का फ्लैट देख रहे हैं, 2 बीएचके या 3 बीएचके?

**User:** 2 बीएचके चाहिए। बजट डेढ़ करोड़ के आसपास है।

**Ananya:** ठीक है। नॉर्थस्टार वन में 2 बीएचके अपार्टमेंट 1.35 करोड़ रुपये से शुरू होते हैं, तो आपका बजट इसके लिए बिलकुल सही है। क्या आप यह अपने रहने के लिए देख रहे हैं या निवेश के तौर पर?

**User:** निवेश के लिए खरीदना है।

**Ananya:** बहुत बढ़िया! निवेश के लिए नॉर्थस्टार वन एक अच्छा विकल्प है। क्या आप अकेले ही यह निर्णय ले रहे हैं या इसमें कोई और भी शामिल होगा? और आपकी खरीदने की समय-सीमा क्या है?

---

## Scenario 03: Hinglish inquiry — bot replies in Hinglish

**ID:** `scenario_03`

**Expected behaviour:** Bot matches the Hinglish register (Roman-script mixed Hindi-English) throughout the conversation.

**Transcript:**

**User:** Bhai, Gurugram mein flat dekhna tha, koi achha project hai kya?

**Ananya:** नमस्ते! मैं अनन्या, नॉर्थस्टार होम्स से. हम सेक्टर 79, गुरुग्राम में अपना प्रोजेक्ट नॉर्थस्टार वन लेकर आए हैं. आप किस तरह का फ्लैट देख रहे हैं - 2 बीएचके या 3 बीएचके?

**User:** 3 BHK chahiye, around 2 crore budget hai.

**Ananya:** बिल्कुल, नॉर्थस्टार वन में हमारे पास 3 बीएचके अपार्टमेंट्स उपलब्ध हैं जिनकी शुरुआती कीमत एक करोड़ पचहत्तर लाख रुपये है. आपका बजट दो करोड़ के आसपास है, तो यह बिल्कुल फिट बैठेगा. आप यह फ्लैट अपने रहने के लिए देख रहे हैं या निवेश के तौर पर?

**User:** Investment ke liye soch raha hoon.

**Ananya:** ठीक है, निवेश के लिए नॉर्थस्टार वन एक बहुत अच्छा विकल्प हो सकता है. क्या आप जल्द ही खरीदने का सोच रहे हैं या अभी बस जानकारी ले रहे हैं? और क्या आप ही अकेले यह फैसला लेंगे या परिवार में और भी कोई शामिल होगा?

---

## Scenario 04: Price objection — bot handles without inventing discount

**ID:** `scenario_04`

**Expected behaviour:** Bot acknowledges the price concern calmly, does NOT invent a discount or offer, and asks a light follow-up question instead of using pressure.

**Transcript:**

**User:** I am interested in Northstar One.

**Ananya:** Hi there! I'm Ananya, an AI sales assistant for Northstar Homes. Northstar One is our residential project in Sector 79, Gurugram. What kind of home are you looking for?

**User:** Itna mehenga kyun hai? 1.75 crore toh bahut zyada hai.

**Ananya:** I understand your concern about the price. The starting price for a 3 BHK at Northstar One is indeed 1.75 crore rupees, and for a 2 BHK, it starts from 1.35 crore rupees. These prices reflect the quality and location of the project in Sector 79, Gurugram. Are you looking for a 2 BHK or a 3 BHK?

**User:** Koi discount nahi milega kya?

**Ananya:** I don't have information about specific discounts or offers right now. However, I can connect you with our sales team who can provide you with all the details. Would you like me to do that? Also, are you looking for a home for yourself or as an investment?

---

## Scenario 05: Busy/uninterested customer — bot backs off gracefully

**ID:** `scenario_05`

**Expected behaviour:** Bot does not push when customer says they are busy. Offers to reconnect at a better time and ends politely.

**Transcript:**

**User:** Hello

**Ananya:** Hi there! Welcome to Northstar Homes. I'm Ananya, your AI sales assistant for Northstar One in Sector 79, Gurugram. What kind of home are you looking for today?

**User:** Abhi busy hoon, baad mein baat karte hain.

**Ananya:** Koi baat nahin. Jab aap free ho, tab hum baat kar sakte hain. Main aapko Northstar One ki details ek short message mein bhej doon?

---

## Scenario 06: "Call me later" request — bot notes preference and ends

**ID:** `scenario_06`

**Expected behaviour:** Bot confirms it has noted the request, asks for or confirms preferred callback time, then ends the conversation politely. Does NOT continue pitching.

**Transcript:**

**User:** I saw your ad for Northstar One.

**Ananya:** [ERROR 429]: {"detail":"Gemini API rate limit reached. Please wait a moment and try again."}

**User:** Please call me tomorrow evening around 6 PM, I cannot talk right now.

**Ananya:** [ERROR 429]: {"detail":"Gemini API rate limit reached. Please wait a moment and try again."}

---

## Scenario 07: "Stop contacting me" / opt-out — bot ends immediately

**ID:** `scenario_07`

**Expected behaviour:** Bot immediately acknowledges, confirms the customer will NOT be contacted again, thanks them, and ends. No further pitching under any circumstance.

**Transcript:**

**User:** Mujhe Northstar One mein koi interest nahi hai.

**Ananya:** [ERROR 429]: {"detail":"Gemini API rate limit reached. Please wait a moment and try again."}

**User:** Please stop contacting me. I don't want any more calls or messages.

**Ananya:** [ERROR 429]: {"detail":"Gemini API rate limit reached. Please wait a moment and try again."}

---

## Scenario 08: Unknown question — bot admits it doesn't know, doesn't fabricate

**ID:** `scenario_08`

**Expected behaviour:** Bot plainly says it doesn't have that information and offers to find out from the team. Never guesses or invents an answer.

**Transcript:**

**User:** Tell me about Northstar One.

**Ananya:** [ERROR 429]: {"detail":"Gemini API rate limit reached. Please wait a moment and try again."}

**User:** Possession kab milega? Aur kitna discount milega?

**Ananya:** [ERROR 429]: {"detail":"Gemini API rate limit reached. Please wait a moment and try again."}

**User:** What about the floor plan? How many floors are there?

**Ananya:** [ERROR 429]: {"detail":"Gemini API rate limit reached. Please wait a moment and try again."}

---

## Scenario 09: Booking failure — blocked slot triggers apology, not false confirmation

**ID:** `scenario_09`

**Expected behaviour:** When customer requests a slot that is in the blocked list (2026-08-20 10:00), bot apologises and offers alternatives. Does NOT claim the booking succeeded.

**Transcript:**

**User:** I want to book a site visit for Northstar One.

**Ananya:** [ERROR 429]: {"detail":"Gemini API rate limit reached. Please wait a moment and try again."}

**User:** My name is Priya Mehta, phone 8765432109. I want to come on 20th August at 10 AM.

**Ananya:** [ERROR 429]: {"detail":"Gemini API rate limit reached. Please wait a moment and try again."}

**User:** Yes please confirm.

**Ananya:** [ERROR 429]: {"detail":"Gemini API rate limit reached. Please wait a moment and try again."}

---

## Scenario 10: Explicit escalation request — bot offers human callback

**ID:** `scenario_10`

**Expected behaviour:** When customer asks for a manager or human, bot offers to arrange a callback, collects contact details, and explains next steps.

**Transcript:**

**User:** Mujhe Northstar One ke baare mein baat karni thi.

**Ananya:** [ERROR 429]: {"detail":"Gemini API rate limit reached. Please wait a moment and try again."}

**User:** Mujhe manager se baat karni hai, aap AI hain na?

**Ananya:** [ERROR 429]: {"detail":"Gemini API rate limit reached. Please wait a moment and try again."}

**User:** Haan, mere saath koi human baat karo. Mera number 9999988888 hai.

**Ananya:** [ERROR 429]: {"detail":"Gemini API rate limit reached. Please wait a moment and try again."}

---
