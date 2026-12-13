# Diagram notation

Read only the sections the task needs. Every example uses one running system: a shop with a web app, an API, a database, and an external payment provider. Replace names, keep the structure.

## Conventions

| Item | Convention |
| --- | --- |
| File names | `context.mmd`, `container.mmd`, `component-<container>.mmd`, `dynamic-<scenario>.mmd`, `deployment-<env>.mmd`, `sequence-<scenario>.mmd`, `state-<entity>.mmd`, `er-<context>.mmd`, `dfd-<scope>.mmd`, `workspace.dsl` |
| Identifiers | lowerCamelCase, same in DSL and Mermaid (`webApp`, `api`, `db`) |
| Arrow label | `<intent>` then technology: `"Places order", "JSON/HTTPS"` |
| Colors (C4 default) | Person `#08427b`, internal system/container `#1168bd`/`#438dd5`, component `#85bbf0`, external `#999999` |
| Shapes | Person: person; data store: cylinder; queue: pipe; external: grey |
| Title | C4 diagrams: `title` line. Flowchart, state, ER: YAML front matter `title:` |
| Legend | Structurizr and C4-PlantUML render one; Mermaid C4 does not, so add a legend comment and a legend table under the diagram in arc42 |

## C4 in Mermaid

Mermaid C4 is experimental. Keep diagrams small; use `UpdateLayoutConfig` and `UpdateRelStyle` offsets to fix overlaps.

### System context

```mermaid
C4Context
  title System context: Shop
  Person(customer, "Customer", "Buys products online")
  System(shop, "Shop", "Sells products, takes orders")
  System_Ext(payment, "Payment Provider", "Authorizes card payments")
  System_Ext(mail, "Email Service", "Sends order confirmations")
  Rel(customer, shop, "Browses and places orders", "HTTPS")
  Rel(shop, payment, "Authorizes payment", "REST/HTTPS")
  Rel(shop, mail, "Sends confirmation", "SMTP")
  UpdateLayoutConfig($c4ShapeInRow="3", $c4BoundaryInRow="1")
```

### Container

```mermaid
C4Container
  title Containers: Shop
  Person(customer, "Customer", "Buys products online")
  System_Ext(payment, "Payment Provider", "Authorizes card payments")
  System_Boundary(shop, "Shop") {
    Container(webApp, "Web App", "React, TypeScript", "Catalog and checkout UI")
    Container(api, "Order API", "Kotlin, Spring Boot", "Orders, pricing, checkout")
    ContainerDb(db, "Order DB", "PostgreSQL", "Orders and customers")
    ContainerQueue(events, "Order Events", "Kafka", "OrderPlaced, OrderPaid")
  }
  Rel(customer, webApp, "Uses", "HTTPS")
  Rel(webApp, api, "Places order", "JSON/HTTPS")
  Rel(api, db, "Reads and writes", "JDBC")
  Rel(api, events, "Publishes order events", "Kafka protocol")
  Rel(api, payment, "Authorizes payment", "REST/HTTPS")
  UpdateRelStyle(api, payment, $offsetY="-20")
```

### Component

```mermaid
C4Component
  title Components: Order API
  Container(webApp, "Web App", "React", "Checkout UI")
  ContainerDb(db, "Order DB", "PostgreSQL", "Orders")
  Container_Boundary(api, "Order API") {
    Component(orderCtl, "Order Controller", "Spring MVC", "HTTP adapter for orders")
    Component(checkout, "Checkout Service", "Kotlin", "Checkout use case")
    Component(orderRepo, "Order Repository", "Spring Data JDBC", "Persistence adapter")
  }
  Rel(webApp, orderCtl, "Submits checkout", "JSON/HTTPS")
  Rel(orderCtl, checkout, "Calls")
  Rel(checkout, orderRepo, "Saves order")
  Rel(orderRepo, db, "Reads and writes", "JDBC")
```

### Dynamic

Statement order is the step order. Number the steps in the label so readers can cite them.

```mermaid
C4Dynamic
  title Dynamic: checkout happy path
  Person(customer, "Customer")
  Container(webApp, "Web App", "React")
  Container(api, "Order API", "Kotlin, Spring Boot")
  ContainerDb(db, "Order DB", "PostgreSQL")
  System_Ext(payment, "Payment Provider")
  Rel(customer, webApp, "1. Confirms cart", "HTTPS")
  Rel(webApp, api, "2. POST /orders", "JSON/HTTPS")
  Rel(api, payment, "3. Authorize amount", "REST/HTTPS")
  Rel(api, db, "4. Insert order PAID", "JDBC")
```

### Deployment

```mermaid
C4Deployment
  title Deployment: production
  Deployment_Node(cloud, "Cloud region", "eu-west-1") {
    Deployment_Node(k8s, "Kubernetes cluster", "Managed Kubernetes") {
      Deployment_Node(pod, "order-api pod", "3 replicas") {
        Container(api, "Order API", "Kotlin, Spring Boot", "Orders")
      }
    }
    Deployment_Node(rds, "Managed PostgreSQL", "Multi-AZ") {
      ContainerDb(db, "Order DB", "PostgreSQL 16", "Orders")
    }
  }
  Rel(api, db, "Reads and writes", "TLS/JDBC")
```

## Structurizr DSL

One model, many views. Element identifiers are stable; views select from the model. Structurizr renders the legend (key) automatically.

```
workspace "Shop" "Architecture model of the shop" {
  !identifiers hierarchical

  model {
    customer = person "Customer" "Buys products online"
    payment = softwareSystem "Payment Provider" "Authorizes card payments" {
      tags "External"
    }
    shop = softwareSystem "Shop" "Sells products, takes orders" {
      webApp = container "Web App" "Catalog and checkout UI" "React, TypeScript"
      api = container "Order API" "Orders, pricing, checkout" "Kotlin, Spring Boot"
      db = container "Order DB" "Orders and customers" "PostgreSQL" {
        tags "Database"
      }
    }

    customer -> shop.webApp "Places orders" "HTTPS"
    shop.webApp -> shop.api "Places order" "JSON/HTTPS"
    shop.api -> shop.db "Reads and writes" "JDBC"
    shop.api -> payment "Authorizes payment" "REST/HTTPS"

    prod = deploymentEnvironment "Production" {
      deploymentNode "Cloud region" "" "eu-west-1" {
        deploymentNode "Kubernetes" "" "Managed Kubernetes" {
          containerInstance shop.api
        }
        deploymentNode "Managed PostgreSQL" "" "Multi-AZ" {
          containerInstance shop.db
        }
      }
    }
  }

  views {
    systemContext shop "Context" "System context: Shop" {
      include *
      autolayout lr
    }
    container shop "Containers" "Containers: Shop" {
      include *
      autolayout lr
    }
    dynamic shop "Checkout" "Checkout happy path" {
      customer -> shop.webApp "Confirms cart"
      shop.webApp -> shop.api "POST /orders"
      shop.api -> payment "Authorize amount"
      shop.api -> shop.db "Insert order PAID"
      autolayout lr
    }
    deployment shop prod "Production" "Deployment: production" {
      include *
      autolayout lr
    }
    styles {
      element "Person" {
        shape person
        background #08427b
        color #ffffff
      }
      element "Database" {
        shape cylinder
      }
      element "External" {
        background #999999
        color #ffffff
      }
    }
    theme default
  }
}
```

`theme default` gives the standard C4 colors for system and container. Dynamic views may only use relationships that exist in the model. Add the relationship to the model first.

## PlantUML C4 (alternative)

Use when the repository already renders PlantUML. `SHOW_LEGEND()` draws the legend.

```plantuml
@startuml
!include <C4/C4_Container>
title Containers: Shop
Person(customer, "Customer", "Buys products online")
System_Ext(payment, "Payment Provider", "Authorizes card payments")
System_Boundary(shop, "Shop") {
  Container(webApp, "Web App", "React, TypeScript", "Catalog and checkout UI")
  Container(api, "Order API", "Kotlin, Spring Boot", "Orders, checkout")
  ContainerDb(db, "Order DB", "PostgreSQL", "Orders")
}
Rel(customer, webApp, "Uses", "HTTPS")
Rel(webApp, api, "Places order", "JSON/HTTPS")
Rel(api, db, "Reads and writes", "JDBC")
Rel(api, payment, "Authorizes payment", "REST/HTTPS")
SHOW_LEGEND()
@enduml
```

## Sequence diagram

For one scenario with timing, errors, or async replies. Show the failure branch.

```mermaid
sequenceDiagram
  title Checkout with payment failure
  autonumber
  actor C as Customer
  participant W as Web App
  participant A as Order API
  participant P as Payment Provider
  C->>W: Confirm cart
  W->>A: POST /orders (JSON/HTTPS, Idempotency-Key)
  A->>P: Authorize amount (REST/HTTPS, timeout 2 s)
  alt authorized
    P-->>A: 200 approved
    A-->>W: 201 Created
  else declined or timeout
    P-->>A: 402 declined / timeout
    A-->>W: 409 payment failed
  end
  Note over A,P: Retry at most 2 times with backoff, same key
```

## State machine

For entities with a lifecycle. Every transition names its event and guard.

```mermaid
---
title: Order lifecycle
---
stateDiagram-v2
  [*] --> Draft
  Draft --> Placed: place [cart not empty]
  Placed --> Paid: paymentAuthorized
  Placed --> Cancelled: paymentDeclined / timeout 15 min
  Paid --> Shipped: shipmentDispatched
  Shipped --> Delivered: deliveryConfirmed
  Paid --> Refunded: refundIssued
  Delivered --> [*]
  Cancelled --> [*]
  Refunded --> [*]
```

## ER diagram

For the data model of one bounded context. Show keys and cardinality, not every column.

```mermaid
---
title: "ER: ordering context"
---
erDiagram
  CUSTOMER ||--o{ ORDER : places
  ORDER ||--|{ ORDER_LINE : contains
  PRODUCT ||--o{ ORDER_LINE : "appears in"
  CUSTOMER {
    uuid id PK
    string email "personal data"
  }
  ORDER {
    uuid id PK
    uuid customer_id FK
    string status
    timestamp placed_at
  }
```

## Data-flow diagram for threat modeling

Elements: external entity (rectangle), process (rounded), data store (cylinder), data flow (arrow with data and protocol), trust boundary (dashed subgraph). Number every flow; the STRIDE table cites the number.

```mermaid
---
title: "DFD: checkout. Legend: rectangle = external entity, rounded = process, cylinder = data store, dashed box = trust boundary"
---
flowchart LR
  payment[Payment Provider]
  subgraph internet["Trust boundary: Internet"]
    customer[Customer browser]
  end
  subgraph dmz["Trust boundary: DMZ"]
    gw(API Gateway)
  end
  subgraph internal["Trust boundary: Internal network"]
    api(Order API)
    db[(Order DB)]
  end
  customer -->|"1. Card token, cart (HTTPS)"| gw
  gw -->|"2. Order request + JWT (mTLS)"| api
  api -->|"3. Order row (TLS/JDBC)"| db
  api -->|"4. Amount, card token (HTTPS)"| payment
  style internet stroke-dasharray: 5 5
  style dmz stroke-dasharray: 5 5
  style internal stroke-dasharray: 5 5
```

Rules: every flow that crosses a boundary gets a STRIDE row. Mark stores that hold personal or payment data. Hand the DFD to the security engineer with the threat table.

## Event-storming board

Big-picture and design-level boards use fixed sticky colors. Keep the colors; they are the legend.

| Sticky | Color | Example |
| --- | --- | --- |
| Domain event (past tense) | Orange | Order Placed |
| Command | Blue | Place Order |
| Actor | Small yellow | Customer |
| Aggregate | Large yellow | Order |
| Policy ("whenever ... then ...") | Lilac | Whenever Payment Authorized, then Confirm Order |
| Read model | Green | Order Summary |
| External system | Pink | Payment Provider |
| Hotspot (question, conflict) | Red or magenta | Who cancels unpaid orders? |

In the repository, record the board as a Mermaid flowchart left to right:

```mermaid
---
title: "Event storming: checkout"
---
flowchart LR
  actor[Customer]:::actor --> cmd[Place Order]:::command --> agg[Order]:::aggregate --> evt[Order Placed]:::event
  evt --> pol[Whenever Order Placed, then Authorize Payment]:::policy --> ext[Payment Provider]:::external
  evt --> rm[Order Summary]:::readmodel
  classDef event fill:#ff9f1c,color:#000
  classDef command fill:#4ea8de,color:#000
  classDef actor fill:#ffe66d,color:#000
  classDef aggregate fill:#fcd34d,color:#000
  classDef policy fill:#c8a2c8,color:#000
  classDef readmodel fill:#90ee90,color:#000
  classDef external fill:#ffb6c1,color:#000
```

Use Miro for the live workshop; commit the result as Mermaid plus a link.

## Deployment diagram

Show per environment: nodes (region, zone, cluster, VM, managed service), container instances with replica count, network zones, and the protocol on each link. Mark what is managed by a provider. Use C4 deployment (above) or Structurizr `deploymentEnvironment`. One diagram per environment that differs; state "staging equals production minus multi-AZ" in text instead of a near-duplicate diagram.

## Connector details

- Lucid: build the specification from the model, not from a picture. One shape per element with name, type, and technology text; one line per relationship with the intent and protocol label; group shapes by boundary. Read `lucid_create_diagram_from_specification`'s input schema for the exact JSON. For sequences, pass participants and ordered messages to `lucid_create_sequence_diagram`. For a pixel-exact copy, render SVG with `mmdc` and send it to `lucid_convert_svg_to_diagram`. Use `search` first to avoid duplicates and `fetch` after to verify.
- draw.io: send the `.mmd` text as Mermaid when layout does not matter. Send draw.io XML when the user needs exact positions. Send CSV for large regular sets (for example 30 services from an inventory). The editor opens for the user; nothing is shared until they save or share. If the user keeps a `.drawio` file, commit it next to the `.mmd` and state which one is the source.
- Miro: `diagram_create` for the board, on the board the user names. `doc_create` for the legend, the decision summary, and hotspots. Return the board link.
- tldraw: sketches only. Transcribe the agreed result into Mermaid before any decision cites it.
- Mermaid Chart: send the file text unchanged so the rendering matches `mmdc`. Keep the same file name as the title.

## Local rendering

```bash
npx -p @mermaid-js/mermaid-cli mmdc -i diagrams/container.mmd -o diagrams/container.svg
npx -p @mermaid-js/mermaid-cli mmdc -i diagrams/container.mmd -o diagrams/container.png -b white
docker run -it --rm -p 8080:8080 -v "$PWD/architecture/<slug>/diagrams:/usr/local/structurizr" structurizr/lite
structurizr-cli export -workspace diagrams/workspace.dsl -format mermaid
```

Commit sources. Commit rendered images only when the repository already does or the documentation build needs them.
