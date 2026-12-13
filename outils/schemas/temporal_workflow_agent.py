"""Un workflow Temporal d'agent : code déterministe, effets en activities. Diagramme dynamique C4, style séquence."""
import c4

TYPE_SCHEMA = "dynamique"

d = c4.diagramme("dynamique", "Workflow Temporal d'un agent de rebooking", 1400, 1130, name="Workflow Temporal")

Y, H = 70, 120
c4.personne(d, "v", 15, Y + 20, "Voyageur", "app : approve(A) = signal", w=125, h=100, size=14)
c4.container(d, "wf", 160, Y, "Worker de workflow", "SDK Temporal", "code déterministe",
             w=170, h=H, size=14)
c4.container(d, "s", 355, Y, "Temporal Service", "Temporal",
             "event history ; task queues disruption-workflows, llm-activities, booking-activities", w=200, h=H, size=14)
c4.container(d, "wa", 580, Y, "Worker d'activities", "SDK Temporal", "effets de bord, RetryPolicy par activity",
             w=170, h=H, size=14)
c4.container(d, "mcp", 775, Y, "MCP server, backends", "application", "lectures · reprice", externe=True,
             w=190, h=H, size=13)
c4.container(d, "llm", 985, Y, "Model gateway, LLM", "application", "timeout, retry sur 429 et 5xx", externe=True,
             w=190, h=H, size=13)
c4.container(d, "bk", 1195, Y, "Booking, PSP, ticketing", "application",
             "idempotency key = workflowId + activityId", externe=True, w=190, h=H, size=13)
for e in ("v", "wf", "s", "wa", "mcp", "llm", "bk"):
    c4.ligne_de_vie(d, e, 800)

c4.message(d, "m1", "wf", "s", 235, "planifie reprice(offer)", n=1)
c4.message(d, "m2", "wa", "mcp", 280, "reprice", "MCP", n=2)
c4.message(d, "m3", "wf", "s", 325, "planifie proposeRebooking(case)", n=3)
c4.message(d, "m4", "wa", "llm", 370, "appelle le modèle", n=4)
c4.message(d, "m5", "wa", "s", 415, "rend la réponse du LLM", n=5)
c4.message(d, "m6", "wf", "s", 460, "attend approve, timer 2 h", n=6)
c4.message(d, "m7", "v", "s", 505, "approve(A)", "signal", n=7)
c4.message(d, "m8", "wf", "s", 560, "planifie la saga : createPnr\n→ authorize → ticket", n=8, decalage=-8)
c4.message(d, "m9", "wa", "bk", 605, "createPnr, authorizePayment, issueTicket", n=9)
c4.message(d, "m10", "wa", "s", 650, "issueTicket a échoué", n=10)
c4.message(d, "m11", "wf", "s", 705, "saga.compensate() :\nplanifie voidAuthorization", n=11, decalage=-8)
c4.message(d, "m12", "wa", "bk", 750, "voidAuthorization", n=12)
c4.message(d, "m13", "wf", "s", 785, "après une panne, relit l'historique", n=13, reponse=True)

c4.annotation(d, "hist", 15, 820, 450, 215, "Event history (extrait)",
              "1 WorkflowExecutionStarted\n"
              "2 ActivityTaskCompleted · reprice\n"
              "3 ActivityTaskCompleted · proposeRebooking\n"
              "4 TimerStarted · approval 2 h\n"
              "5 WorkflowExecutionSignaled · approve(A)\n"
              "6 ActivityTaskCompleted · createPnr\n"
              "7 ActivityTaskCompleted · authorizePayment\n"
              "8 ActivityTaskFailed · issueTicket\n"
              "9 ActivityTaskCompleted · voidAuthorization\n"
              "(Scheduled, Started et WorkflowTask* omis)")
c4.annotation(d, "det", 485, 820, 430, 100, "Workflow : pas d'horloge, de hasard ni d'I/O",
              "Workflow.currentTimeMillis(),\nWorkflow.randomUUID(), Workflow.sleep()")
c4.annotation(d, "retry", 935, 820, 450, 100, "RetryPolicy par activity",
              "backoff, nombre de tentatives, erreurs non retryables.\nLe workflow ne voit que le résultat final.")

d.text("note", 485, 935, 900, 100,
       "Chaque commande et chaque résultat sont enregistrés dans l'historique. Après la panne d'un worker,\n"
       "un autre le rejoue : le code du workflow est réexécuté, mais chaque résultat d'activity déjà\n"
       "enregistré (dont la réponse du LLM) est relu, pas recalculé. Seules les étapes non faites s'exécutent.",
       size=14, italic=True, color="#475569")
c4.legende(d, 15, 1065, largeur_case=150)
