# SmartLine Queue AI

MASTER LOVABLE AI PROMPT — SMARTLINE AI FRONTEND

Build a complete, polished, production-style frontend for a healthcare technology project called:

SMARTLINE AI

Intelligent OPD Queue Management System

Tagline:
"Reducing patient waiting time through AI-powered queue prediction and smart hospital operations."

The application is designed specifically for hospitals in Tamil Nadu, India.

1. MOST IMPORTANT GOAL

Create a frontend that looks like a real modern healthcare SaaS product, not a generic AI template.

The design must be:

Clean

Professional

Trustworthy

Calm

Minimal

Highly readable

Modern

Responsive

Easy for patients of different age groups

Easy for doctors who do not want complicated software

Powerful enough for hospital administrators

Do NOT make the interface visually overloaded.

Do NOT use excessive gradients.

Do NOT use excessive glassmorphism.

Do NOT use huge glowing AI effects.

Do NOT make every card colorful.

Do NOT put charts everywhere.

Do NOT create unnecessary features.

The product should feel like something a real hospital could actually use.

2. FRONTEND TECHNOLOGY

Use:

React

Vite

Tailwind CSS

React Router

Lucide React icons

Recharts or another lightweight chart library where necessary

The frontend must be modular and component-based.

IMPORTANT:

This is FRONTEND ONLY.

Do NOT create a Node.js/Express backend.

Do NOT create a separate backend server.

Do NOT tightly couple the UI to a database.

Use realistic mock data initially.

Create a clean API service layer so that the frontend can later connect to a Python Flask REST API.

Example structure:

src/
├── components/
├── pages/
├── layouts/
├── services/
├── hooks/
├── data/
├── types/
├── utils/
└── assets/

Create reusable components instead of duplicating UI.

3. FUTURE BACKEND INTEGRATION

The final application will eventually use:

React Frontend
↓
Python Flask REST API
↓
ML Prediction Engine
↓
Database

The ML backend will eventually contain:

XGBoost

Prophet

LSTM

Custom Context Engine

Dynamic ensemble prediction

No-show prediction

Queue optimization

The frontend must therefore be designed so that mock data can later be replaced with API responses without rewriting the UI.

Create services such as:

authService

patientService

doctorService

adminService

appointmentService

queueService

predictionService

notificationService

Use mock implementations for now.

4. DESIGN LANGUAGE

Create a unique healthcare visual identity for SmartLine AI.

Primary visual direction:

Clean white / very light background

Deep navy or dark blue for important text

Teal / healthcare green as the main accent

Soft blue secondary accents

Neutral gray surfaces

Green for healthy/fast status

Amber for warnings

Red only for genuine danger/critical states

Avoid overly saturated colors.

Use color to communicate meaning, not decoration.

Example status system:

GREEN:
Fast / On Track / Available / Low Risk

AMBER:
Moderate / Waiting / Medium Risk / Attention

RED:
Slow / Emergency / High Risk / Critical

BLUE:
Information / AI prediction / Neutral system status

5. TYPOGRAPHY

Use a highly readable modern font such as:

Inter

or another clean sans-serif.

Typography hierarchy must be obvious.

Use:

Large numbers for important queue predictions

Medium headings

Small supporting metadata

Comfortable line spacing

Strong contrast

Do not make body text tiny.

Patients must be able to understand their queue information immediately.

6. GLOBAL UI PRINCIPLES

Every page should follow:

Consistent spacing

Consistent card radius

Consistent button styles

Consistent typography

Consistent icon usage

Clear visual hierarchy

Plenty of whitespace

No unnecessary borders

No visual clutter

Use subtle shadows only when useful.

Cards should feel lightweight.

Do not put everything inside cards.

Use sections and whitespace to create hierarchy.

7. RESPONSIVENESS

The application must work beautifully on:

Desktop

Laptop

Tablet

Mobile

Patient interface should be mobile-first.

Doctor and Admin interfaces should prioritize desktop/tablet but remain responsive.

Never allow:

Horizontal overflow

Broken charts

Overlapping buttons

Text clipping

Broken navigation

8. APPLICATION ROLES

Create three completely distinct experiences:

PATIENT

DOCTOR

ADMIN

Each role must have its own dashboard and navigation.

9. LANDING PAGE

Create a professional SmartLine AI landing page.

Hero section:

SMARTLINE AI

"Know when your turn is coming."

Supporting text:

"AI-powered OPD queue prediction that helps patients spend less time waiting and helps hospitals operate more efficiently."

Primary CTA:

"Book an Appointment"

Secondary CTA:

"View Queue"

Include a tasteful visual representation of the live queue prediction concept.

Do NOT use stock-looking AI robot graphics.

Instead create a clean healthcare dashboard-inspired visual.

Include sections:

How SmartLine AI works

AI-powered prediction

Live queue tracking

Doctor workflow

Hospital analytics

Tamil Nadu / bilingual support

Trust and transparency

Simple CTA

Keep landing page concise.

10. LOGIN PAGE

Create a clean login page.

Fields:

Email / Phone

Password

Role selection:

Patient

Doctor

Admin

Buttons:

"Sign In"

"Create Account"

Include:

"Forgot Password?"

Do not make login visually complicated.

11. PATIENT EXPERIENCE

Patient interface is the most important user-facing experience.

Design it to be extremely easy to understand.

Navigation:

Dashboard

Book Appointment

My Queue

Appointments

Notifications

Feedback

Profile

12. PATIENT DASHBOARD

The primary focus must be the current appointment.

Top section:

"Good morning, [Patient Name]"

Then:

"Your appointment is on track."

MAIN AI PREDICTION CARD:

Token: C-024

Queue Position:
5

Patients Ahead:
4

Estimated Wait:

19 min

Prediction range:

16–22 min

Confidence:

91%

Last updated:

10:32 AM

Queue speed:

● FAST

Include a subtle "AI prediction" label.

The prediction number should be the largest visual element on the page.

Do not overwhelm the user with ML terminology.

Patients should understand the result without knowing anything about machine learning.

13. QUEUE VISUALIZATION

Create a clean horizontal or vertical queue progress visualization.

Example:

YOU

C-024

●────●────●────●────●

4 patients ahead

Show:

Current token

Current serving token

Number of patients ahead

Estimated progression

Include a small text:

"3 patients completed in the last 12 minutes."

14. QUEUE VELOCITY

Create a simple queue speed component.

Examples:

FAST
~4 min/patient

NORMAL
~6 min/patient

SLOW
~9 min/patient

Use color only for the status.

Do not create a huge graphic.

15. APPOINTMENT CARD

Show:

Doctor name
Department
Appointment date
Appointment time
Token
Appointment type
Status

Example:

Dr. Priyadharshini
General Medicine

10:45 AM
Token C-024

Follow-up

Checked In

Include:

"View Queue"

button.

16. MY APPOINTMENTS

Important:

This section is ONLY for queue-related history.

Show:

Appointment ID

Department

Doctor

Date

Time

Appointment type

Token

Queue status

Statuses:

Upcoming
Checked In
Waiting
In Consultation
Completed
Cancelled
No-Show

DO NOT show:

Medical history

Diagnosis

Prescription

Lab results

Clinical records

SmartLine AI is NOT a hospital medical-record system.

17. BOOK APPOINTMENT PAGE

Create a clean multi-step appointment booking flow.

Step 1:
Select Department

Departments:

General Medicine

Cardiology

Orthopedics

Dermatology

ENT

Step 2:
Select Doctor

Step 3:
Select Date

Step 4:
Select Time Slot

Step 5:
Appointment Type

New

Follow-up

Emergency

Step 6:
Confirmation

Show:

Doctor
Department
Date
Time
Token
Estimated initial wait

Final button:

"Confirm Appointment"

18. DIGITAL TOKEN PAGE

Create a digital token screen.

Large:

C-024

Below:

General Medicine
Dr. Priyadharshini

Queue position:
5

Patients ahead:
4

Estimated wait:
19 minutes

Include a QR code placeholder.

Include:

"Show this token at the hospital."

19. NOTIFICATIONS

Create notification center.

Examples:

"Your token C-024 is approaching."

"Queue speed has slowed. Your estimated wait changed from 16 to 22 minutes."

"Dr. Priyadharshini is ready for the next patient."

"Your appointment has been completed."

"Your appointment reminder is scheduled for tomorrow."

Use realistic notifications.

20. FEEDBACK

Create a simple post-appointment feedback page.

Rating:

1–5 stars

Question:

"How was your waiting experience?"

Optional comment box.

Button:

"Submit Feedback"

Keep it simple.

21. DOCTOR DASHBOARD

The doctor interface must be extremely minimal.

Doctors should not need to navigate through many screens.

Main navigation:

Dashboard

Today's Queue

History

Statistics

Profile

MAIN DASHBOARD:

Header:

Dr. Priyadharshini
General Medicine

Status:

● Available

MAIN CURRENT PATIENT CARD:

CURRENT PATIENT

C-018

Keerthana

Follow-up

Consultation:

04:12

Buttons:

[START]
[COMPLETE]

NEXT PATIENT:

C-019
Aravind Kumar

Estimated wait:
22 min

Then show:

Today's Summary

18 completed
4.8 min average
12 remaining

Status:

● ON TRACK

22. DOCTOR QUICK ACTIONS

Large accessible buttons:

CALL NEXT

COMPLETE

TAKE BREAK

EMERGENCY

EXTENDED CONSULTATION

Break options:

15 min
30 min
60 min

Emergency should have a confirmation step.

Do not make emergency controls easy to trigger accidentally.

23. DOCTOR QUEUE

Show next 3–5 patients.

Example:

C-019
Aravind Kumar
~22 min

C-020
Kavya
~28 min

C-021
Vigneshwaran
~34 min

Include appointment type.

Do not show unnecessary patient medical information.

24. DOCTOR STATISTICS

Simple charts:

Consultations completed

Average consultation time

Queue clearance rate

Morning vs afternoon consultation pace

Use only a few meaningful charts.

Avoid dashboard overload.

25. ADMIN DASHBOARD

Admin gets the most information.

But still maintain clean hierarchy.

Sidebar:

Dashboard
Live Queue
No-Show Management
Doctors
Departments
Analytics
Appointments
Notifications
Settings

26. ADMIN OVERVIEW

Top KPI cards:

Total Patients Today

142

Average Wait

21 min

Doctors Active

8

High-Risk No-Shows

4

Then:

LIVE QUEUE STATUS

Show doctors/departments in a table.

Columns:

Doctor
Department
Current Token
Patients Waiting
Average Wait
Queue Speed
Status

Example:

Dr. Priyadharshini
General Medicine
C-018
12 waiting
21 min
Fast
On Track

27. BOTTLENECK ALERTS

Create a clear alert section.

Example:

BOTTLENECK DETECTED

Cardiology

Average wait:
34 min

Suggested action:

"Consider redistributing 2 waiting patients to available capacity."

Button:

"Review"

Use amber/red only when necessary.

28. NO-SHOW MANAGEMENT

Create a dedicated admin page.

Table:

Patient
Token
Doctor
Appointment Time
Minutes Late
No-Show Probability
Risk
Action

Example:

Aravind Kumar
C-029
Dr. Sathish
10:30 AM
18 min
76%
Very High

Actions:

Call Patient
Wait 5 Min
Mark No-Show
Reassign

Risk levels:

Low
Medium
High
Very High

Use color coding carefully.

29. DOCTOR PERFORMANCE

Show doctor performance without making it feel punitive.

Metrics:

Average consultation time

Lifetime average

Today's average

Queue clearance rate

Idle time

No-show rate

Patient satisfaction

Charts:

Morning vs afternoon consultation pace

Weekly consultation trend

Keep charts clean and readable.

30. ANALYTICS DASHBOARD

Create an analytics page.

Sections:

Queue Performance

Prediction Performance

Doctor Utilization

No-Show Trends

Department Comparison

Use:

Line chart

Bar chart

Donut chart only when appropriate

Important:

Do not create fake-looking "AI accuracy" numbers everywhere.

Use mock values only as placeholders.

Clearly structure the UI so real backend values can replace them later.

31. AI PREDICTION TRANSPARENCY

Create a small "Prediction Details" expandable section.

When opened:

Final Prediction:
19 min

Confidence:
91%

Scenario:
Stable Queue

Components:

XGBoost
18 min

Prophet
20 min

LSTM
19 min

Context Adjustment
+1 min

Final:
19 min

IMPORTANT:

Do not expose complicated ML mathematics to normal patients.

This transparency view is primarily useful for administrators and demonstrations.

32. AI STATUS COMPONENT

Create a subtle status indicator:

AI PREDICTION
Updated 32 seconds ago

● Prediction engine active

Do not use animated glowing AI effects.

33. LIVE QUEUE DISPLAY

Create an optional hospital TV/public display screen.

Header:

SMARTLINE AI
LIVE OPD QUEUE

NOW SERVING:

C-018

Room 3

UP NEXT:

C-019
~10:42 AM

C-020
~10:48 AM

C-021
~10:54 AM

QUEUE SPEED:
FAST

Average wait:
22 min

This screen must be readable from a distance.

Use very large typography.

34. TAMIL + ENGLISH

The UI should be prepared for bilingual support.

Add a language switch:

EN
தமிழ்

Do not translate every page manually right now.

Create the structure so localization can be added later.

Include sample Tamil UI text in appropriate places, for example:

"உங்கள் டோக்கன்"

"காத்திருப்பு நேரம்"

"அடுத்த நோயாளர்"

"அறை எண் 3-க்கு வரவும்"

Use correct Tamil Unicode.

35. INDIAN / TAMIL NADU CONTEXT

Use realistic sample data.

Patient names should be predominantly realistic Tamil Nadu/Indian names.

Examples:

Aravind Kumar
Karthikeyan
Sathish Kumar
Vigneshwaran
Dinesh Kumar
Pradeep Kumar
Suresh Kumar
Priyadharshini
Keerthana
Kavya
Harini
Nandhini
Dharani
Divya
Swetha

Cities:

Coimbatore
Chennai
Madurai
Salem
Trichy

Use:

Indian phone format
₹ when financial information is ever required
DD/MM/YYYY
Tamil + English

Do NOT use Western-only fake patient names throughout the application.

36. ACCESSIBILITY

Design for patients of different ages.

Use:

Large readable text

High contrast

Clear buttons

Large touch targets

Simple wording

Icons + text instead of icons alone

Avoid relying only on color

Important information must remain understandable even without color.

37. EMPTY STATES

Create polished empty states.

Examples:

"No upcoming appointments"

"No notifications"

"No patients currently waiting"

"No high-risk no-shows"

Keep them friendly and informative.

38. LOADING STATES

Create skeleton loaders for:

Queue prediction

Appointment list

Doctor queue

Admin analytics

Do not use generic spinning loaders everywhere.

39. ERROR STATES

Create clean error messages.

Example:

"Queue information is temporarily unavailable."

"Please try again in a moment."

Include:

Retry

Do not expose technical errors such as:

500 Internal Server Error
API failed
database exception

to normal users.

40. RESPONSIVE MOBILE PATIENT DESIGN

On mobile:

Bottom navigation:

Home
Queue
Appointments
Notifications
Profile

The AI prediction card should remain the primary focus.

Use sticky bottom navigation if appropriate.

41. DESKTOP ADMIN DESIGN

Admin desktop layout:

Left sidebar
Top header
Main content area

Sidebar should be collapsible.

Do not make sidebar excessively wide.

Use icons with labels.

42. MICRO-INTERACTIONS

Use subtle animations only where useful:

Button hover

Page transitions

Queue progress update

Notification appearance

Number update

Avoid:

Excessive bouncing

Constant animations

Glowing effects

Large animated backgrounds

Distracting transitions

The system should feel fast and professional.

43. DO NOT OVERFIT THE UI TO MOCK DATA

This is very important.

The UI must NOT be designed around one specific patient, doctor, token number, or fixed number of cards.

Use reusable components and dynamic data.

For example:

Do NOT hard-code:

"Dr. Priyadharshini always has 12 patients."

Instead create reusable doctor cards that accept dynamic data.

Do NOT hard-code exactly 5 queue patients.

The backend may later return 2, 8, or 20.

The UI must adapt.

44. DO NOT UNDER-DESIGN THE APPLICATION

Although the UI must remain simple, do not make it look like a basic student CRUD application.

It should feel like a genuine healthcare technology product.

Use:

Professional spacing

Strong hierarchy

Meaningful charts

Refined cards

Consistent components

Realistic data

Thoughtful empty states

Responsive layouts

Clear role-based experiences

The goal is:

"SIMPLE TO USE"

not:

"SIMPLE LOOKING."

45. DO NOT OVER-DESIGN THE APPLICATION

Avoid turning every screen into a dashboard.

Patients should not see:

10 KPI cards
5 charts
AI model weights
technical metrics
database information

Patients only need the information required to manage their appointment.

Doctors need operational information.

Admins need analytics.

Follow role-based information density.

46. DATA MODEL COMPATIBILITY

Design frontend types/interfaces compatible with future backend data.

Important entities:

Patient
Doctor
Department
Appointment
Queue
Prediction
Notification
Feedback

Appointment should support:

id
patient
doctor
department
appointmentDate
timeSlot
tokenNumber
appointmentType
status
checkInTime
consultationStartTime
consultationEndTime
waitingTimeActual
patientsAhead
noShowRisk
isWalkIn
isReassigned

Prediction should support:

appointmentId
xgboostPrediction
prophetPrediction
lstmPrediction
contextAdjustment
finalPrediction
confidenceScore
algorithmWeights
scenarioDetected
actualWaitTime
accuracy
createdAt

Do not expose database implementation details directly in UI components.

47. MOCK DATA

Create a realistic mock dataset.

Use at least:

15 patients

6 doctors

5 departments

20 appointments

Multiple queue states

Multiple no-show risk levels

Multiple prediction scenarios

Do not use identical data repeatedly.

Use realistic Tamil Nadu names.

48. SECURITY / ROLE UI

The UI should behave differently based on role.

Patient:

Cannot access admin pages.

Doctor:

Cannot access admin management.

Admin:

Can access management and analytics.

Create route guards / role-based route structure on the frontend.

Remember that real authorization will ultimately be enforced by Flask.

49. IMPORTANT SCOPE RESTRICTIONS

DO NOT implement:

Prescription module

Medical records

Diagnosis

Lab reports

Pharmacy

Billing

Insurance

Detailed clinical history

These are outside the current SmartLine AI scope.

The application is specifically an OPD queue management and prediction platform.

50. FINAL QUALITY STANDARD

Before finishing, inspect every page.

Check:

Desktop layout

Mobile layout

Navigation

Buttons

Forms

Tables

Charts

Empty states

Loading states

Error states

Typography

Spacing

Accessibility

Consistency

Remove:

Duplicate components

Unnecessary sections

Placeholder lorem ipsum

Random gradients

Excessive colors

Fake AI decorations

Broken links

Console errors

Hard-coded UI assumptions

The finished frontend should look like a polished healthcare SaaS product suitable for:

MCA final-year project demonstration

College project review

Technical viva

Hackathon/demo presentation

Future Flask backend integration

FINAL DESIGN DIRECTION

The final visual feeling should be:

"Calm healthcare + intelligent technology + operational clarity."

Not:

"Generic AI dashboard."

Not:

"Hospital management software from 2010."

Not:

"Over-designed futuristic AI website."

SmartLine AI should feel unique through its information architecture and queue-prediction experience, not through excessive visual effects.

Prioritize:

Patient clarity

Queue prediction visibility

Doctor simplicity

Admin intelligence

Tamil Nadu context

Responsive design

Backend/API readiness

Professional visual consistency

Build the complete frontend now using mock data.

Do not create the Flask backend yet.

Do not create a Node.js backend.

Make the code clean, reusable, and ready to be exported to another development environment later.

This project was built with [Lovable](https://lovable.dev).

**Live app**: https://opd-smart-path.lovable.app

## Build with Lovable

Continue developing this project in the [Lovable editor](https://lovable.dev/projects/2383013f-5bb1-4855-8e4c-cba710d29366).

- **Ship faster**: describe what you want to build and Lovable handles the code.
- **Stay in sync**: every change made in Lovable is committed straight to this repository.
- **Full ownership**: this code is yours. Push to `main` on GitHub and your changes sync back into Lovable, ready for your next prompt.

## Development

Prefer working locally? You need Node.js and npm — [install with nvm](https://github.com/nvm-sh/nvm#installing-and-updating).

```sh
git clone <this-repository-url>
cd <repository-name>
npm i
npm run dev
```
