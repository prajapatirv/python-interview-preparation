# Module 04 — SOAP API

Illustrative interview practice. SOAP appears in this role mainly as integration with legacy and partner systems. JAXB and JAX-WS left the JDK in Java 11 and live under `jakarta.xml.bind` and `jakarta.xml.ws` now (see Module 01, Q9).

### Q37 [mid] When would you choose SOAP over REST, and how do you explain the difference?
qid: jcq-037
tags: j2ee-cqrs, soap-api, rest-api
objective: comparison

**Start here: the concepts**
SOAP is a messaging protocol: an XML envelope with a header and body, described by a WSDL contract and usually carried over HTTP. REST is an architectural style over HTTP with several representations.

**What the interviewer is checking**
That you are not dismissive of SOAP and can name when its features matter.

**How I answer it**
- Context: a bank, telecom or government partner exposes only SOAP services with a formal WSDL.
- Choose SOAP when the counterpart mandates it, when you need a strict, tool-enforced contract with XSD validation, message-level security (WS-Security signing and encryption that survives intermediaries) or WS-ReliableMessaging style guarantees.
- Choose REST for new public and internal APIs: lighter payloads, simpler tooling, caching, easier browser and mobile use.
- Key differences: SOAP is operation-oriented (RPC or document style), REST is resource-oriented; SOAP uses POST for everything, so HTTP caching does not apply; SOAP errors are `Fault` elements, often with HTTP `500`.
- My stance: consume SOAP when forced to, isolate it behind an adapter (Q44), and expose REST or events to the rest of the system.

**Trade-offs and what can go wrong**
XML verbosity and namespace handling add cost and failure modes. Do not let generated SOAP classes leak into the domain model.

**Practical check**
Call a public SOAP test service with a generated client, then wrap it in a REST endpoint and compare payload sizes.

**Follow-ups to expect**
- *Is SOAP dead?* No; it is entrenched in enterprise and financial integrations.
- *Why does SOAP use POST only?* The operation is in the envelope, not in the URL and method.

**60-second answer**
SOAP is a contract-first XML messaging protocol with a WSDL and optional WS-Security; REST is a lighter HTTP resource style. I choose SOAP when a partner requires it or message-level security matters, and I hide it behind an adapter so the rest of the system stays clean.

**Further reading**
- [SOAP 1.2 (W3C)](https://www.w3.org/TR/soap12-part1/)

### Q38 [mid] Walk me through the parts of a WSDL.
qid: jcq-038
tags: j2ee-cqrs, soap-api, wsdl
objective: concept

**Start here: the concepts**
A WSDL (Web Services Description Language) document describes a service: its data types, messages, operations, protocol binding and endpoint address.

**What the interviewer is checking**
That you can read a WSDL, not only generate code from it.

**How I answer it**
- Context: a partner sends a WSDL and an XSD; you must find what to call and how.
- `types`: XML Schema for the data structures (usually imported XSDs with a target namespace).
- `message`: named parts for input, output and faults (WSDL 1.1) referencing schema elements.
- `portType` (interface in WSDL 2.0): the abstract operations, comparable to a Java interface.
- `binding`: how an operation is carried: SOAP over HTTP, `document` or `rpc` style, `literal` encoding. The WS-I basic profile prefers document/literal.
- `service` and `port`: the concrete endpoint URL.
- Reading tip: start at `service`, follow the `port` to the `binding`, then to the `portType` and its messages and schemas. Check namespaces carefully; most "it does not work" issues are wrong namespaces or `SOAPAction` values.

**Trade-offs and what can go wrong**
Document/literal "wrapped" style produces different generated method signatures from bare style. Imported XSD URLs that are unreachable break code generation.

**Practical check**
Open a WSDL, find one operation and trace it to its request element, its binding style and its endpoint.

**Follow-ups to expect**
- *WSDL 1.1 versus 2.0?* 1.1 is dominant in practice; 2.0 renamed `portType` to `interface`.
- *What is `SOAPAction`?* An HTTP header some services use to route the operation.

**60-second answer**
`types` defines schemas, `message` names inputs, outputs and faults, `portType` lists abstract operations, `binding` fixes protocol and style, and `service` gives the endpoint. I read it from `service` down to the schemas.

**Further reading**
- [WSDL 1.1 (W3C)](https://www.w3.org/TR/wsdl/)

### Q39 [senior] Contract-first or contract-last for SOAP, and how do you build a service in Spring Boot?
qid: jcq-039
tags: j2ee-cqrs, soap-api, spring-boot
objective: design

**Start here: the concepts**
Contract-first means writing the XSD and WSDL and generating Java from them. Contract-last means writing annotated Java and generating the WSDL.

**What the interviewer is checking**
That you prefer contract-first for interoperability and know the Spring-WS route.

**How I answer it**
- Context: you must offer a stable SOAP interface to partners who will generate their clients from your WSDL.
- Contract-first with Spring Web Services: write the XSD, generate classes with the JAXB (`xjc`) Maven or Gradle plugin, annotate an `@Endpoint` class with `@PayloadRoot(namespace, localPart)` methods taking `@RequestPayload` and returning `@ResponsePayload`, and publish the WSDL through `DefaultWsdl11Definition` and a `MessageDispatcherServlet`.
- Why: the schema is the contract; changes are deliberate and reviewed; the same XSD can validate inbound messages (`PayloadValidatingInterceptor`).
- Contract-last (JAX-WS `@WebService` classes, Apache CXF) is quick for internal use, but the generated WSDL changes whenever the Java changes, which silently breaks consumers.
- Versioning: new namespace or new service path for breaking changes; additive optional elements otherwise.
- Test with `MockWebServiceClient` or SoapUI, and validate responses against the XSD.

**Trade-offs and what can go wrong**
Generated classes should not be edited by hand and not committed in a way that causes merge noise. Namespace mismatches cause "no endpoint mapped" errors.

**Practical check**
Create one operation from an XSD, hit it with a hand-written SOAP envelope and confirm the schema validation rejects a bad field.

**Follow-ups to expect**
- *Spring-WS or CXF?* Spring-WS for contract-first with Spring; CXF for broader WS-* support and JAX-WS.
- *How do you generate a client?* `wsimport` or the CXF plugin, or Spring-WS `WebServiceTemplate` with JAXB classes.

**60-second answer**
I design contract-first: XSD and WSDL, generate JAXB classes, implement Spring-WS `@Endpoint` methods keyed by payload root, validate payloads against the schema and publish the WSDL. Contract-last is only for internal convenience because the WSDL drifts with code.

**Further reading**
- [Spring Web Services reference](https://docs.spring.io/spring-ws/docs/current/reference/html/)

### Q40 [mid] Which JAX-WS annotations do you use, and how do JAX-WS and Spring-WS differ?
qid: jcq-040
tags: j2ee-cqrs, soap-api, jax-ws
objective: concept

**Start here: the concepts**
JAX-WS (Jakarta XML Web Services) is the standard Java API for SOAP services and clients, driven by annotations. Spring-WS is Spring's document-centric SOAP framework.

**What the interviewer is checking**
Knowledge of the annotations and of the difference in programming model.

**How I answer it**
- Context: legacy services using JAX-WS and new ones in Spring Boot.
- `@WebService` marks the endpoint class or interface; `@WebMethod` exposes an operation; `@WebParam` and `@WebResult` name parameters and results; `@SOAPBinding(style = DOCUMENT, use = LITERAL)` selects the style; `@HandlerChain` attaches handlers such as logging or security.
- Client side: `wsimport` generates a `Service` and port interface; `BindingProvider` sets the endpoint address, timeouts and credentials.
- Spring-WS differs: it works with XML payloads and a contract-first mindset, mapping by payload root element, not by Java method signature.
- Runtime on Boot 3: use a Jakarta-compatible implementation such as Apache CXF 4 (`cxf-spring-boot-starter-jaxws`) because the JDK no longer ships JAX-WS.
- Set timeouts on the client (`com.sun.xml.ws.connect.timeout` and `request.timeout` properties for the reference implementation, or the CXF HTTP conduit settings).

**Trade-offs and what can go wrong**
Generated clients default to no timeout in some stacks. JAX-WS handlers and Spring interceptors do not mix automatically.

**Practical check**
Write a `@WebService` class with two methods, publish it with CXF, retrieve its WSDL and generate a client.

**Follow-ups to expect**
- *RPC or document style?* Document/literal is the interoperable default.
- *What happened to JAX-WS in the JDK?* Removed in Java 11; add a Jakarta dependency.

**60-second answer**
`@WebService`, `@WebMethod`, `@WebParam`, `@WebResult` and `@SOAPBinding` describe a JAX-WS service, with `wsimport` for clients. Spring-WS maps by payload root instead. On Java 17/21 I add a Jakarta-compatible runtime such as CXF and always set client timeouts.

**Further reading**
- [Apache CXF JAX-WS](https://cxf.apache.org/docs/jax-ws.html)

### Q41 [mid] How does JAXB work, and what goes wrong after Java 8?
qid: jcq-041
tags: j2ee-cqrs, soap-api, jaxb
objective: debugging

**Start here: the concepts**
JAXB (Jakarta XML Binding) converts Java objects to XML (marshalling) and XML to Java objects (unmarshalling) using annotations or schema-generated classes.

**What the interviewer is checking**
Daily usage plus the migration failures.

**How I answer it**
- Context: a service that builds and parses XML for a SOAP partner and fails after moving from Java 8 to 17.
- Basics: `@XmlRootElement`, `@XmlElement`, `@XmlAttribute`, `@XmlType`, `@XmlAccessorType`; `JAXBContext` is expensive and thread-safe, so create it once; `Marshaller` and `Unmarshaller` are not thread-safe, so create them per use.
- Failure 1: `ClassNotFoundException: javax.xml.bind...` on Java 11+, because JAXB left the JDK. Add `jakarta.xml.bind-api` and a runtime such as `org.glassfish.jaxb:jaxb-runtime`.
- Failure 2: Boot 3 and Jakarta namespaces: use `jakarta.xml.bind.annotation.*`, and regenerate classes with a Jakarta-aware plugin.
- Failure 3: dates and decimals; map `xs:dateTime` to `java.time` with an adapter (`XmlAdapter`) and `xs:decimal` to `BigDecimal`.
- Security: disable external entity resolution (XXE) and set `XMLConstants.FEATURE_SECURE_PROCESSING` on parsers that read untrusted XML.

**Trade-offs and what can go wrong**
Namespaces are the usual cause of silent nulls: an element with the wrong namespace is ignored. Large documents should be streamed (StAX) rather than loaded as one tree.

**Practical check**
Unmarshal a message with a wrong namespace and see the fields stay null; fix the `package-info.java` namespace.

**Follow-ups to expect**
- *How do you prevent XXE?* Disable DTDs and external entities on the parser.
- *JAXB versus Jackson XML?* Jackson XML is simpler for non-schema XML; JAXB is the schema-driven standard.

**60-second answer**
JAXB marshals and unmarshals annotated or generated classes. Create the `JAXBContext` once, use marshallers per call, add the Jakarta artefacts after Java 11, map dates and decimals explicitly, and disable XXE for untrusted input.

**Further reading**
- [Jakarta XML Binding](https://jakarta.ee/specifications/xml-binding/)

### Q42 [senior] How do you secure a SOAP service: WS-Security, TLS and authentication?
qid: jcq-042
tags: j2ee-cqrs, soap-api, security
objective: design

**Start here: the concepts**
Transport security (TLS) protects the connection hop by hop. WS-Security protects the message itself with tokens, signatures and encryption, so protection survives intermediaries and storage.

**What the interviewer is checking**
That you separate transport from message security and know the common token types.

**How I answer it**
- Context: a SOAP payment-status service called by external partners, with auditors asking for non-repudiation.
- Transport: TLS 1.2+ always; mutual TLS where certificates are issued to partners.
- WS-Security profiles: UsernameToken (username and password or digest, weak alone), X.509 BinarySecurityToken with XML Signature (proves origin and integrity), XML Encryption for sensitive elements, SAML tokens for federation, timestamps to limit replay.
- Spring-WS: `Wss4jSecurityInterceptor`; CXF: WSS4J interceptors. Keystores for keys and truststores for partners' certificates, with rotation planned.
- Defences: validate against the XSD, set message size limits, reject unsigned messages for protected operations, and protect against XML signature wrapping by validating the signed element is the processed one.
- Operations: log message ids, not full bodies; mask personal and card data.

**Trade-offs and what can go wrong**
Signing and encryption cost CPU and complicate debugging. Clock drift causes timestamp rejections, so keep NTP healthy.

**Practical check**
Send a message with an expired timestamp and a tampered body; confirm both are rejected with a security fault.

**Follow-ups to expect**
- *Why not just TLS?* TLS ends at the first intermediary; message signatures travel with the message.
- *How are keys managed?* Keystore per service, secret-managed passwords, scheduled rotation.

**60-second answer**
TLS (often mutual) secures the channel; WS-Security signs and optionally encrypts the message with X.509 tokens and timestamps for integrity, origin and replay limits. I use WSS4J through Spring-WS or CXF, validate against the schema and manage keystores and rotation deliberately.

**Further reading**
- [OASIS WS-Security](https://docs.oasis-open.org/wss-m/wss/v1.1.1/wss-SOAPMessageSecurity-v1.1.1.html)

### Q43 [mid] How are errors represented in SOAP, and how do you handle them in Spring?
qid: jcq-043
tags: j2ee-cqrs, soap-api, error-handling
objective: coding

**Start here: the concepts**
A SOAP error is a `Fault` element in the body with a code, a reason and optional detail. It is typically sent with HTTP `500`.

**What the interviewer is checking**
Difference from REST status codes and a clean mapping from domain exceptions.

**How I answer it**
- Context: a SOAP endpoint where a business rule fails and the client must tell it apart from a server crash.
- SOAP 1.1 faults use `faultcode` and `faultstring`; SOAP 1.2 uses `Code`, `Reason` and `Detail`. Standard codes: `Client` or `Sender` (bad request), `Server` or `Receiver` (our failure).
- Define business faults in the WSDL as `fault` elements with their own schema so clients can handle them in a typed way.
- Spring-WS: `@SoapFault(faultCode = FaultCode.CLIENT)` on exception classes, or a custom `SoapFaultMappingExceptionResolver` mapping exception types to faults.
- Do not leak stack traces in `Detail`; include a stable error code and a correlation id.
- As a consumer: catch `SoapFaultClientException`, read the fault detail, and translate to a domain exception in the adapter.

**Trade-offs and what can go wrong**
Clients that only look at HTTP status miss business faults. Undeclared faults are not typed in generated clients.

**Practical check**
Throw a domain exception in an endpoint and confirm the response contains a fault with the expected code and no stack trace.

**Follow-ups to expect**
- *HTTP status of a fault?* Usually `500` for SOAP 1.1; check the partner's contract.
- *How do you retry?* Only on server-side or transient faults and only for idempotent operations.

**60-second answer**
SOAP reports errors as `Fault` elements with a code, reason and detail. I declare business faults in the WSDL, map exceptions with Spring-WS fault resolvers, avoid leaking internals and translate faults into domain exceptions in my client adapter.

**Further reading**
- [Spring-WS exception handling](https://docs.spring.io/spring-ws/docs/current/reference/html/#server-endpoint-exception-resolver)

### Q44 [architect] How do you integrate a legacy SOAP service safely into a modern microservice?
qid: jcq-044
tags: j2ee-cqrs, soap-api, integration
objective: design

**Start here: the concepts**
Wrap the legacy interface in an anti-corruption layer: a small adapter that speaks SOAP outward and your domain language inward, with resilience around the call.

**What the interviewer is checking**
Boundary design, resilience and testing, not just "generate a client".

**How I answer it**
- Context: a new payments service must call a legacy core-banking SOAP service that is slow, occasionally down and has cryptic status codes.
- Adapter: generate the client from the WSDL into a separate module, wrap it in a port interface (`CoreBankingGateway`) that returns domain objects, and translate fault codes and statuses to domain outcomes.
- Resilience: connect and read timeouts, circuit breaker, bulkhead, retry only for idempotent operations with backoff, and a fallback that queues the work (Module 08).
- Contract safety: pin the WSDL version, add contract tests with recorded responses (WireMock or a Spring-WS mock server), and alert on unexpected fault codes.
- Performance: reuse the `JAXBContext` and the HTTP connection pool, compress large payloads, and use MTOM for large binary attachments.
- Evolution: when you later replace the legacy system, only the adapter changes (Strangler Fig, Module 05).
- Observability: propagate a correlation id in a SOAP header, log the operation, latency and fault code, not the full body.

**Trade-offs and what can go wrong**
Without timeouts, a hung legacy call consumes all threads in your service. A leaky adapter pushes legacy concepts into the domain and makes replacement costly.

**Practical check**
Stub the SOAP service to delay 30 s and verify your timeout and circuit breaker protect the caller.

**Follow-ups to expect**
- *How do you test without the real system?* Mock server from recorded messages, plus a small set of contract tests against a test environment.
- *Can you cache?* Only read-only reference data with a clear TTL.

**60-second answer**
I isolate the SOAP service behind an anti-corruption adapter that returns domain objects, add timeouts, circuit breaker, bulkhead and selective retries, test it with recorded messages and WireMock, and keep it replaceable for a later Strangler migration.

**Further reading**
- [Anti-corruption layer pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/anti-corruption-layer)
