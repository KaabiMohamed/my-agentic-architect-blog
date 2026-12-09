from schemas import Diagram

d = Diagram("Un workflow Temporal d'agent : code déterministe, effets en activities", 1160, 760, name="Workflow Temporal")

# Gauche : Temporal Service et l'historique
d.frame("svc", 20, 75, 360, 590, "Temporal Service", kind="zone")
d.box("hist", 40, 115, 320, 400, "Event history", kind="donnees", size=16,
      sub="1 WorkflowExecutionStarted\n"
          "2 ActivityTaskCompleted · reprice\n"
          "3 ActivityTaskCompleted · proposeRebooking\n"
          "4 TimerStarted · approval 2 h\n"
          "5 WorkflowExecutionSignaled · approve(A)\n"
          "6 ActivityTaskCompleted · createPnr\n"
          "7 ActivityTaskCompleted · authorizePayment\n"
          "8 ActivityTaskFailed · issueTicket\n"
          "9 ActivityTaskCompleted · voidAuthorization\n"
          "…\n"
          "(Scheduled, Started et WorkflowTask* omis)")
d.box("tq", 40, 545, 320, 100, "Task queues", kind="service", size=14,
      sub="disruption-workflows\nllm-activities · booking-activities")

# Centre : le workflow
d.frame("wf", 410, 75, 340, 590, "Worker · workflow (déterministe)", kind="systeme")
steps = [
    ("s1", "reprice(offer)", "activity"),
    ("s2", "proposeRebooking(case)", "activity · appel LLM"),
    ("s3", "await approve, timer 2 h", "signal ou expiration"),
    ("s4", "createPnr → authorize → ticket", "saga.addCompensation(…)"),
    ("s5", "saga.compensate()", "si une étape échoue"),
]
for i, (id, label, sub) in enumerate(steps):
    y = 120 + i * 88
    kind = "humain" if id == "s3" else ("risque" if id == "s5" else "agent")
    d.box(id, 430, y, 300, 60, label, kind=kind, size=14, sub=sub)
    if i:
        d.edge(f"f{i}", steps[i - 1][0], id, exit=(0.5, 1), entry=(0.5, 0))
d.text("det", 430, 565, 300, 80,
       "Pas d'horloge, de hasard ni d'I/O :\nWorkflow.currentTimeMillis(),\nWorkflow.randomUUID(), Workflow.sleep()",
       size=13, color="#4338ca")

# Droite : activities
d.frame("act", 790, 75, 350, 590, "Workers · activities (effets de bord)", kind="zone")
d.box("a1", 810, 208, 310, 60, "Model gateway, LLM", kind="outil", size=14, sub="timeout, retry sur 429 et 5xx")
d.box("a2", 810, 120, 310, 60, "MCP server, backends", kind="outil", size=14, sub="lectures · reprice")
d.box("a3", 810, 384, 310, 60, "Booking, PSP, ticketing", kind="outil", size=14, sub="idempotency key = workflowId + activityId")
d.box("a4", 810, 472, 310, 60, "Compensations", kind="risque", size=14, sub="cancelPnr · voidAuthorization")
d.text("retry", 810, 565, 310, 80,
       "RetryPolicy par activity : backoff,\nnombre de tentatives, erreurs non retryables.\nLe workflow ne voit que le résultat final.",
       size=13, color="#475569")

d.box("trav", 810, 296, 310, 60, "Voyageur", kind="humain", size=14, sub="app · approve(A) = signal")

# Liens workflow -> activities
d.edge("e1", "s1", "a2", exit=(1, 0.5), entry=(0, 0.5))
d.edge("e2", "s2", "a1", exit=(1, 0.5), entry=(0, 0.5))
d.edge("e3", "trav", "s3", "signal", exit=(0, 0.5), entry=(1, 0.5), color="#db2777", offset=(0, -12))
d.edge("e4", "s4", "a3", exit=(1, 0.5), entry=(0, 0.5))
d.edge("e5", "s5", "a4", exit=(1, 0.5), entry=(0, 0.5))

# Historique <-> workflow
d.edge("rec", "s2", "hist", exit=(0, 0.5), entry=(1, 0.31), dashed=True)
d.edge("rep", "hist", "s4", "replay", exit=(1, 0.79), entry=(0, 0.5), dashed=True, color="#4f46e5", width=2.2, offset=(0, -12), at=0.1)

d.text("note", 20, 682, 1120, 70,
       "Chaque commande et chaque résultat sont enregistrés dans l'historique. Après la panne d'un worker, un autre le rejoue :\n"
       "le code du workflow est réexécuté, mais chaque résultat d'activity déjà enregistré (dont la réponse du LLM)\n"
       "est relu, pas recalculé. Seules les étapes non faites s'exécutent.",
       size=14, italic=True, color="#475569")
