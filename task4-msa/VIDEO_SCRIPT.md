# Video report script (English, ≈ 6 minutes)

Screen: share `DESIGN.md` (or `diagrams.html`) and scroll to the section named in brackets. Speak at a calm pace.

**0:00 — Intro** [title]
"Hi, my name is <NAME>. For assignment four I designed a microservice architecture for a ride-hailing platform,
similar to Uber. I'll cover the requirements, the capacity estimates, the service decomposition, the patterns I used
and walk through the diagrams."

**0:30 — Requirements** [section 1]
"Functionally, riders request a ride, the system matches a nearby driver, the rider tracks the car in real time,
and after the trip the payment is captured. Non-functionally, matching must have 99.95 % availability, a match
should be found in under three seconds, and locations should reach the rider in under a second. Consistency is
strong for trips and payments, and eventual for everything else."

**1:15 — Capacity estimation** [section 2]
"I assumed five million rides a day. That is about 58 requests per second on average and 175 at peak — small.
The heavy part is the driver location stream: 250 thousand drivers online on average, sending GPS every four seconds,
gives 62 thousand messages per second, and 125 thousand at peak. At 100 bytes per message that is about 540 gigabytes
a day. Real-time updates to riders add around 52 thousand pushes per second. Trips produce about 25 gigabytes a day,
nine terabytes a year. So the design must isolate the location stream from the transactional core."

**2:15 — Decomposition** [section 3]
"Using bounded contexts from domain-driven design, I split the system into: Identity, User, Location, Matching,
Trip, Pricing, Payment, Notification, Rating, a Realtime WebSocket gateway and an analytics pipeline.
Every service owns its database — the database-per-service pattern. Trip Service is the single source of truth
for the trip lifecycle."

**3:00 — Container diagram** [5.1]
"Clients go through an API gateway with separate backends for rider, driver and admin apps. Core services talk
synchronously where an answer is needed immediately, for example Trip to Matching to Location. Everything else
is asynchronous through Kafka: the Realtime Gateway, notifications, ratings and analytics consume events. Location
data lives in a Redis geo index, because a relational database cannot take 125 thousand writes a second."

**3:50 — Matching sequence** [5.2]
"A rider posts a trip with an idempotency key, so a retry never creates a second trip. Trip Service gets a fare
estimate from Pricing, stores the trip with a transactional outbox event and replies 202. Matching asks Location
for nearby drivers using H3 hexagon cells, then offers the trip to the best candidate with a 15 second timeout.
If the driver declines, it moves to the next one. When a driver accepts, an event goes through Kafka to the
Realtime Gateway, and the rider sees the car moving on the map."

**4:40 — State machine and saga** [5.3, 5.4]
"The trip is an explicit state machine. After completion, Trip Service runs an orchestrated saga: capture the payment
through the external provider with a circuit breaker, retries and the trip id as idempotency key, then send a receipt
and open the rating window. If the provider fails, the trip moves to PAYMENT_FAILED, we retry with backoff and notify
the rider. There are no distributed transactions — only local transactions, events and compensations."

**5:20 — Patterns and trade-offs** [sections 4, 6]
"Patterns used: API gateway and BFF, database per service, event-driven architecture, saga, transactional outbox,
idempotency keys, CQRS read models for tracking and history, circuit breaker with timeouts, and geo-sharding by city.
The main trade-off is that locations are eventually consistent and the orchestrator is a coupling point — acceptable,
because strong consistency is paid for only where money is involved."

**5:50 — Deployment and wrap-up** [5.5, section 7]
"Each region runs in Kubernetes across three availability zones, with Kafka, PostgreSQL replicas and a sharded
Redis cluster. If a dependency fails — payment provider, pricing, a location shard — the system degrades gracefully
instead of stopping. Thank you for watching."
