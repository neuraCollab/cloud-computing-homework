# Ride-Hailing Platform ("Uber-like") — Microservice Architecture, High-Level Design

Course assignment 4: pick an architectural case, decompose the functional requirements into
microservices, estimate traffic and data volumes, and design an MSA using patterns.

All diagrams are [Mermaid](https://mermaid.js.org/) (rendered natively by GitHub/GitLab; also see `diagrams.html`).

---

## 1. Requirements

### Functional
| # | Requirement |
|---|-------------|
| F1 | Rider and driver sign up / log in / log out |
| F2 | Driver goes online/offline and streams GPS position |
| F3 | Rider sees the fare estimate and requests a ride (pickup → destination) |
| F4 | System matches the request with a nearby available driver; driver accepts or declines |
| F5 | Rider tracks the driver's position on the map in real time |
| F6 | Trip lifecycle: start, finish, cancel |
| F7 | Payment for a finished trip (card via an external payment provider) |
| F8 | Mutual ratings; push/SMS notifications; trip history |

### Non-functional
| Attribute | Target |
|-----------|--------|
| Availability | 99.95 % for request-ride and matching; degraded mode (no ratings/history) is acceptable |
| Latency | Match found p95 < 3 s; location update to rider's screen p95 < 1 s |
| Scalability | Horizontal; scale by city/region (geo-sharding) |
| Consistency | Strong for trips and payments (money!); eventual for locations, ratings, analytics |
| Reliability | No double charges, no lost trips (idempotency, outbox, saga) |
| Observability | Tracing, metrics, centralized logs, per-service SLOs |
| Clients | Rider app, driver app (mobile), admin web console |

---

## 2. Capacity estimation

Assumptions: **5 M rides/day**, 250 k drivers online on average (500 k at peak), peak = 3 × average,
average ride (request → drop-off) = 20 min, drivers send GPS every 4 s, one GPS message ≈ 100 B.

| Metric | Calculation | Result |
|--------|-------------|--------|
| Ride requests | 5 M / 86 400 s | **≈ 58 req/s avg, ≈ 175 req/s peak** |
| Concurrent rides (Little's law) | 58 × 1 200 s | ≈ 70 k avg, **≈ 210 k peak** |
| Driver location updates | 250 k / 4 s (avg), 500 k / 4 s (peak) | **≈ 62 k msg/s avg, 125 k msg/s peak** |
| Location ingest bandwidth | 62.5 k × 100 B (avg), 125 k × 100 B (peak) | ≈ 6 MB/s avg, **12.5 MB/s peak** |
| Location data volume | 6.25 MB/s × 86 400 s | ≈ **0.54 TB/day**; 7 days hot ≈ 3.8 TB, older → cold storage (S3) |
| Real-time pushes to riders | 210 k rides at peak / 4 s | ≈ **52 k msg/s** over WebSocket |
| Trip data | 5 M × ~5 KB (trip + events + route polyline) | ≈ 25 GB/day ≈ **9 TB/year** |
| Payment data | 5 M rides × 2 records (authorize, capture) × ~1 KB | ≈ 10 GB/day |

**Conclusions that drive the design**
1. The system is dominated by the **location stream** (125 k msg/s) — it must be isolated from the transactional
   core: separate service, in-memory geo index, Kafka as a buffer, no relational DB on that path.
2. **Trips and payments** are low-throughput (175 req/s) but need strong consistency → PostgreSQL per service + saga.
3. **Real-time fan-out** (52 k msg/s to 210 k connections) needs a dedicated stateless WebSocket gateway tier.

---

## 3. Bounded contexts (DDD) → services

| Bounded context | Service | Responsibility | Data store |
|-----------------|---------|----------------|------------|
| Identity | **Identity Service** | Registration, login, JWT/refresh tokens, OAuth | PostgreSQL |
| Accounts | **User Service** | Rider/driver profiles, vehicles, documents (KYC) | PostgreSQL |
| Geo | **Location Service** | Ingest driver GPS, maintain geo index (H3 cells), "drivers near X" query | Redis (GEO/H3 index), Kafka, Cassandra/S3 for history |
| Dispatch | **Matching Service** | Choose a driver for a request, offer → accept/decline/timeout, retries | Redis (offers state), PostgreSQL |
| Trips | **Trip Service** | Source of truth for the trip lifecycle (state machine), orchestrates the trip saga | PostgreSQL |
| Pricing | **Pricing Service** | Fare estimate, surge multiplier per H3 cell (demand/supply from Kafka stream) | Redis + PostgreSQL |
| Billing | **Payment Service** | Authorize/capture/refund via external PSP, idempotent, ledger | PostgreSQL |
| Realtime | **Tracking (Realtime) Gateway** | WebSocket fan-out of driver position / trip status to rider app | stateless (Redis pub/sub for routing) |
| Engagement | **Notification Service** | Push/SMS/email | PostgreSQL (templates, delivery log) |
| Reputation | **Rating Service** | Ratings and reviews | PostgreSQL |
| Insight | **Analytics Pipeline** | Stream → data lake → BI, fraud/ETA ML features | S3 + ClickHouse |

Cross-cutting: **API Gateway / BFF** (rider BFF, driver BFF, admin BFF), **Kafka** event bus, service discovery
and config (Kubernetes), observability stack.

---

## 4. Architecture patterns applied

| Pattern | Where and why |
|---------|---------------|
| **API Gateway + BFF** | Single entry point: TLS termination, authN (JWT validation), rate limiting, routing; separate BFFs for rider/driver/admin apps because their payloads differ |
| **Database per service** | Each service owns its store; no shared tables; other services use APIs or events |
| **Event-driven architecture (Kafka)** | Location stream, trip events (`TripRequested`, `DriverAssigned`, `TripCompleted`…), decoupled notifications/analytics/rating |
| **Saga (orchestration)** | Trip Service orchestrates *complete trip → capture payment → send receipt → request rating*; compensations: void/refund on failure — no distributed transactions |
| **Transactional Outbox** | Services write state and the outgoing event in one local DB transaction; a relay publishes to Kafka → no lost/duplicated-state events |
| **Idempotency keys** | Ride request and payment endpoints accept an `Idempotency-Key` — safe client/PSP retries, no double charge |
| **CQRS / read models** | Trip history and rider tracking use denormalized read models built from events; the write model stays in Trip Service |
| **Circuit breaker, timeout, retry with backoff, bulkhead** | Calls to PSP, Pricing, Maps API; a failing Pricing falls back to a cached fare range |
| **Geo-sharding (partition by H3 cell / city)** | Location, Matching and Kafka partitions keyed by region → linear horizontal scale and data locality |
| **Competing consumers / consumer groups** | Scaling Kafka consumers (analytics, notifications) |
| **Sidecar / service mesh (mTLS, retries, telemetry)** | Uniform security and observability without changing service code |
| **Strangler Fig** | Migration path if starting from a monolith: extract Location → Payment → Notification first |

---

## 5. Diagrams

### 5.1 Container (component) diagram

```mermaid
flowchart TB
    RA["Rider App"]:::client
    DA["Driver App"]:::client
    AD["Admin Web"]:::client

    GW["API Gateway / BFF<br/>authN, rate limit, routing"]
    RT["Realtime Gateway<br/>WebSocket"]

    subgraph CORE["Synchronous core services"]
        direction LR
        ID["Identity"]
        US["User"]
        TR["Trip<br/>state machine + saga"]
        MA["Matching"]
        PR["Pricing"]
        PA["Payment"]
        LO["Location"]
    end

    KAFKA[["Kafka event bus"]]

    subgraph ASYNC["Event consumers"]
        direction LR
        NO["Notification"]
        RAT["Rating"]
        AN["Analytics pipeline"]
    end

    subgraph DATA["Data stores"]
        direction LR
        PG[("PostgreSQL<br/>one DB per service")]
        RD[("Redis<br/>geo index, offers")]
        LAKE[("S3 data lake +<br/>ClickHouse")]
    end

    PSP["Payment provider"]:::ext
    MAPS["Maps / ETA API"]:::ext
    PUSH["Push / SMS"]:::ext

    RA --> GW
    DA --> GW
    AD --> GW
    DA -->|GPS every 4 s| LO
    RT -->|positions, status| RA

    GW --> ID
    GW --> US
    GW --> TR
    GW --> RAT
    TR --> MA
    TR --> PR
    TR --> PA
    MA --> LO

    PA --> PSP
    PR --> MAPS

    CORE -->|state| PG
    LO --> RD
    MA --> RD
    CORE -->|outbox events| KAFKA
    KAFKA --> RT
    KAFKA --> ASYNC
    AN --> LAKE
    RAT --> PG
    NO --> PUSH

    classDef client fill:#e8f1ff,stroke:#3b6fd4
    classDef ext fill:#f2f2f2,stroke:#888,stroke-dasharray: 4 3
```

### 5.2 Sequence: request a ride and get matched

```mermaid
sequenceDiagram
    autonumber
    actor R as Rider App
    participant G as API Gateway
    participant T as Trip Service
    participant P as Pricing
    participant M as Matching
    participant L as Location
    actor D as Driver App
    participant K as Kafka
    participant RT as Realtime Gateway

    R->>G: POST /trips (pickup, dropoff, Idempotency-Key)
    G->>T: create trip (JWT validated)
    T->>P: estimate fare
    P-->>T: fare range + surge
    T->>T: save Trip = REQUESTED + outbox event
    T-->>R: 202 Accepted, tripId
    T->>M: find driver(tripId, pickup)
    M->>L: drivers near pickup (H3 ring search)
    L-->>M: candidates sorted by ETA
    M->>D: offer (push, 15 s timeout)
    alt driver accepts
        D-->>M: accept
        M->>T: driver assigned
        T->>T: Trip = DRIVER_ASSIGNED
        T->>K: TripDriverAssigned
        K->>RT: event
        RT-->>R: driver, car, ETA
    else decline or timeout
        M->>L: next candidate
    end
    loop every 4 s while driver is en route
        D->>L: GPS update
        L->>K: DriverLocationUpdated
        K->>RT: event
        RT-->>R: new position
    end
```

### 5.3 Trip lifecycle (state machine owned by Trip Service)

```mermaid
stateDiagram-v2
    [*] --> REQUESTED
    REQUESTED --> SEARCHING: matching started
    SEARCHING --> DRIVER_ASSIGNED: driver accepted
    SEARCHING --> NO_DRIVERS: timeout, no candidates
    DRIVER_ASSIGNED --> DRIVER_ARRIVED
    DRIVER_ASSIGNED --> CANCELLED: rider or driver cancels
    DRIVER_ARRIVED --> IN_PROGRESS: trip started
    DRIVER_ARRIVED --> CANCELLED
    IN_PROGRESS --> COMPLETED: destination reached
    COMPLETED --> PAID: payment captured
    COMPLETED --> PAYMENT_FAILED: capture failed
    PAYMENT_FAILED --> PAID: retry succeeded
    NO_DRIVERS --> [*]
    CANCELLED --> [*]
    PAID --> [*]
```

### 5.4 Sequence: trip completion saga (orchestration, no distributed transaction)

```mermaid
sequenceDiagram
    autonumber
    participant T as Trip Service (orchestrator)
    participant PA as Payment Service
    participant PSP as Payment Provider
    participant K as Kafka
    participant N as Notification
    participant RA as Rating Service

    T->>T: Trip = COMPLETED, final fare, outbox event
    T->>PA: CapturePayment(tripId, amount, Idempotency-Key = tripId)
    PA->>PSP: capture (circuit breaker, retry, timeout)
    alt success
        PSP-->>PA: captured
        PA->>PA: ledger entry + outbox event
        PA-->>T: PaymentCaptured
        T->>T: Trip = PAID
        T->>K: TripPaid
        K->>N: send receipt
        K->>RA: open rating window
    else provider failure
        PSP--xPA: error or timeout
        PA-->>T: PaymentFailed
        T->>T: Trip = PAYMENT_FAILED
        T->>K: PaymentFailed
        K->>N: ask the rider to update the card
        Note over T,PA: compensation: retry with backoff,<br/>block new rides until debt is settled
    end
```

### 5.5 Deployment view

```mermaid
flowchart TB
    U["Mobile clients"] --> CDN["CDN / Global LB<br/>GeoDNS to nearest region"]
    CDN --> R1
    CDN --> R2

    subgraph R1["Region A, Kubernetes cluster"]
        direction TB
        I1["Ingress + API Gateway<br/>autoscaled"]
        S1["Stateless services<br/>3+ replicas, HPA<br/>spread over 3 AZ"]
        W1["Realtime Gateway pods<br/>~50 k connections / pod"]
        K1[("Kafka<br/>3 brokers, RF=3")]
        D1[("PostgreSQL<br/>primary + sync replica")]
        C1[("Redis cluster<br/>sharded by H3 cell")]
        I1 --> S1
        S1 --> K1
        S1 --> D1
        S1 --> C1
        K1 --> W1
    end

    subgraph R2["Region B, same layout"]
        X2["..."]
    end

    R1 <-->|async replication of users and ratings| R2
    S1 --> OBS["Observability<br/>Prometheus, Grafana, Loki, Tempo"]
```

---

## 6. Key design decisions and trade-offs

| Decision | Reason | Trade-off |
|----------|--------|-----------|
| Separate **Location Service** with Redis geo index + Kafka | 125 k msg/s peak must not hit a relational DB or the transactional core | Locations are eventually consistent (a few hundred ms stale) — acceptable |
| **Trip Service as the single source of truth** and saga orchestrator | One owner of the lifecycle makes states, timeouts and compensations explicit | Orchestrator is a coupling point; mitigated by stateless replicas + DB persistence of saga state |
| **Kafka** for events rather than only synchronous REST | Decoupling, replay, back-pressure, fan-out to analytics | Operational cost, eventual consistency, need for idempotent consumers |
| **Orchestration** saga instead of choreography | The flow is short and money-related — easier to audit and reason about | Central orchestrator knows more about participants |
| **Geo-sharding** by region | Riders and drivers only interact locally → near-linear scalability | Cross-region trips are rare and handled at the boundary; rebalancing of hot cells |
| **Strong consistency only for Trip and Payment** | Cost of strong consistency is paid where money is involved | Other contexts (ratings, history) can lag |
| **WebSocket gateway separated from business services** | Different scaling profile (many long-lived connections, little CPU) | Another tier to operate; sticky routing through Redis pub/sub |

## 7. Failure scenarios (resilience)

| Failure | Behaviour |
|---------|-----------|
| Payment provider down | Circuit breaker opens; Trip stays `COMPLETED → PAYMENT_FAILED`, capture retried with backoff; riders are not blocked from finishing the trip |
| Pricing Service slow | Timeout + cached fare range from Redis; fare finalized from the actual route at trip end |
| Location Service shard lost | Drivers re-publish within 4 s and the index self-heals; Matching skips the shard meanwhile |
| Kafka consumer lag (notifications) | Core flow unaffected (asynchronous); autoscale consumers on lag |
| Duplicate client request | `Idempotency-Key` returns the original trip instead of creating a second one |
| Region outage | GeoDNS redirects new requests to the nearest healthy region; in-flight trips of the failed region recovered from replicated state |
