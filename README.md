# DISTANCE

**English** | [Русский](README.ru.md)

**Keep your distance:** every piece of code knows as little as possible about the others. Then the code is cheap to understand and safe to change.

| | Principle | Essence | Rules |
|---|---|---|---|
| [**D**](#d---deep) | Deep | A module hides its knowledge behind a public API simpler than the internals | [D1](#d1-the-public-api-is-simpler-than-the-internals) [D2](#d2-fewer-special-cases) [D3](#d3-a-narrow-interface-for-each-caller) [D4](#d4-what-changes-together-lives-together) [D5](#d5-a-behavior-is-chosen-by-an-enum-not-a-bool) |
| [**I**](#i---inward) | Inward | Dependencies point inward, toward business logic, which owns its interfaces and transactions | [I1](#i1-business-logic-does-not-depend-on-infrastructure) [I2](#i2-no-cycles-between-packages) [I3](#i3-business-logic-owns-its-interfaces) [I4](#i4-the-use-case-owns-the-transaction) |
| [**S**](#s---single-owner) | Single owner | Knowledge, an invariant, state and a resource each have one owner | [S1](#s1-every-piece-of-knowledge-has-one-owner) [S2](#s2-only-the-owner-changes-an-invariant) [S3](#s3-less-mutable-state) [S4](#s4-every-resource-has-one-owner-that-releases-it) [S5](#s5-an-invariant-across-objects-has-one-root) |
| [**T**](#t---translate-at-the-boundary) | Translate at the boundary | Foreign data and errors are checked and translated into our own once, at the system boundary | [T1](#t1-foreign-data-is-checked-at-the-boundary-and-parsed-into-our-own-type) [T2](#t2-foreign-errors-are-translated-into-ours-in-the-adapter) |
| [**A**](#a---always-handle-errors) | Always handle errors | An error is handled or passed up, but never lost | [A1](#a1-an-error-is-handled-or-passed-up) [A2](#a2-a-bug-is-not-caught) [A3](#a3-an-error-carries-its-facts-as-data) |
| [**N**](#n---needed-now) | Needed now | Only what is needed now | [N1](#n1-only-what-is-needed-now) [N2](#n2-an-interface-only-where-a-second-implementation-is-real) |
| [**C**](#c---contract) | Contract | The contract is written down and every implementation fulfills it | [C1](#c1-the-contract-is-written-in-the-public-api) [C2](#c2-every-implementation-fulfills-the-whole-contract) |
| [**E**](#e---evident) | Evident | The code reads without surprises | [E1](#e1-a-name-says-what-it-is-and-why) [E2](#e2-a-comment-explains-only-why) |

Code is complex when a change has to be made in many places, when a lot must be kept in mind to make it, or when it is unclear what else it will break. Every rule lowers one of these three, and applies where that cost is real.

**What the rules are about.** The rules are about the design of code and its architecture: where the boundaries of modules go, what their public API is, which way dependencies run and who owns knowledge, state and errors. They are not about failures, process, tests and style: these have guides of their own (see [What is not here and why](#what-is-not-here-and-why)).

**How to read the rules.** The first paragraph of each rule is its full statement, the same as in [AGENTS.md](AGENTS.md), the short version for AI agents; the rest explains and shows it. Each rule names its condition: where the condition does not hold, the rule is silent, and that is not an exception. Words after "such as" are examples, not the whole list: a case is judged by the definition beside them, not by whether it is on the list.

**Always and by default.** A1, S4 and the check of foreign data where it enters (T1) hold always, whatever the codebase does: breaking them loses an error, data or money. Every other rule is a default and gives way in two cases: the codebase already does it another way in several places, or following the rule in a particular place adds more than it removes. The one who skips a rule names it and what it would add.

> **Example of a silent rule:** a reference-data module that only reads and writes table rows gains nothing from an adapter and a separate layer (I1).

**Follow the codebase.** One task is solved one way across the system: a new thing follows its closest sibling, such as in naming, defaults, placement and errors.

```python
# Bad: three adapters - three ways to say "not found"
class PostgresCustomers:
    def fetch_customer(self, customer_id: str) -> Customer: ...  # raises KeyError

class PostgresShipments:
    def load(self, shipment_id: str) -> Shipment | bool: ...  # False if there is no shipment

class PostgresOrders:
    def get(self, order_id: str) -> Order | None: ...
```

```python
# Good
class PostgresCustomers:
    def get(self, customer_id: str) -> Customer | None: ...

class PostgresShipments:
    def get(self, shipment_id: str) -> Shipment | None: ...

class PostgresOrders:
    def get(self, order_id: str) -> Order | None: ...
```

If the established way breaks another rule, new code still follows it, existing code stays as it is, and the discrepancy is named explicitly: changing the architecture is decided by the team, not by the author of a single change. The exceptions are the rules that hold always: new code passes errors up, checks foreign input and releases what it acquired, whatever the project's convention is.

```python
# In the project all adapters raise an exception on "not found"
class PostgresCustomers:
    def get(self, customer_id: str) -> Customer: ...  # raises CustomerNotFound

# Bad: by D2 None is more convenient, but now the project has two ways to say "not found"
class PostgresShipments:
    def get(self, shipment_id: str) -> Shipment | None: ...
```

```python
# Good: the established way; the disagreement is voiced to the team, not in the code
class PostgresShipments:
    def get(self, shipment_id: str) -> Shipment: ...  # raises ShipmentNotFound
```

**When rules pull apart.** First comes the question whether the thing has to exist at all (N1): the other rules shape only what the task needs. Then the earlier group wins: T and A, then C and S, then I, D and E.

The rules are written for applications with business logic and input/output: services, backends, command-line tools. In a library, a script or a user interface the same ideas hold, but handlers, adapters and use cases may be absent: there a rule covers only the parts that exist.

The document includes only rules that are independently written down in the guidelines of several ecosystems and do not contradict published research. The grounds for each rule are collected in the section [What the rules rest on](#what-the-rules-rest-on).

A tool can hold a part of the rules: I2 a checker of the dependencies between packages, a part of T1 and S3 a strict type checker. The rest is held by review.

---

## Glossary

| Term | Meaning | Example |
|---|---|---|
| **Interface** | A type that describes only methods, without code. Classes implement it | `Orders` with methods `get` and `save` |
| **Implementation** | A class that implements an interface | `PostgresOrders`, `InMemoryOrders` implement `Orders` |
| **Public API** | What a function, class or module offers to the calling code: public methods, their parameters and behavior. Any code has one, even without an interface | the public API of `HttpAcquirer` is one method, `charge` |
| **Internals** | The code behind the public API that the caller does not need to know | the SQL inside `PostgresOrders.save` |
| **Contract** | The promises of a public API: what it accepts, what it guarantees, which errors it raises | "charges the full amount or nothing" |
| **Caller** | Code that calls a function or class | `OrderPayment` is the caller of `PostgresOrders` |
| **Business logic** | The rules of the domain. Made of entities and use cases | discounts, order statuses, delivery times |
| **Entity** | A domain object with an identity and invariants. It checks its own rules | `Order`, `Cart` |
| **Use case** (application service) | The business logic of one user action: sets the order of steps and connects entities with adapters | `OrderPayment`, `Shopping` |
| **Infrastructure** | Everything the code talks to outside its own memory. Makes no business decisions | Postgres, Redis, external APIs, queues, files, mail, clock |
| **External API** | Someone else's service that our code calls | payment acquirer, courier service |
| **Adapter** | A class through which our code works with an external system. Only adapters know how that system works. An adapter translates our objects into its format, and its responses and errors into ours. Makes no business decisions | `PostgresOrders`, `RedisCarts`, `HttpAcquirer` |
| **Handler** | Code through which the outside world reaches us: an HTTP endpoint, a CLI command, a queue consumer. Parses the input, calls business logic, returns the response | `POST /orders/{id}/pay` |
| **System boundary** | Handlers and adapters together: every place where our code meets the outside world | |
| **Dependency injection** | A class receives its adapters when it is created, instead of creating them | `OrderPayment(orders, acquirer)` |
| **Entry point** (`main`) | The place where the program starts: the only one where configuration is read and adapters are created and passed to business logic | `main.py` |
| **Domain type** | A type owned by business logic: an entity, a value object, our exception. Does not depend on infrastructure | `Order`, `Receipt`, `PaymentDeclined` |
| **Value object** | An immutable data type that validates itself on creation | `PostalCode`, `Money` |
| **Invariant** | A condition an object always maintains | "only a paid order is shipped" |
| **Fake** | A simple working implementation for tests. Not to be confused with a mock, which only checks calls | `InMemoryOrders` |
| **Composition** | A class holds another object and calls it, instead of inheriting from it | `OrderLines` holds a list |

### How to read the examples

The principles do not depend on the language. The examples are written in Python only as a notation: classes, methods, `if`, `for`, `raise`, `return`. Features that other languages lack are not used.

| In the examples | Meaning |
|---|---|
| `class Orders(Interface)` | an interface: only methods, without code |
| `class CashOnDelivery(PaymentMethod)` | the class implements the interface |
| `Order \| None` | the value may be absent |
| `self._status` | a private field |
| `raise SomeError(...)` | raise an exception; in a language without exceptions - return an error |
| `try: ... finally: ...` | the `finally` part runs on every path, an error included; in Go it is `defer`, in Rust and C++ a destructor |
| `# ...` above a method | the method's documentation |
| `...` | code omitted |

A short example shows only what relates to the rule: constructors, handlers and the rest of the code are omitted. How everything fits together is shown in the [full example](#full-example-paying-for-an-order). An example stands right after the statement it illustrates. An example marked "Bad: too much" shows a rule applied where its condition does not hold.

The shop types (`Order`, `Cart`, `Money` with methods `rub`, `plus`, `minus_percent`, `is_at_least` and others) are assumed to be defined already. In a language without inheritance the part of C2 about subclasses is not needed.

Instead of specific libraries and frameworks, the examples use placeholder types. Every language has them under its own names:

| Placeholder type | What it does |
|---|---|
| `HttpRequest`, `HttpResponse` | an incoming request and response. `request.path_param(name)` is a path parameter, `request.json_string(name)` is a string field of the body or `None`. `HttpResponse(status, body)` |
| `HttpClient` | outgoing HTTP requests; `HttpClient(base_url, timeout_seconds)` waits for an answer at most `timeout_seconds`. `post(path, body, headers)` returns an `HttpResult` with fields `status` and `body` (parsed JSON or `None`). A network failure or timeout -> `NetworkError` |
| `Database` | a Postgres client. `fetch_one(sql, params)` returns a row as a "column -> value" dictionary or `None`, `execute(sql, params)` runs a statement |
| `RedisClient` | a Redis client. `hgetall(key)` reads a whole hash, `hset(key, field, value)` writes one field |
| `Router` | any HTTP server or framework |
| `Mock`, `expect_error` | a mock from any mocking library; a check that a function raises the expected exception |
| `copy_of(x)` | an independent copy of an object |
| `env(name)`, `today()` | an environment variable; the current date |
| `open_file(path)` | opens a file for writing: `write(text)`, `close()` |

---

## D - Deep

### D1. The public API is simpler than the internals

Extract a function, class or module when it hides something and its public API is simpler than the code it replaces. Length alone is no reason to split, and neither is a wrapper that only passes the call on. Everything is private unless code outside needs it.

A function, class or module takes the complexity on itself: the caller makes one simple call, and the internals do all the work.

```python
# Bad: the caller knows the acquirer's protocol and the order of steps
intent_id = acquirer.create_intent(order.total())
acquirer.attach_card(intent_id, card_token)
acquirer.confirm(intent_id)
payment_id = acquirer.capture(intent_id)
```

```python
# Good: one call, the steps are hidden inside
class HttpAcquirer:
    # Charges the full amount or nothing.
    # A repeated call with the same idempotency_key does not charge again.
    # Bank refusal -> PaymentDeclined. Network or service failure -> PaymentUnavailable.
    def charge(self, amount: Money, card_token: str, idempotency_key: str) -> Receipt: ...

receipt = acquirer.charge(order.total(), card_token, idempotency_key=order.id())
```

Length alone is no reason to split code.

```python
# Bad: to understand one rule you read three functions
def price(order: Order) -> Money:
    if is_big(order):
        return with_discount(order)
    return order.total()

def is_big(order: Order) -> bool:
    return order.total().is_at_least(Money.rub(10000))

def with_discount(order: Order) -> Money:
    return order.total().minus_percent(10)
```

```python
# Good: the whole rule is in one place
def price_after_volume_discount(order: Order) -> Money:
    if order.total().is_at_least(BIG_ORDER_FROM):
        return order.total().minus_percent(BIG_ORDER_DISCOUNT_PERCENT)
    return order.total()
```

A wrapper that hides nothing is no reason either: the caller learns one more name and gets no less code.

```python
# Bad: OrderService only passes the call on
class OrderService:
    def get(self, order_id: str) -> Order | None:
        return self._orders.get(order_id)

order = order_service.get(order_id)
```

```python
# Good: the caller uses Orders directly
order = orders.get(order_id)
```

What the caller does not need stays private: whatever is public, someone starts to call, and then it can no longer be changed freely.

```python
# Bad: the merging of lines is public, the report calls it, and now its behavior is a promise
class OrderLines:
    def add(self, line: OrderLine) -> None: ...
    def merge_same_sku(self) -> None: ...
```

```python
# Good: only add is public, merging is a detail of add
class OrderLines:
    def add(self, line: OrderLine) -> None: ...
    def _merge_same_sku(self) -> None: ...
```

### D2. Fewer special cases

Shape the contract so the caller has nothing to handle separately: when the goal of the call is already reached, that is success. A situation the caller must react to, such as a refusal or a shortage, still reaches the caller (A1).

```python
# Bad: removing twice (a double click in the browser) is an error everyone has to catch
class Cart:
    def remove(self, sku: str) -> None:
        if sku not in self._items:
            raise ProductNotInCart(sku)
        self._items.remove(sku)
```

```python
# Good: nothing to catch
class Cart:
    # After the call the cart has no sku, whether it was there or not.
    def remove(self, sku: str) -> None:
        if sku in self._items:
            self._items.remove(sku)
```

Do not hide situations the caller must react to (bank refusal, out of stock).

```python
# Bad: too much - the bank refused, but pay returned as on success: an unpaid order will go to packing
def pay(self, order: Order, card_token: str) -> None:
    try:
        receipt = self._acquirer.charge(order.total(), card_token, order.id())
    except PaymentDeclined:
        return
    order.mark_paid(receipt)
```

```python
# Good: the bank refusal reaches the caller
def pay(self, order: Order, card_token: str) -> None:
    receipt = self._acquirer.charge(order.total(), card_token, order.id())
    order.mark_paid(receipt)
```

### D3. A narrow interface for each caller

When several callers share an interface, each depends only on the operations it uses. With one caller, or with no interface yet (N2), there is nothing to narrow.

```python
# Bad: the report needs one method but depends on five
class OrderStore(Interface):
    def get(self, order_id: str) -> Order | None: ...
    def save(self, order: Order) -> None: ...
    def delete(self, order_id: str) -> None: ...
    def paid_between(self, start: date, end: date) -> list[Order]: ...
    def lock_for_update(self, order_id: str) -> None: ...

def revenue(store: OrderStore, start: date, end: date) -> Money: ...
```

```python
# Good
class PaidOrders(Interface):
    def paid_between(self, start: date, end: date) -> list[Order]: ...

def revenue(orders: PaidOrders, start: date, end: date) -> Money: ...
```

If there is only one caller, do not split the interface.

> **Example:** while a single use case uses `Orders`, `get` and `save` stay in one interface.

### D4. What changes together lives together

Code that changes for one reason lives in one module, and code that changes for different reasons lives apart. Cut a module around the knowledge it hides, such as an area of the domain or an external system, not around the kind of code, such as all the interfaces, all the models or all the helpers.

A change of one business rule should touch one module. When the modules are cut by the kind of code, every rule is spread over all of them.

```
# Bad: to change the delivery tariff you edit three packages, and each holds a piece of every feature
shop/
  models/      order.py, cart.py, tariff.py
  services/    order_service.py, tariff_service.py
  utils/       tariff_rounding.py
```

```
# Good: the tariff is one package; the rest of the code knows only its public API
shop/
  shipping/    tariff.py
  orders/      order.py, payment.py, postgres.py
  cart/        cart.py
```

An adapter is cut by knowledge too: it hides one external system (I1). So the separation of business logic and adapters in the [full example](#full-example-paying-for-an-order) follows this rule, and it lives inside the package of its area.

### D5. A behavior is chosen by an enum, not a bool

A parameter that chooses between behaviors is an enum with names from the domain, not a bool. A bool stays where the value is a setting that truly has two states, such as on and off.

At the place of the call `True` says nothing, and a third behavior does not fit into a bool.

```python
# Bad: what does True mean at the call, and where does a third way of delivery go?
def deliver(parcel: Parcel, to_pickup_point: bool) -> str: ...

deliver(parcel, True)
```

```python
# Good
class DeliveryMethod(Enum):
    COURIER = "courier"
    PICKUP_POINT = "pickup_point"

def deliver(parcel: Parcel, method: DeliveryMethod) -> str: ...

deliver(parcel, DeliveryMethod.PICKUP_POINT)
```

```python
# Bad: too much - notifications are on or off, and there is no third state
class NotificationMode(Enum):
    ENABLED = "enabled"
    DISABLED = "disabled"

def set_notifications(customer_id: str, mode: NotificationMode) -> None: ...
```

---

## I - Inward

### I1. Business logic does not depend on infrastructure

An external system is anything the code talks to beyond its own memory, such as a database, the network, files, the clock, randomness, the environment, another process. Its details change often, and such a change should touch one place. So a business rule and a call to an external system live in different code: only an adapter knows the system, its API is named in business terms, it is given to the code that uses it when that code is created, and it is created at the entry point. A single operation, such as the current time, is passed as a value or a function. Code with no business rule to protect, which only moves data, calls the system directly.

The external systems together are the infrastructure. Each such system has its own way of talking: a query language, a protocol, a data format, a library, error codes. Only the adapter knows that way.

The adapter is not there so you can switch to another external system: that happens rarely. It is there because the system's details change all the time (schema, queries, keys, library, format, error codes), and such changes must touch only the adapter.

The adapter's public API is expressed in business terms: what to do and with which object, not how the external system does it. Business logic calls the adapter and does not know which system is behind it or how to talk to it.

**Examples of an adapter API in business terms:**
- `orders.save(order)` instead of an SQL query;
- `carts.get(customer_id)` instead of Redis commands;
- `shipping.ship(parcel)` instead of an HTTP call;
- `events.publish(order_paid)` instead of writing bytes to a queue;
- a `now()` function passed as a parameter instead of reading the system clock inside a rule.

The adapter is given to business logic when that is created (dependency injection), and is itself created at the entry point.

```python
# Bad: the "no more than 20 items" rule is mixed with Redis keys and commands
def add_to_cart(redis: RedisClient, customer_id: str, sku: str, quantity: int) -> None:
    key = "cart:" + customer_id
    items = redis.hgetall(key)
    if len(items) >= 20 and sku not in items:
        raise CartFull(customer_id)
    redis.hset(key, sku, int(items.get(sku, 0)) + quantity)
```

```python
# Good: the rule lives in Cart, only the adapter knows Redis
class Shopping:
    def __init__(self, carts: RedisCarts) -> None:
        self._carts = carts

    def add_to_cart(self, customer_id: str, sku: str, quantity: int) -> None:
        cart = self._carts.get(customer_id)
        cart.add(sku, quantity)  # raises CartFull if there are already 20 items
        self._carts.save(cart)

class RedisCarts:  # adapter: Redis keys, commands and format are only here
    def get(self, customer_id: str) -> Cart: ...
    def save(self, cart: Cart) -> None: ...

# main.py
shopping = Shopping(RedisCarts(RedisClient(env("REDIS_URL"))))
```

Infrastructure with a single operation is passed as a value or a function, without a class and an interface.

```python
# Bad: too much - an interface, a class and wiring for the sake of one operation
class Clock(Interface):
    def today(self) -> date: ...

class SystemClock(Clock):
    def today(self) -> date:
        return today()

class Coupons:
    def __init__(self, clock: Clock) -> None:
        self._clock = clock

    def is_expired(self, coupon: Coupon) -> bool:
        return coupon.valid_until() < self._clock.today()
```

```python
# Good: the current date comes in as a value; the handler reads the clock
def is_expired(coupon: Coupon, on: date) -> bool:
    return coupon.valid_until() < on
```

The rule applies where there are business rules: the adapter protects them from the details of the external system. Code that only moves data between a request and storage and decides nothing needs no adapter and no separate layer.

> **Example:** an admin panel endpoint that shows the list of delivery cities reads the table right in the handler. When a rule appears ("a city with active deliveries cannot be deleted"), it is moved out.

### I2. No cycles between packages

Dependencies between packages run one way: imports form no cycle.

A cycle is broken in one of two ways: a package describes its public API in its own terms and stops knowing about its neighbor, or the interface is moved into the package that uses it.

```
# Bad
shop/
  orders/     # imports payments to charge money
  payments/   # imports orders to set the order status to "paid"
```

```
# Good
shop/
  orders/     # knows payments: calls charge(), changes its own status
  payments/   # knows nothing about orders: charge(amount, card, key) -> Receipt
  carts/
  http/       # handlers
  main.py     # entry point: creates adapters and wires the packages together
```

> **Example of the second way:** `orders` must notify the customer, and `notifications` needs the order data. The `OrderNotifier` interface is declared in `orders` and implemented in `notifications`, and `orders` no longer imports `notifications`.

### I3. Business logic owns its interfaces

An interface through which business logic uses an external system is declared next to the business logic that uses it and in its terms. The adapter implements it and depends on business logic, not the other way round.

Then business logic imports nothing from infrastructure, and a new adapter is written to the interface that is already there.

```python
# Bad: the interface lives with the adapter, and the use case imports the Postgres package
# postgres/orders.py
class OrderRows(Interface):
    def fetch_row(self, order_id: str) -> dict | None: ...

# orders/payment.py
from postgres.orders import OrderRows
```

```python
# Good: the use case declares what it needs; the adapter imports orders, not the other way round
# orders/payment.py
class Orders(Interface):
    def get(self, order_id: str) -> Order | None: ...
    def save(self, order: Order) -> None: ...

# orders/postgres.py
class PostgresOrders(Orders): ...
```

### I4. The use case owns the transaction

A transaction covers one business operation, so the use case that runs the operation begins and ends it. An entity knows nothing of transactions, and an adapter works inside the transaction it is given and does not commit it.

Only the use case knows which steps make up the operation: an adapter sees one step, an entity sees none.

```python
# Bad: each adapter commits on its own; if saving the order fails, the stock stays reserved
class PostgresStock:
    def reserve_all(self, lines: list[OrderLine]) -> None:
        self._db.execute("UPDATE stock SET reserved = reserved + $1 WHERE sku = $2", ...)
        self._db.commit()

class PostgresOrders:
    def save(self, order: Order) -> None:
        self._db.execute("INSERT INTO orders ...", ...)
        self._db.commit()
```

```python
# Good: the use case sets the boundary of the operation; the adapters work inside it
class Checkout:
    def place_order(self, cart: Cart) -> Order:
        transaction = self._transactions.begin()
        try:
            order = Order.from_cart(cart)
            self._stock.reserve_all(order.lines())
            self._orders.save(order)
            transaction.commit()
        finally:
            transaction.end()  # rolls back if commit was not reached
        return order
```

`self._transactions` is an adapter like any other: the use case gets it when it is created (I1) and does not know which database is behind it.

---

## S - Single owner

### S1. Every piece of knowledge has one owner

A decision is anything that could have been otherwise, such as a business rule, a format, a threshold, an algorithm, a choice of provider. Every decision is written in one place. Code that looks alike but changes for different reasons is two decisions and stays separate.

Such a decision is a piece of knowledge. Code is split by knowledge, not by execution steps; the one place is a function, class or module, and knowledge that changes together lives together.

```python
# Bad: "free from 5000" lives in two places
# orders/checkout.py
def shipping_cost(order_total: Money) -> Money:
    if order_total.is_at_least(Money.rub(5000)):
        return Money.rub(0)
    return Money.rub(300)

# http/cart_handler.py
free_shipping = cart.total().is_at_least(Money.rub(5000))
```

```python
# Good: the knowledge belongs to shipping/tariff.py
FREE_SHIPPING_FROM = Money.rub(5000)

def ships_free(order_total: Money) -> bool:
    return order_total.is_at_least(FREE_SHIPPING_FROM)

def shipping_cost(order_total: Money) -> Money:
    if ships_free(order_total):
        return Money.rub(0)
    return Money.rub(300)

# http/cart_handler.py
free_shipping = ships_free(cart.total())
```

Similar code that changes for different reasons is two pieces of knowledge, and it is not merged.

```python
# Bad: two decisions are glued together because the numbers happen to match today
MAX_ITEMS = 20  # both items in a cart and rows on a report page
```

```python
# Good: the cart limit is changed by the business, the page size by the report design
MAX_CART_ITEMS = 20
REPORT_PAGE_SIZE = 20
```

### S2. Only the owner changes an invariant

An invariant is a condition that state must always meet. State with an invariant is changed only by its owner's method, and the owner checks the transition; a change that fails leaves the state as it was. Data with no invariant needs no such guard.

Such state is closed inside the owning object. The caller says what to do instead of deciding for the owner.

```python
# Bad: the status is written from outside, the transition rule is bypassed
order.status = OrderStatus.SHIPPED  # this way an unpaid order can be "shipped"
orders.save(order)
```

```python
# Good: Order itself checks the transition
class Order:
    def ship(self, tracking_number: str) -> None:
        if self._status != OrderStatus.PAID:
            raise OrderCannotBeShipped(self._id)
        self._status = OrderStatus.SHIPPED
        self._tracking_number = tracking_number

order.ship(tracking_number)
orders.save(order)
```

> **Example:** `Order.ship` checks the status before it changes any field, so a refused shipment leaves the order as it was. `Receipt` has no condition that ties its fields together, so it has no guarding methods.

### S3. Less mutable state

Everything a result depends on arrives as a parameter or is given when the object is created; nothing is read from state that any code can change. Data that has no reason to change is immutable.

The less state a program has that can be changed, the fewer situations it can end up in. The clock, the random number generator and the environment variables are inputs of a result too.

```python
# Bad: any code changes the discount at any moment, and the call to price does not show it
current_discount_percent = 0

def price(order: Order) -> Money:
    return order.total().minus_percent(current_discount_percent)
```

```python
# Good: everything the result depends on is visible in the parameters
def price(order: Order, discount_percent: int) -> Money:
    return order.total().minus_percent(discount_percent)
```

### S4. Every resource has one owner that releases it

A resource is anything that must be given back, such as a connection, a file, a lock, a background task, a temporary directory. The code that acquires it releases it on every path, an error included. Code that receives a resource does not release it, unless the contract hands that duty over (C1).

```python
# Bad: an error in the middle of the export leaves the file open
def export(orders: list[Order], path: str) -> None:
    file = open_file(path)
    for order in orders:
        file.write(order_to_csv(order))
    file.close()
```

```python
# Good: the file is closed on every path, the error included
def export(orders: list[Order], path: str) -> None:
    file = open_file(path)
    try:
        for order in orders:
            file.write(order_to_csv(order))
    finally:
        file.close()
```

> **Example:** the entry point opens the connection to the database and closes it on shutdown; the adapters that use it never close it.

### S5. An invariant across objects has one root

An invariant that ties several objects together has one owner, the root of the aggregate. The other objects of the aggregate change only through the root's methods, the aggregate is loaded and saved as a whole, and code outside refers to it by its id, not by a link to its parts.

This is S2 for a group of objects: if a part can be changed past the root, the root can no longer keep the rule.

```python
# Bad: the limit "an order is at most 100 units" is bypassed through a line
line = order.lines()[0]
line.quantity = 500
orders.save(order)
```

```python
# Good: the line changes only through the order, and the order checks the limit
class Order:
    def change_quantity(self, sku: str, quantity: int) -> None:
        if self._units_without(sku) + quantity > MAX_UNITS_PER_ORDER:
            raise OrderTooLarge(self._id, MAX_UNITS_PER_ORDER)
        self._line(sku).quantity = quantity
```

```python
# Bad: the shipment holds the order itself and can change it past its own aggregate
class Shipment:
    def __init__(self, order: Order) -> None:
        self._order = order

# Good: another aggregate is referred to by its id
class Shipment:
    def __init__(self, order_id: str) -> None:
        self._order_id = order_id
```

---

## T - Translate at the boundary

### T1. Foreign data is checked at the boundary and parsed into our own type

Foreign data is anything that reaches the code from outside its own memory, such as a request, a table row, an API response, a settings file, a command-line argument. Check it once, where it enters. By default parse it there into your own type that guarantees validity; a value that needs no check stays as it is. Inside, trust what was checked and do not check again.

The check holds always: data that went inside unchecked breaks the code far from where it entered, and in the worst case it is an attack. Parsing into our own type is a default: in a codebase that keeps checked data in plain strings and dictionaries, the check still stays at the boundary.

The type is a value object. Incoming requests are parsed by the handler, infrastructure responses by the adapter. Business logic does not read foreign formats.

```python
# Bad: raw JSON goes into business logic, and every function validates it again
class Delivery:
    def set_address(self, order_id: str, payload: dict) -> None:
        if len(payload["zip"]) != 6:
            raise InvalidAddress(payload["zip"])
        ...

    def estimate_days(self, payload: dict) -> int:
        if len(payload["zip"]) != 6:
            raise InvalidAddress(payload["zip"])
        ...
```

```python
# Good: one check, in the value object; only it goes inside
class PostalCode:  # created means valid; does not change after creation
    def __init__(self, value: str) -> None:
        if len(value) != 6 or not value.isdigit():
            raise InvalidAddress("a postal code must be 6 digits: " + value)
        self.value = value

class Delivery:
    def set_address(self, order_id: str, postal_code: PostalCode) -> None: ...
    def estimate_days(self, postal_code: PostalCode) -> int: ...

# handler: builds a PostalCode from the request, answers 422 on InvalidAddress
delivery.set_address(order_id, PostalCode(zip_from_request))
```

> **Example:** a settings file and a command-line argument are foreign data too: the entry point parses them once into a `Settings` object, and nothing inside reads the raw file or the environment.

```python
# Bad: too much - PostalCode already guarantees six digits, and the check is repeated inside
class Delivery:
    def estimate_days(self, postal_code: PostalCode) -> int:
        if len(postal_code.value) != 6:
            raise InvalidAddress(postal_code.value)
        ...
```

### T2. Foreign errors are translated into ours in the adapter

Where you call an external system, translate its error the caller can react to, such as a refusal or an outage, into your own error. Its other errors stay as they are (A2): an answer that shows your own bug is not an outage. In the other direction, your own errors become a reply to the client only in the code that takes the client's request.

The place of the call is the adapter, and it translates once: business logic sees only our exception. The code that takes the client's request is the handler: only it turns business logic errors into an HTTP status, an exit code or a message.

```python
# Bad: a foreign response and a foreign error escape from the adapter into business logic
class Fulfillment:
    def ship(self, order: Order) -> None:
        try:
            result = self._shipping.ship(order.parcel())  # returns an HttpResult
        except NetworkError:
            order.postpone_shipping()
            return
        if result.status != 201:
            order.postpone_shipping()
            return
        order.ship(result.body["tracking"])
```

```python
# Good: the adapter returns the tracking number or raises its own exception
class CourierApiShipping:
    # Hands the parcel to the courier, returns the tracking number.
    # Network failure or courier outage -> ShippingUnavailable.
    def ship(self, parcel: Parcel) -> str:
        try:
            result = self._http.post("/v2/shipments", parcel_to_json(parcel), headers={})
        except NetworkError as error:
            raise ShippingUnavailable(error)
        if result.status >= 500:
            raise ShippingUnavailable(result.status)
        if result.status != 201 or result.body is None or "tracking" not in result.body:
            # Our request is wrong or the courier changed its API: a bug, not an outage (A2).
            raise CourierProtocolError(result.status)
        return result.body["tracking"]

class Fulfillment:
    def ship(self, order: Order) -> None:
        try:
            order.ship(self._shipping.ship(order.parcel()))
        except ShippingUnavailable:
            order.postpone_shipping()
```

---

## A - Always handle errors

### A1. An error is handled or passed up

Handle only the error you expect and know what to do with. Pass every other error up; never drop one.

Code either does something meaningful with an error or hands it to the caller. There are no empty handlers, and handling "everything" also hides the errors the author did not think of.

```python
# Bad: the error is swallowed, the receipt is not sent, and there is no trace anywhere
try:
    mailer.send_receipt(order)
except Exception:
    pass
```

```python
# Good: we expect one known error and do something with it, the rest goes up
try:
    mailer.send_receipt(order)
except MailUnavailable:
    outbox.retry_later(order.id())
```

### A2. A bug is not caught

A bug, and a failure nobody can react to, are not turned into an ordinary result: they fall through to the single top-level handler, which reports them. Where there is no caller, as in a background task or a queue consumer, that code is the top-level handler and reports the error itself.

A bug is, for example, a broken contract or an impossible state; a failure nobody can react to is, for example, a database that is down. The top-level handler writes them to the log, and in a service it answers 500. This way a bug is visible at once and where it arose, not later in wrong data.

```python
# Bad: the bug is hidden, the customer sees a zero total
def total(order: Order) -> Money:
    try:
        return sum_lines(order.lines())
    except Exception:
        return Money.rub(0)
```

```python
# Good: if sum_lines has a bug, the request fails and the log has the cause
def total(order: Order) -> Money:
    return sum_lines(order.lines())
```

A background task or a queue consumer writes the error to the log and goes on: an error that is not passed up is reported, never lost.

One call can meet all three kinds of errors: an expected one (A1), one translated by the adapter (T2) and one that is not caught (A2).

```python
def ship(self, order: Order) -> None:
    try:
        tracking = self._shipping.ship(order.parcel())
    except ShippingUnavailable:  # expected, and we know what to do (A1); the adapter made it ours (T2)
        order.postpone_shipping()
        return
    order.ship(tracking)  # a bug or a database that is down is not caught here and goes up (A2)
```

### A3. An error carries its facts as data

An error class whose message follows one template takes its facts as fields and builds the message from them, so a caller reads the fields, not the text. An error with no facts needs no fields.

The facts stay with the error wherever it travels.

```python
# Bad: the facts exist only in the text; to offer what is left, the caller parses the message
raise OutOfStock(f"only {left} of {sku} left, {wanted} asked")
```

```python
# Good: the facts are fields, the message is built from them
class OutOfStock(Exception):
    def __init__(self, sku: str, wanted: int, left: int) -> None:
        self.sku = sku
        self.wanted = wanted
        self.left = left

    def message(self) -> str:
        return f"only {self.left} of {self.sku} left, {self.wanted} asked"

raise OutOfStock(sku, wanted=quantity, left=stock.left(sku))
```

> **Example:** `PaymentDeclined` carries no facts, so it has no fields.

---

## N - Needed now

### N1. Only what is needed now

Write only what the task requires; what the always-rules demand is part of the task. Think ahead only where a later change is expensive because others already depend on it, such as data already stored or an API others already call.

Features, parameters, settings and extension points the current task does not require are not added. "Might come in handy" is not a reason.

```python
# Bad: flexibility "for the future"
class CourierApiShipping:
    def ship(self, parcel: Parcel, priority: int = 0, split_by_warehouse: bool = False,
             callback_url: str | None = None) -> str: ...
```

```python
# Good
class CourierApiShipping:
    def ship(self, parcel: Parcel) -> str: ...
```

Generalize the shape of the public API, not the set of features.

> **Example:** `ship(parcel)` fits any shipment, while `ship_vip_order(order)` has to be repeated for every new case.

Thinking ahead pays where a later change is expensive, for example in the format of stored data and in our API for external consumers.

> **Example:** an amount is stored together with its currency from the start: adding a currency to millions of rows already written is expensive, while renaming a method is cheap.

### N2. An interface only where a second implementation is real

Introduce an interface when there are two implementations now; a test fake counts (C2). While there is one, depend on the class: extracting the interface later is a mechanical change.

There are two implementations now in cases such as:
- a fake for tests;
- a second provider or a second database;
- several variants of behavior already now, for example payment methods;
- a replacement that has already been decided.

"Might come in handy" is not a reason. Extracting the interface later is mechanical because the caller already uses only the public API of the class. In practice the second implementation comes quickly: a use case is tested on a fake (C2), so its adapters get an interface with the first test. The incoming side needs no interface: a request from a user or an external client is taken by a handler, which calls business logic itself (T1).

```python
# Bad: an interface for the sake of a single implementation
class DiscountPolicy(Interface):
    def apply(self, order: Order, customer: Customer) -> Money: ...

class DefaultDiscountPolicy(DiscountPolicy):  # there is no other one and none is planned
    def apply(self, order: Order, customer: Customer) -> Money: ...
```

```python
# Good: a plain function, called directly
def price_after_loyalty_discount(order: Order, customer: Customer) -> Money: ...
```

```python
# Good: PostgresOrders got a fake for tests - the interface was extracted
class Orders(Interface):
    def get(self, order_id: str) -> Order | None: ...
    def save(self, order: Order) -> None: ...

class PostgresOrders(Orders): ...
class InMemoryOrders(Orders): ...
```

---

## C - Contract

### C1. The contract is written in the public API

In the documentation of a public method, write what a caller must know and cannot read from the name and types, such as a special case, a unit, an error, an order of calls, a duty to release a resource. When the name and types say it all, write nothing.

```python
# Bad: what happens when stock runs short and how to release a reservation is unknown
def reserve(self, sku: str, quantity: int) -> bool: ...
```

```python
# Good
# Reserves quantity units of sku for an order.
# If there is not enough free stock, returns False and changes nothing.
# The reservation is released by release() or turned into a write-off by ship().
def reserve(self, sku: str, quantity: int) -> bool: ...
```

```python
# Bad: too much - the comment repeats the name and the types
# Returns the order by its id, or None if there is no such order.
def get(self, order_id: str) -> Order | None: ...
```

### C2. Every implementation fulfills the whole contract

Every implementation fulfills the whole contract: it asks no more of the caller, promises no less, and raises no error outside it. If it cannot, change the contract or split the interface. A use an implementation cannot serve is refused by its type or when it is created, not only in the docs. A subclass is an implementation too: inherit only from a class made for it, otherwise hold the object in a field. A fake and the real adapter pass the same contract test.

```python
# Bad: the implementation refuses a part of the contract
class CashOnDelivery(PaymentMethod):
    def refund(self, receipt: Receipt) -> None:
        raise NotSupported("cash cannot be refunded automatically")
```

```python
# Good: the contract honestly describes both outcomes
class PaymentMethod(Interface):
    # Returns the money right away (REFUNDED) or creates a task for an operator (OPERATOR_TASK_CREATED).
    def refund(self, receipt: Receipt) -> RefundResult: ...

class CashOnDelivery(PaymentMethod):
    def refund(self, receipt: Receipt) -> RefundResult:
        self._tasks.return_cash(receipt)
        return RefundResult.OPERATOR_TASK_CREATED
```

A use that an implementation cannot serve is refused by its type or when the object is created, not only in the documentation.

> **Example:** a lock shared by several processes takes a storage they share; given the memory of one process, it fails when it is created, not with two holders in production.

A subclass is an implementation too. Inherit from a class only when the subclass fully fulfills the parent's contract and the parent is designed for inheritance.

> **Example:** our own exceptions inherit from a common error class: that is what it exists for.

Otherwise, use someone else's behavior by holding the object in a field and calling it (composition).

```python
# Bad: a list subclass gets all of its methods, and they bypass the rule of add
class OrderLines(list):
    def add(self, line: OrderLine) -> None: ...  # merges lines with the same sku

lines.append(line)  # an inherited method: one item is now in two lines
```

```python
# Good: the list is hidden in a field, only add is available from outside
class OrderLines:
    def __init__(self) -> None:
        self._lines = []

    def add(self, line: OrderLine) -> None: ...  # merges lines with the same sku
```

A fake for tests is an implementation too (N2): the fake and the real adapter pass the same test of the interface's contract, otherwise the fake drifts away from the real one.

```python
def check_orders_contract(orders: Orders) -> None:
    assert orders.get("no-such-id") is None
    orders.save(new_order("o-1"))
    assert orders.get("o-1").status() == OrderStatus.NEW

def test_in_memory_orders_keep_the_contract() -> None:
    check_orders_contract(InMemoryOrders())

def test_postgres_orders_keep_the_contract() -> None:  # slow: needs a real database
    check_orders_contract(PostgresOrders(test_database()))
```

---

## E - Evident

### E1. A name says what it is and why

A name states the meaning in the domain, not the type or the internals. One concept has one word, taken from the standard of the domain where it has one. A quantity carries its unit. A number or string that stands for a decision gets a name; one that explains itself does not.

```python
# Bad
def calc(o: Order, c: Customer) -> Money:
    t = o.total()
    if c.lvl > 2:
        t = t.minus_percent(5)
    return t
```

```python
# Good
GOLD_LEVEL = 3
GOLD_DISCOUNT_PERCENT = 5

def price_after_loyalty_discount(order: Order, customer: Customer) -> Money:
    if customer.loyalty_level() >= GOLD_LEVEL:
        return order.total().minus_percent(GOLD_DISCOUNT_PERCENT)
    return order.total()
```

```python
# Bad: too much - the names say nothing the values do not
ZERO_RUB = Money.rub(0)
FIRST_LINE_INDEX = 0
```

The word for a concept is the same in the code, the documentation and the public API.

```python
# Bad: one person, three words; and is the hold in minutes or in seconds?
def orders_of_customer(customer_id: str) -> list[Order]: ...
def notify_client(client_id: str, text: str) -> None: ...
def hold(sku: str, timeout: int) -> None: ...
```

```python
# Good: one word everywhere; the unit is in the name
def orders_of_customer(customer_id: str) -> list[Order]: ...
def notify_customer(customer_id: str, text: str) -> None: ...
def hold(sku: str, hold_minutes: int) -> None: ...
```

### E2. A comment explains only "why"

A comment explains a reason the code cannot show. It does not retell the code.

```python
# Bad
# reservation is 30 minutes
RESERVATION_TTL_SECONDS = 30 * 60
```

```python
# Good
# The bank holds the card authorization for 30 minutes: keeping the item longer is pointless.
RESERVATION_TTL_SECONDS = 30 * 60
```

---

## Full example: paying for an order

A small but complete use case: `POST /orders/{order_id}/pay` with the body `{"card_token": "..."}`. The order is stored in Postgres, and the money is charged by an external acquirer API.

```
shop/
  payments/           # [I2] knows nothing about orders
    receipt.py        # Receipt and payment errors (domain types)
    http_acquirer.py  # HttpAcquirer (adapter)
  orders/             # [I2] knows payments, there is no reverse dependency
    order.py          # Order (entity) and its invariant
    payment.py        # OrderPayment (use case) and the interfaces it needs
    postgres.py       # PostgresOrders (adapter)
  http/
    pay_handler.py    # handler
  main.py             # entry point
tests/
  test_order_payment.py
```

### Request path

```
Legend
  (Name)    outside world: client, database, external API
  [Name]    system boundary: handler or adapter
  {Name}    business logic: use case
  <Name>    domain type: entity or value object
  !Name     our exception
  -N->      step N: a call
  <---      result of the step
  .....     what went wrong -> what is raised -> response to the client (chosen by the handler)

Foreign errors (HTTP 402, network failure) are written in words:
they never go past the adapter; !OurException is raised instead.

==============================================================================

(Client)                                                        outside world
   |  POST /orders/o-1/pay   {"card_token": "tok_123"}
   v
[PayOrderHandler]                                               handler
   |  JSON -> order_id = "o-1", card_token = "tok_123"
   |  no card_token ......................... -> 400
   v
{OrderPayment}.pay("o-1", "tok_123")                            use case
   |
   |-1-> [PostgresOrders].get("o-1")                            adapter
   |       --SELECT--> (Postgres)
   |<---- <Order o-1, 990 RUB, NEW>           table row -> Order
   |       no row -> None ................... !OrderNotFound -> 404
   |       already PAID ..................... the order as is -> 200
   |
   |-2-> <Order>.ensure_payable()                               entity
   |       status is not NEW ................ !OrderNotPayable -> 409
   |
   |-3-> [HttpAcquirer].charge(<990 RUB>, "tok_123", key="o-1") adapter
   |       --POST /v1/charges--> (Acquirer)
   |<---- <Receipt pay_77, 990 RUB>           response JSON -> Receipt
   |       HTTP 402 ......................... !PaymentDeclined -> 402
   |       network, timeout, 5xx ............ !PaymentUnavailable -> 503
   |       any other answer ................. !AcquirerProtocolError -> 500
   |
   |-4-> <Order>.mark_paid(<Receipt>)                           entity
   |       NEW -> PAID
   |
   |-5-> [PostgresOrders].save(<Order>)                         adapter
   |       --UPDATE--> (Postgres)
   |       Postgres failure ................. error as is -> 500
   v
[PayOrderHandler]                                               handler
   |  <Order> -> JSON
   v
(Client)  200 {"order_id": "o-1", "status": "paid"}             outside world
```

### Who depends on whom

An arrow means "imports". Domain types import nothing except each other; the database and HTTP clients (`Database`, `HttpClient`) are imported only by adapters and `main.py`. In Python and Go an adapter matches the interface without importing it; in Java, C# or Rust it names the interface explicitly, and that import also points inward.

```
[PayOrderHandler] -------> {OrderPayment} -------> <Order>, <Receipt>
 http/pay_handler           orders/payment          orders/order, payments/receipt
                                  ^                        ^
                                  | implement the          |
                                  | Orders and             |
                                  | Acquirer interfaces    |
[PostgresOrders], [HttpAcquirer] -+------------------------+
 orders/postgres, payments/http_acquirer

main.py -------> everything: creates adapters and passes them to the use case
```

### Code

A tag like `# [S2]` marks the place where a rule is visible in the code. These are notes for the reader of the document: working code does not have them.

**payments/receipt.py** - payment domain types. The use case imports them, so there is nothing from infrastructure here.

```python
class Receipt:  # [S3] value object: does not change after creation
    def __init__(self, payment_id: str, amount: Money) -> None:
        self.payment_id = payment_id
        self.amount = amount

# The bank refused. Retrying with the same card will not help.
class PaymentDeclined(Exception): ...

# The acquirer is unavailable. Can be retried later.
class PaymentUnavailable(Exception): ...
```

**payments/http_acquirer.py** - adapter to the acquirer. Only it knows the URL, request fields and response codes.

```python
# Our request is wrong or the acquirer changed its API. A bug: nobody catches it.
class AcquirerProtocolError(Exception): ...

class HttpAcquirer:
    def __init__(self, http: HttpClient) -> None:
        self._http = http

    # [D1] one call hides the whole acquirer protocol
    # [C1] the contract is written above the method:
    # Charges the full amount or nothing.
    # A repeated call with the same idempotency_key does not charge again.
    # Bank refusal -> PaymentDeclined. Network or service failure -> PaymentUnavailable.
    def charge(self, amount: Money, card_token: str, idempotency_key: str) -> Receipt:
        try:
            result = self._http.post(
                "/v1/charges",
                {"amount": str(amount.amount), "currency": amount.currency, "card": card_token},
                headers={"Idempotency-Key": idempotency_key},
            )
        except NetworkError as error:
            raise PaymentUnavailable(error)  # [T2] foreign error -> ours
        if result.status == 402:
            raise PaymentDeclined()
        if result.status >= 500:
            raise PaymentUnavailable()
        if result.status != 200 or result.body is None or "id" not in result.body:
            raise AcquirerProtocolError(result.status)  # [A2] our bug or a changed API: goes up as is
        return Receipt(result.body["id"], amount)  # [T1] foreign JSON -> our Receipt
```

**orders/order.py** - entity. The order itself makes sure only a new order can be paid.

```python
class OrderStatus(Enum):
    NEW = "new"
    PAID = "paid"
    CANCELLED = "cancelled"

class OrderNotFound(Exception): ...

# The order is already paid or cancelled.
class OrderNotPayable(Exception): ...

class Order:
    def __init__(self, order_id: str, total: Money, status: OrderStatus, payment_id: str | None) -> None:
        self._id = order_id
        self._total = total
        self._status = status
        self._payment_id = payment_id

    def id(self) -> str:
        return self._id

    def total(self) -> Money:
        return self._total

    def status(self) -> OrderStatus:
        return self._status

    def payment_id(self) -> str | None:
        return self._payment_id

    # [S2] the rule "only a new order can be paid" lives only here
    def ensure_payable(self) -> None:
        if self._status != OrderStatus.NEW:
            raise OrderNotPayable(self._id)

    def mark_paid(self, receipt: Receipt) -> None:
        self.ensure_payable()
        self._status = OrderStatus.PAID
        self._payment_id = receipt.payment_id
```

**orders/payment.py** - use case. Knows neither SQL nor HTTP. The interfaces exist because each has two implementations: the real one and a fake for tests.

```python
class Orders(Interface):  # [N2] the interface exists because there is a second implementation - the fake
    def get(self, order_id: str) -> Order | None: ...
    def save(self, order: Order) -> None: ...

class Acquirer(Interface):  # [I3] declared by the use case that uses it; [D3] only what it uses
    def charge(self, amount: Money, card_token: str, idempotency_key: str) -> Receipt: ...

class OrderPayment:
    def __init__(self, orders: Orders, acquirer: Acquirer) -> None:  # [I1] adapters come from outside
        self._orders = orders
        self._acquirer = acquirer

    # Pays for the order by card.
    # An already paid order is returned as is, without a second charge.
    # Errors: OrderNotFound, OrderNotPayable, PaymentDeclined, PaymentUnavailable.
    def pay(self, order_id: str, card_token: str) -> Order:
        order = self._orders.get(order_id)
        if order is None:
            raise OrderNotFound(order_id)
        if order.status() == OrderStatus.PAID:
            return order  # [D2] a retry of a request already fulfilled is success, not an error
        order.ensure_payable()
        # [E2] The key is the order id: a retry after a failed save will not charge twice.
        receipt = self._acquirer.charge(order.total(), card_token, idempotency_key=order.id())
        order.mark_paid(receipt)
        self._orders.save(order)
        return order
```

**orders/postgres.py** - adapter to Postgres. Only it knows the table schema and the SQL.

```python
class PostgresOrders:
    def __init__(self, db: Database) -> None:
        self._db = db

    def get(self, order_id: str) -> Order | None:
        row = self._db.fetch_one(
            "SELECT id, total_amount, currency, status, payment_id FROM orders WHERE id = $1",
            [order_id],
        )
        if row is None:
            return None
        # [T1] table row -> Order
        return Order(
            row["id"],
            Money(row["total_amount"], row["currency"]),
            OrderStatus(row["status"]),
            row["payment_id"],
        )

    def save(self, order: Order) -> None:
        # [A2] a database failure is not caught here: it will reach the top-level handler
        self._db.execute(
            "UPDATE orders SET status = $1, payment_id = $2 WHERE id = $3",
            [order.status().value, order.payment_id(), order.id()],
        )
```

**http/pay_handler.py** - handler. Parses the request, calls business logic, translates its errors into HTTP statuses. Decides nothing itself.

```python
# POST /orders/{order_id}/pay  {"card_token": "..."}
class PayOrderHandler:
    def __init__(self, payment: OrderPayment) -> None:
        self._payment = payment

    def handle(self, request: HttpRequest) -> HttpResponse:
        card_token = request.json_string("card_token")  # [T1] input is parsed at the boundary
        if card_token is None:
            return HttpResponse(400, {"error": "card_token is required"})
        try:
            order = self._payment.pay(request.path_param("order_id"), card_token)
        except OrderNotFound:  # [T2] our errors -> HTTP statuses, only here
            return HttpResponse(404, {"error": "order not found"})
        except OrderNotPayable:
            return HttpResponse(409, {"error": "order is already paid or cancelled"})
        except PaymentDeclined:
            return HttpResponse(402, {"error": "the bank declined the payment"})
        except PaymentUnavailable:
            return HttpResponse(503, {"error": "payment is temporarily unavailable, try again later"})
        return HttpResponse(200, {"order_id": order.id(), "status": order.status().value})
```

**main.py** - entry point. The only place where adapters are created and everything is wired together. `Router` is a placeholder: any HTTP server or framework plugs in here.

```python
# [I1] the only place where adapters are created
db = Database(env("DATABASE_URL"))
acquirer = HttpAcquirer(HttpClient(base_url=env("ACQUIRER_URL"), timeout_seconds=10))
payment = OrderPayment(PostgresOrders(db), acquirer)

router = Router()
router.post("/orders/{order_id}/pay", PayOrderHandler(payment).handle)
router.serve(port=8080)
```

**tests/test_order_payment.py** - business logic tests on fakes, without a database or network.

```python
class InMemoryOrders:  # [N2] fake: a working in-memory implementation, not a mock
    def __init__(self) -> None:
        self._orders = {}  # order id -> Order

    def get(self, order_id: str) -> Order | None:
        return copy_of(self._orders.get(order_id))

    def save(self, order: Order) -> None:
        # A copy, like in a real database: a change made without save() must not be visible.
        self._orders[order.id()] = copy_of(order)

class ApprovingAcquirer:
    def charge(self, amount: Money, card_token: str, idempotency_key: str) -> Receipt:
        return Receipt("pay-1", amount)

class DecliningAcquirer:  # [C2] the fake stays within the contract: raises only PaymentDeclined
    def charge(self, amount: Money, card_token: str, idempotency_key: str) -> Receipt:
        raise PaymentDeclined()

def orders_with_new_order() -> InMemoryOrders:
    orders = InMemoryOrders()
    orders.save(Order("o-1", Money.rub(990), OrderStatus.NEW, payment_id=None))
    return orders

def test_paid_order_becomes_paid() -> None:
    orders = orders_with_new_order()
    OrderPayment(orders, ApprovingAcquirer()).pay("o-1", "card-token")
    assert orders.get("o-1").status() == OrderStatus.PAID

def test_declined_payment_keeps_order_new() -> None:
    orders = orders_with_new_order()
    payment = OrderPayment(orders, DecliningAcquirer())
    expect_error(PaymentDeclined, lambda: payment.pay("o-1", "card-token"))
    assert orders.get("o-1").status() == OrderStatus.NEW

def test_repeated_payment_does_not_charge_again() -> None:
    orders = orders_with_new_order()
    OrderPayment(orders, ApprovingAcquirer()).pay("o-1", "card-token")
    order = OrderPayment(orders, DecliningAcquirer()).pay("o-1", "card-token")
    assert order.status() == OrderStatus.PAID
```

---

## What the rules rest on

A rule gets into the document on two grounds: the guidelines of several unrelated ecosystems state it independently, and published research does not contradict it. The opinion of a single author, even a well-known one, does not count as a ground.

There are no strictly proven rules in code design. Almost all studies show a correlation, not a cause, and some effects weaken once code size is taken into account. So the "Evidence" column says only whether measurements support the rule, not that the rule is proven.

| Rule | Where it is written | Evidence |
|---|---|---|
| Follow the codebase | PEP 8; PEP 20; Google Style Guides; C++ Core Guidelines NL.4; Software Engineering at Google, ch. 8 | Code that is unusual for its own project contains bugs more often (Ray et al. 2016) |
| D1 | C++ Core Guidelines C.3, C.9; Effective Java 15; Rust API Guidelines C-STRUCT-PRIVATE; PEP 8; .NET Design Guidelines | Files with an unstable interface contain bugs noticeably more often and change more often (Mo et al. 2019, 19 projects) |
| D2 | Effective Java 54; .NET Design Guidelines (an empty collection instead of null); Go Code Review Comments (In-Band Errors); Azure API Guidelines and AWS Well-Architected (idempotency) | 92% of catastrophic failures in five distributed systems are incorrect handling of an explicitly reported error (Yuan et al. 2014) |
| D3 | Go Proverbs; Google Go Style (Interfaces); C++ Core Guidelines T.41; Rust API Guidelines C-GENERIC; .NET Design Guidelines | Interfaces that clients use in parts change more often (Romano & Pinzger 2011, 10 systems) |
| D4 | .NET Architecture Guides (Single responsibility; ASP.NET Core feature organization); Android modularization (High cohesion and low coupling); Google Go Style (Package size); Go Blog: Package names | Studies are not checked yet |
| D5 | Rust API Guidelines C-CUSTOM-TYPE; .NET Design Guidelines (Choosing Between Enum and Boolean Parameters); C++ Core Guidelines I.4. A bool for a setting of two states: Google Go Style (Variadic options) | Studies are not checked yet |
| I1 | Microsoft .NET Architecture Guides (dependency inversion, persistence ignorance); Azure Architecture Center; AWS Prescriptive Guidance. Objection: Google Go Style advises against wrapping clients in your own interfaces | There are no comparative studies, so the rule is conditional |
| I2 | C++ Core Guidelines SF.9; in Go cycles between packages are forbidden by the compiler | Components in cycles have twice as many failures (Zimmermann & Nagappan 2007, Windows Server 2003) |
| I3 | Go Code Review Comments (Interfaces); Google Go Style (Interface ownership and visibility); .NET Architecture Guides (Clean architecture); AWS Prescriptive Guidance (Hexagonal architecture: ports and adapters) | Studies are not checked yet |
| I4 | Spring Data JPA (Transactionality: a service defines the transactional boundaries); .NET Microservices Guide (Unit of Work; the application layer runs the transaction) | Studies are not checked yet |
| S1 | C++ Core Guidelines ES.3; Microsoft .NET Architecture Guides; OWASP ASVS 1.1.6; Linux kernel coding style. Caveat about similar code: Go Proverbs, Google Testing Blog | Copies changed inconsistently are harmful (Juergens et al. 2009); the other copies add no bugs (Rahman et al. 2010; Kapser & Godfrey 2008) |
| S2 | C++ Core Guidelines C.2, C.40; Effective Java 16; Rust API Guidelines C-VALIDATE; .NET Design Guidelines. A failed change leaves the state as it was: Effective Java 76; The Rustonomicon (Exception Safety) | There are few direct studies |
| S3 | C++ Core Guidelines I.2, Con.1; Effective Java 17; Google Python Style; NASA/JPL Power of Ten, rule 6; Twelve-Factor App | 97% of concurrency bugs, not counting deadlocks, are a violation of atomicity or of the order of access to shared state (Lu et al. 2008) |
| S4 | C++ Core Guidelines R.1, E.6; Effective Java 9; The Rust Book, ch. 15 (Drop); Effective Go (Defer); PEP 343 | There are few direct studies |
| S5 | .NET Microservices Guide (Aggregate root); Azure Architecture Center (Tactical DDD: aggregates); Spring Data JDBC (Domain Driven Design and aggregates) | Studies are not checked yet |
| T1 | OWASP Input Validation Cheat Sheet; OWASP ASVS 5.1; SEI CERT MET00-J; The Rust Book, ch. 9; Effective Java 49; C++ Core Guidelines I.4 | Vulnerabilities from unvalidated input rank 1, 3, 5 and 7 in the CWE Top 25 for 2024 |
| T2 | Effective Java 73; The Rust Book, ch. 9; .NET Design Guidelines; Google Go Style; Google AIP-193; C++ Core Guidelines I.10 | There are no direct studies |
| A1 | Effective Java 77; Go Code Review Comments (Handle Errors); PEP 8 and PEP 20; .NET CA1031; SEI CERT ERR00-J | 92% of catastrophic failures in five distributed systems are incorrect handling of an explicitly reported error; in a quarter of the cases it was simply ignored (Yuan et al. 2014) |
| A2 | Effective Java 70; The Rust Book, ch. 9; C++ Core Guidelines E.17; Go Code Review Comments (Don't Panic); .NET Design Guidelines | Catching an overly general exception is linked to bugs in some projects (de Padua & Shang 2018) |
| A3 | Effective Java 75; Rust API Guidelines C-GOOD-ERR; .NET Design Guidelines (Designing Custom Exceptions) | There are no direct studies |
| N1 | Google Engineering Practices; Google Testing Blog; C++ Core Guidelines Per.7; Google Go Style (least mechanism) | Most users set only 6-17% of the configuration parameters (Xu et al. 2015) |
| N2 | Go Code Review Comments; Google Go Style; .NET Design Guidelines; C++ Core Guidelines T.1 | There are no direct studies |
| C1 | C++ Core Guidelines I.5, I.7; Effective Java 56, 74; Rust API Guidelines C-FAILURE; .NET Design Guidelines; Google Go Style; AWS Well-Architected | A mismatch between documentation and code can be a bug (Tan et al. 2007) |
| C2 | C++ Core Guidelines C.120; Google C++ Style; Effective Java 10, 18, 19; .NET Design Guidelines; Go and Rust have no inheritance. The same contract test for a fake and the real adapter: Software Engineering at Google, ch. 13 | Files with broken inheritance have 35-503% more bugs (Mo et al. 2019); experiments on inheritance depth contradict each other (Daly et al. 1996; Prechelt et al. 2003) |
| E1 | C++ Core Guidelines ES.45, NL.19; .NET Design Guidelines; SEI CERT DCL06-C; Linux kernel coding style; Swift API Design Guidelines (Use Terminology Well); Google AIP-141 and Prometheus naming (the unit in the name) | With words instead of abbreviations bugs are found 14-19% faster (Hofmeister et al. 2017; Schankin et al. 2018); names that do not match the code are seen by developers as poor practice (Arnaoudova et al. 2016), and flawed names go with more static analysis warnings (Butler et al. 2010) |
| E2 | C++ Core Guidelines NL.1, NL.2; Google Style Guides; Google Engineering Practices; Linux kernel coding style | There are few direct studies |

### What is not here and why

| Idea | Why it is not included |
|---|---|
| Law of Demeter | one guideline and one study, the effect almost disappears once code size is taken into account |
| Decisions apart from side effects | one guideline, no studies |
| Polymorphism instead of branching | in experiments the simple solution is sometimes better; branching on type does not affect the number of bugs (Prechelt et al. 2001; Hall et al. 2014) |
| Pin the behavior with a test before a change | not found in the guidelines, no studies |
| Test before code (TDD) | the order "test before or after" does not affect the result (Fucci et al. 2017) |
| A limit on function length | the guidelines disagree, the studies contradict each other |
| Packages only by feature, never by layer | the guidelines advise against grouping by the kind of code (that is in D4), but the same guidelines keep the layers of business logic and infrastructure (.NET Architecture Guides, Android); no comparative studies |
| Layout of code: one order of the parameters in every list, blank lines between the steps of a body | style, not design: it changes neither the public API nor the boundaries and differs from language to language; it belongs in the style guide of a language, and a formatter holds it |
| A time limit on a call to an external system and a safe repeat (was T3) | reliability, not design: it is about what to do when a system fails or hangs, and it belongs in the guides of reliability (AWS Builders' Library, Google SRE Book) |
| The order of parameters by importance (was D4) | style, not design: it changes neither the boundaries nor what the public API hides; it belongs in the style guide of a language |
| The version of the format of stored data (was in N1) | the evolution of data in operation, not the design of code: it is about how a running system reads what an older release wrote |
| A breaking change is named as one (was in C1) | the process of releases, not design: it belongs in the policy of versioning (Semantic Versioning, Google AIP-180) |
| A test checks the contract through the public API (was C3) | testing, not design; only the same contract test for a fake and the real adapter is kept, in C2, as a part of fulfilling the contract |
| Split a module not by the steps of processing (read -> process -> write) | found only in one author's book (Ousterhout); C++ Core Guidelines F.2 splits `read_and_print` into `read` and `print`; D4 keeps the part the guidelines share: not by the kind of code |
| Each layer is its own abstraction, no pass-through variables | not found in the guidelines; Go passes `context.Context` through every call explicitly (Google Go Style, Contexts) |
| A bool flag that switches behavior is two operations | the guidelines advise an enum (D5), not two operations; Google Go Style prefers `FailFast(enable bool)` to `EnableFailFast()` |

### Sources

Guidelines: [C++ Core Guidelines](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines), [Effective Java](https://www.informit.com/store/effective-java-9780134686097), [Go Code Review Comments](https://go.dev/wiki/CodeReviewComments), [Go Proverbs](https://go-proverbs.github.io), [Google Go Style](https://google.github.io/styleguide/go/decisions), [Google C++ Style](https://google.github.io/styleguide/cppguide.html), [Google Python Style](https://google.github.io/styleguide/pyguide.html), [Google Engineering Practices](https://google.github.io/eng-practices/review/), [Software Engineering at Google](https://abseil.io/resources/swe-book), [Rust API Guidelines](https://rust-lang.github.io/api-guidelines/checklist.html), [The Rust Book, ch. 9](https://doc.rust-lang.org/book/ch09-03-to-panic-or-not-to-panic.html), [.NET Design Guidelines](https://learn.microsoft.com/dotnet/standard/design-guidelines/), [.NET Architecture Guides](https://learn.microsoft.com/dotnet/architecture/modern-web-apps-azure/architectural-principles), [Azure Architecture Center](https://learn.microsoft.com/azure/architecture/guide/design-principles/design-for-evolution), [PEP 8](https://peps.python.org/pep-0008), [PEP 20](https://peps.python.org/pep-0020), [.NET CA1031](https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1031), [SEI CERT ERR00-J](https://cmu-sei.github.io/secure-coding-standards/sei-cert-oracle-coding-standard-for-java/rules/exceptional-behavior-err/err00-j), [OWASP Input Validation Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html), [CWE Top 25](https://cwe.mitre.org/top25/archive/2024/2024_top25_list), [Linux kernel coding style](https://kernel.org/doc/html/latest/process/coding-style.html), [Twelve-Factor App](https://12factor.net), [Swift API Design Guidelines](https://www.swift.org/documentation/api-design-guidelines/), [.NET Parameter Design](https://learn.microsoft.com/dotnet/standard/design-guidelines/parameter-design), [.NET Designing Custom Exceptions](https://learn.microsoft.com/previous-versions/dotnet/netframework-3.5/ms229064(v=vs.90)), [Rust API Guidelines C-GOOD-ERR](https://rust-lang.github.io/api-guidelines/interoperability.html), [Google AIP-141](https://google.aip.dev/141), [Prometheus naming](https://prometheus.io/docs/practices/naming/), [Effective Go](https://go.dev/doc/effective_go#defer), [The Rust Book, ch. 15](https://doc.rust-lang.org/book/ch15-03-drop.html), [PEP 343](https://peps.python.org/pep-0343), [The Rustonomicon](https://doc.rust-lang.org/nomicon/exception-safety.html), [Google Go Style: best practices](https://google.github.io/styleguide/go/best-practices), [Go Blog: Package names](https://go.dev/blog/package-names), [Android modularization](https://developer.android.com/topic/modularization/patterns#cohesion-coupling), [ASP.NET Core feature organization](https://learn.microsoft.com/dotnet/architecture/modern-web-apps-azure/develop-asp-net-core-mvc-apps#feature-organization), [Rust API Guidelines C-CUSTOM-TYPE](https://rust-lang.github.io/api-guidelines/type-safety.html#c-custom-type), [.NET Clean architecture](https://learn.microsoft.com/dotnet/architecture/modern-web-apps-azure/common-web-application-architectures#clean-architecture), [AWS Prescriptive Guidance: hexagonal architecture](https://docs.aws.amazon.com/prescriptive-guidance/latest/hexagonal-architectures/adapt-to-change.html), [Spring Data JPA: Transactionality](https://docs.spring.io/spring-data/jpa/reference/jpa/transactions.html), [.NET Microservices Guide: Unit of Work](https://learn.microsoft.com/dotnet/architecture/microservices/microservice-ddd-cqrs-patterns/infrastructure-persistence-layer-design#implementing-unit-of-work), [.NET Microservices Guide: application layer](https://learn.microsoft.com/dotnet/architecture/microservices/microservice-ddd-cqrs-patterns/microservice-application-layer-implementation-web-api), [.NET Microservices Guide: aggregate root](https://learn.microsoft.com/dotnet/architecture/microservices/microservice-ddd-cqrs-patterns/microservice-domain-model#the-aggregate-root-or-root-entity-pattern), [Azure Architecture Center: tactical DDD](https://learn.microsoft.com/azure/architecture/microservices/model/tactical-ddd#aggregates), [Spring Data JDBC: aggregates](https://docs.spring.io/spring-data/relational/reference/jdbc/domain-driven-design.html).

Research: [Mo et al. 2019](https://www.cs.drexel.edu/~yc349/papers/2019/tse2019.pdf), [Yuan et al. 2014](https://gwern.net/doc/cs/algorithm/2014-yuan.pdf), [Zimmermann & Nagappan 2007](https://thomas-zimmermann.com/publications/files/zimmermann-issre-2007.pdf), [Juergens et al. 2009](https://ar5iv.labs.arxiv.org/html/1701.05472), [Rahman et al. 2010](https://www.microsoft.com/en-us/research/publication/clones-what-is-that-smell/), [Kapser & Godfrey 2008](https://cormack.uwaterloo.ca/~migod/papers/2008/emse08-ClonePatterns.pdf), [Lu et al. 2008](https://www.cs.columbia.edu/~junfeng/10fa-e6998/papers/concurrency-bugs.pdf), [Xu et al. 2015](https://cseweb.ucsd.edu/~tixu/papers/fse15.pdf), [Tan et al. 2007](https://www.cs.purdue.edu/homes/lintan/publications/icomment_sosp07.pdf), [Hofmeister et al. 2017](https://www.se.cs.uni-saarland.de/publications/docs/HoSeHo17.pdf), [Schankin et al. 2018](https://brains-on-code.github.io/descriptive-compound-identifier-names.pdf), [Ray et al. 2016](https://arxiv.org/abs/1506.01159), [Prechelt et al. 2001](https://ps.ipd.kit.edu/180_778.php), [Prechelt et al. 2003](https://ps.ipd.kit.edu/180_837.php), [Hall et al. 2014](https://uhra.herts.ac.uk/handle/2299/14912), [Fucci et al. 2017](https://arxiv.org/abs/1611.05994), [de Padua & Shang 2018](https://ece.uwaterloo.ca/~wshang/pubs/MSR2018_GUI.pdf), [Arnaoudova et al. 2016](https://doi.org/10.1007/s10664-014-9350-8), [Butler et al. 2010](https://core.ac.uk/download/82911858.pdf).
