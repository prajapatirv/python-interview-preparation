# Vector P0 implementation drills

### Q26 [senior] Can a Java record containing a List safely serve as a cache key?
qid: vector-java-026
tags: vector, debugging

**Start here: the concepts**
Record components are final references. A list stored in a component can still change, and the generated equality and hash methods use that list.

**60-second answer**
If a caller mutates the supplied list, the key’s hash can change after insertion. For immutable elements, copy the list with List.copyOf in the compact constructor. For mutable elements, choose a stable ID or copy the mutable data as well.

**Practical check**
Insert a record built from a mutable list. Append an element through the original list reference. Repeat after introducing the defensive copy; the second key should retain its original contents.

**Follow-ups to expect**
- *Does an unmodifiable view solve the aliasing problem?* No. A view can still reflect changes made through the original list.

**Further reading**
- [Related Java answer in Coach](#/java/q/9423eabb2581)

### Q27 [senior] A certificate task throws inside ExecutorService.submit. Why can the batch look successful?
qid: vector-java-027
tags: vector, debugging

**Start here: the concepts**
A submitted task reports exceptional completion through its Future. Enqueuing work successfully and completing the business action are distinct events.

**60-second answer**
Collect the futures and observe each result, or arrange explicit completion handling. Future.get wraps the task failure in ExecutionException. Preserve interruption when abandoning a wait and choose a bounded deadline for the batch.

**Practical check**
Submit one task that returns a certificate ID and one that throws. Count successes only after checking results. Verify that the failure is recorded against its learner ID.

**Follow-ups to expect**
- *What if get times out?* A timeout ends the wait. The task may still run, so cancellation and duplicate protection need separate decisions.

**Further reading**
- [Related Java answer in Coach](#/java/q/c9cc3b5b0fb2)

### Q28 [senior] The client sends JSON but asks for XML. Why might the response be 406 instead of 415?
qid: vector-java-028
tags: vector, debugging

**Start here: the concepts**
Content-Type describes what the client sent. Accept describes what it can receive.

**60-second answer**
Check the request mapping’s consumes and produces conditions and the available converters. An unsupported request representation can cause 415. If the endpoint can produce only JSON and the client accepts only XML, the response negotiation can yield 406.

**Practical check**
Keep the JSON request body fixed. Change only Accept from application/json to application/xml on a JSON-only endpoint. Then restore Accept and send an unsupported Content-Type to isolate the input failure.

**Follow-ups to expect**
- *Should the controller catch both errors?* These failures can occur during mapping or conversion. Test the configured MVC error response rather than assuming the controller runs.

**Further reading**
- [Related Java answer in Coach](#/java/q/ca62a684df85)

### Q29 [senior] A test passes with a mocked collaborator, but production fails to bind its retry configuration. How would you catch it?
qid: vector-java-029
tags: vector, debugging

**Start here: the concepts**
Configuration binding converts external values into typed application settings. A test that constructs the settings directly bypasses that boundary.

**60-second answer**
Use typed ConfigurationProperties, validate required fields and ranges, and run a small application-context test with representative properties. Exercise a malformed duration, an invalid retry limit and a valid profile override.

**Practical check**
Choose a permitted retry range of 1 to 5. Supply zero through external configuration and assert startup fails validation. Supply three and inspect the bound value used by the service.

**Follow-ups to expect**
- *Why not default invalid values silently?* In a retry loop a bad limit changes load and failure behavior. Rejecting invalid configuration gives operators an actionable startup failure.

**Further reading**
- [Related Java answer in Coach](#/java/q/dcd8920dc6f6)
