"""Builds the classic (topic-based) IT Admin Agent for Copilot Studio.

Writes:
  ../topics/*.yaml                       one file per topic, in Copilot Studio's code-editor format
  ../out/ITServiceDeskPortal_agent.zip   an unmanaged solution holding the agent and its topics (best-effort import package)

Every change topic follows the same pattern:
  1. call "ITSD Admin - Verify administrator" with the signed-in user's email and stop if they aren't an IT Administrator
  2. collect the target and the new value
  3. read the change back and ask for a yes
  4. call "ITSD Admin - Apply change", which checks the role again, applies the change and writes an Audit Log record
"""
import json, sys, uuid, zipfile
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
VERSION = "1.0.5.0"
BOT = "itd_itAdminAgent"
NS = uuid.UUID("6f2b1d5e-3c4a-4b8e-9a77-1e2d3c4b5a69")  # same namespace as the flows build, so flow ids match


def flow_id(name):
    return str(uuid.uuid5(NS, name))


VERIFY = flow_id("ITSD Admin - Verify administrator")
APPLY = flow_id("ITSD Admin - Apply change")
SUMMARY = flow_id("ITSD Admin - Get summary")


def y(s):
    return json.dumps(s, ensure_ascii=False)


def to_template(expr):
    """Turn a ="a " & Topic.X & " b" formula into a message template: a {Topic.X} b.
    Question prompts in Copilot Studio are message templates, so a formula would show as raw text."""
    if not expr.startswith("="):
        return expr
    out = []
    for part in expr[1:].split(" & "):
        part = part.strip()
        if part.startswith('"') and part.endswith('"'):
            out.append(part[1:-1])
        else:
            out.append("{" + part + "}")
    return "".join(out)


def ind(text, n):
    return "\n".join(("  " * n + l) if l else l for l in text.split("\n"))


def admin_gate():
    return f"""- kind: InvokeFlowAction
  id: verifyAdmin
  input:
    binding:
      actorEmail: =System.User.Email
  output:
    binding:
      isAdmin: Topic.IsAdmin
  flowId: {VERIFY}

- kind: ConditionGroup
  id: adminGate
  conditions:
    - id: notAdmin
      condition: =Topic.IsAdmin <> "true"
      actions:
        - kind: SendActivity
          id: sayNotAdmin
          activity: Only active IT Administrators can make changes through me. If that should be you, ask another administrator to check your role in the portal's Users screen.
        - kind: EndDialog
          id: endNotAdmin"""


def ask(qid, var, prompt, entity="StringPrebuiltEntity"):
    return f"""- kind: Question
  id: {qid}
  alwaysPrompt: true
  variable: init:Topic.{var}
  prompt: {y(prompt)}
  entity: {entity}"""


def confirm(summary_expr):
    return f"""- kind: Question
  id: confirmChange
  alwaysPrompt: true
  variable: init:Topic.Confirmed
  prompt: {y(to_template(summary_expr))}
  entity: BooleanPrebuiltEntity

- kind: ConditionGroup
  id: confirmGate
  conditions:
    - id: declined
      condition: =Topic.Confirmed = false
      actions:
        - kind: SendActivity
          id: sayCancelled
          activity: Okay, I've changed nothing.
        - kind: EndDialog
          id: endCancelled"""


def apply(action, target="=Topic.Target", value="=Topic.Value", note='=""'):
    return f"""- kind: InvokeFlowAction
  id: applyChange
  input:
    binding:
      actorEmail: =System.User.Email
      action: {action}
      target: {target}
      value: {value}
      note: {note}
  output:
    binding:
      outcome: Topic.Outcome
      result: Topic.Result
  flowId: {APPLY}

- kind: SendActivity
  id: sayResult
  activity: "{{Topic.Result}}"

- kind: EndDialog
  id: endDone"""


def topic(name, phrases, actions, description):
    trig = "\n".join(f"      - {y(p)}" for p in phrases)
    body = ind("\n\n".join(actions), 2)
    return name, description, f"""kind: AdaptiveDialog
modelDescription: {y(description)}
beginDialog:
  kind: OnRecognizedIntent
  id: main
  intent:
    displayName: {y(name)}
    triggerQueries:
{trig}

  actions:
{body}
"""


def change(name, phrases, desc, action, target_prompt, value_prompt=None, confirm_text=None, note_prompt=None):
    acts = [admin_gate(), ask("askTarget", "Target", target_prompt)]
    if value_prompt:
        acts.append(ask("askValue", "Value", value_prompt))
    if note_prompt:
        acts.append(ask("askNote", "Note", note_prompt))
    acts.append(confirm(confirm_text))
    acts.append(apply(action, value="=Topic.Value" if value_prompt else '=""', note="=Topic.Note" if note_prompt else '=""'))
    return topic(name, phrases, acts, desc)


TOPICS = [
    change("Change ticket priority",
           ["change ticket priority", "set priority on a ticket", "make a ticket critical", "lower the priority of a ticket", "escalate a ticket"],
           "Changes the priority of one ticket and recalculates its SLA due time.",
           "TicketPriority", "Which ticket number? For example INC-001001.",
           "What should the priority be: Low, Medium, High or Critical?",
           '="Set " & Topic.Target & " to " & Topic.Value & " priority? Its SLA due time will be recalculated."'),
    change("Change ticket status",
           ["change ticket status", "put a ticket on hold", "mark a ticket resolved", "reopen a ticket", "move a ticket to in progress"],
           "Moves one ticket to New, In Progress, On Hold, Resolved or Closed.",
           "TicketStatus", "Which ticket number?",
           "What status should it have: New, In Progress, On Hold, Resolved or Closed?",
           '="Move " & Topic.Target & " to " & Topic.Value & "?"',
           note_prompt="Add a resolution or status note, or say none."),
    change("Reassign ticket",
           ["reassign a ticket", "give a ticket to someone else", "change ticket owner", "assign ticket to"],
           "Reassigns one ticket to another IT user by email.",
           "TicketReassign", "Which ticket number?", "Who should own it? Give their work email.",
           '="Reassign " & Topic.Target & " to " & Topic.Value & "?"'),
    topic("Bulk close resolved tickets",
          ["close all resolved tickets", "bulk close resolved", "tidy up resolved tickets", "close resolved tickets"],
          [admin_gate(),
           confirm('="Close every ticket that is currently Resolved? Each one gets its own audit record."'),
           apply("TicketBulkCloseResolved", target='="All resolved"', value='="Closed"')],
          "Closes every ticket in Resolved status in one go, auditing each."),
    change("Flag service status",
           ["flag an outage", "report an outage", "set service status", "email is down", "mark a service degraded", "service is back up"],
           "Sets a service's state and message. The outage sync flow then posts or clears the banner on the portal.",
           "ServiceState", "Which service? For example Email, VPN or Wi-Fi.",
           "What is its state: Operational, Degraded, Partial Outage, Major Outage or Under Maintenance?",
           '="Set " & Topic.Target & " to " & Topic.Value & "? The portal banner updates within a minute."',
           note_prompt="What message should users see? Keep it to one sentence."),
    change("Publish knowledge article",
           ["publish a knowledge article", "publish kb article", "make an article live"],
           "Publishes a draft knowledge base article.",
           "KBPublish", "What is the article's title?", None,
           '="Publish the article " & Topic.Target & " to everyone in the portal?"'),
    change("Update knowledge article",
           ["update a knowledge article", "edit kb summary", "change article summary"],
           "Replaces the summary of a knowledge base article.",
           "KBUpdateSummary", "What is the article's title?", "What should the new summary say?",
           '="Replace the summary of " & Topic.Target & " with: " & Topic.Value & "?"'),
    change("Retire knowledge article",
           ["retire a knowledge article", "archive kb article", "remove an article", "delete an article"],
           "Retires (archives) a knowledge base article. Nothing is deleted.",
           "KBRetire", "What is the article's title?", None,
           '="Retire " & Topic.Target & "? It stays in Dataverse as Retired and leaves the portal. Nothing is deleted."'),
    change("Assign device",
           ["assign a device", "give a laptop to", "issue hardware", "assign hardware"],
           "Assigns a device in the Hardware Assets list to a person.",
           "DeviceAssign", "What is the device's serial number?", "Who gets it? Give their work email.",
           '="Assign device " & Topic.Target & " to " & Topic.Value & "?"'),
    change("Return device",
           ["return a device", "device returned", "unassign hardware", "laptop handed back"],
           "Marks a device as returned and in stock.",
           "DeviceReturn", "What is the device's serial number?", None,
           '="Mark device " & Topic.Target & " as returned and back in stock?"'),
    change("Change portal setting",
           ["change a setting", "update sla hours", "change escalation contact", "set auto close days", "change lockout threshold"],
           "Changes one portal setting such as SLA hours, auto-close days, lockout threshold or the escalation contact. Values are checked against the setting's type.",
           "SettingUpdate", "Which setting? For example SLA.High.Hours or Escalation.Contact. Say 'show settings' to list them.",
           "What is the new value?",
           '="Change " & Topic.Target & " to " & Topic.Value & "?"'),
]

def summary_key(src):
    """Power Fx that maps free text to a summary key, or "" when unclear."""
    t = f"Lower({src})"
    def any_of(words):
        return " || ".join(f'"{w}" in {t}' for w in words)
    return ("=If(" + any_of(["breach", "overdue", "late"]) + ', "breaches", '
            + any_of(["workload", "owner", "who has", "busiest"]) + ', "workload", '
            + any_of(["setting", "config"]) + ', "settings", '
            + any_of(["open", "backlog", "how many"]) + ', "open", "")')


SUMMARY_TOPIC = topic("Service desk summary",
    ["show open tickets", "how many tickets are open", "sla breaches", "who has the most tickets", "team workload", "show settings", "give me a summary"],
    [admin_gate().replace("make changes through me", "see admin summaries"),
     f"""- kind: SetVariable
  id: setKeyFromTrigger
  variable: init:Topic.SummaryKey
  value: {summary_key("System.Activity.Text")}

- kind: ConditionGroup
  id: needChoice
  conditions:
    - id: noKeyYet
      condition: =Topic.SummaryKey = ""
      actions:
        - kind: Question
          id: askSummary
          alwaysPrompt: true
          variable: init:Topic.SummaryAnswer
          prompt: "Which summary would you like: open tickets, SLA breaches, workload by owner or portal settings?"
          entity: StringPrebuiltEntity
        - kind: SetVariable
          id: setKeyFromAnswer
          variable: Topic.SummaryKey
          value: {summary_key("Topic.SummaryAnswer")}
        - kind: ConditionGroup
          id: unknownChoice
          conditions:
            - id: stillNoKey
              condition: =Topic.SummaryKey = ""
              actions:
                - kind: SendActivity
                  id: sayChoices
                  activity: I can show open tickets, SLA breaches, workload by owner or portal settings. Ask me for one of those.
                - kind: EndDialog
                  id: endNoChoice""",
     f"""- kind: InvokeFlowAction
  id: getSummary
  input:
    binding:
      actorEmail: =System.User.Email
      summaryType: =Topic.SummaryKey
  output:
    binding:
      summary: Topic.Summary
  flowId: {SUMMARY}""",
     """- kind: SendActivity
  id: saySummary
  activity: "{Topic.Summary}\""""],
    "Read-only summaries: open tickets by priority, current SLA breaches, workload per owner or the portal settings.")

OUT_OF_SCOPE = topic("Out of scope requests",
    ["delete a ticket", "delete a user", "change security roles", "give someone admin", "edit a flow", "change the app", "remove permissions", "hard delete"],
    ["""- kind: SendActivity
  id: sayScope
  activity: |-
    I can't do that one. To keep the portal safe I never delete records, change security roles, users or permissions, or edit the app, flows or solution.
    I can archive instead: retire an article, close a ticket or return a device. A Power Platform administrator can make the other changes in the admin center."""],
    "Explains what the agent will not do: hard deletes, security roles, users, permissions, or edits to the app, flows or solution.")

HELP = topic("What can you do",
    ["help", "what can you do", "what are your commands", "menu"],
    ["""- kind: SendActivity
  id: sayHelp
  activity: |-
    I'm the IT Admin Agent for the service desk portal. I can:
    - Tickets: change priority or status, reassign, or close all resolved tickets
    - Services: flag an outage or clear it, which updates the portal banner
    - Knowledge base: publish, update or retire articles
    - Devices: assign or return hardware
    - Settings: change SLA hours, auto-close days, lockout rules or the escalation contact
    - Summaries: open tickets, SLA breaches, workload or settings

    I check you're an IT Administrator, read every change back for a yes, and log it in the Audit Log."""],
    "Lists what the agent can do.")

SYSTEM = [
    ("Conversation Start", "Greets the admin when a conversation starts.", """kind: AdaptiveDialog
beginDialog:
  kind: OnConversationStart
  id: main
  actions:
    - kind: SendActivity
      id: greet
      activity: Hi {System.User.DisplayName}, I'm the IT Admin Agent. Tell me what you'd like to change, or say "what can you do".
"""),
    ("Fallback", "Runs when no topic matches.", """kind: AdaptiveDialog
beginDialog:
  kind: OnUnknownIntent
  id: main
  priority: -1
  actions:
    - kind: SendActivity
      id: sayUnknown
      activity: I didn't catch that. Say "what can you do" to see the changes and summaries I handle.
"""),
    ("On Error", "Runs when a step fails.", """kind: AdaptiveDialog
beginDialog:
  kind: OnError
  id: main
  actions:
    - kind: SendActivity
      id: sayError
      activity: "Something went wrong, so I stopped and changed nothing more. Error: {System.Error.Message}"
    - kind: CancelAllDialogs
      id: cancelAll
"""),
]


def slug(name):
    return "".join(ch for ch in name.title() if ch.isalnum())


def all_topics():
    return list(TOPICS) + [SUMMARY_TOPIC, OUT_OF_SCOPE, HELP] + SYSTEM


def q(s):
    return escape(str(s), {'"': "&quot;"})


def bot_xml():
    return (f'<bot schemaname="{BOT}"><authenticationmode>2</authenticationmode><authenticationtrigger>1</authenticationtrigger>'
            '<iscustomizable>1</iscustomizable><language>1033</language><name>IT Admin Agent</name>'
            '<runtimeprovider>0</runtimeprovider><statecode>0</statecode><statuscode>1</statuscode>'
            '<template>default-2.1.0</template></bot>')


def bot_config():
    return json.dumps({"$kind": "BotConfiguration", "settings": {"GenerativeActionsEnabled": False},
                       "isAgentConnectable": False, "gPTSettings": {"$kind": "GPTSettings", "defaultSchemaName": f"{BOT}.gpt.default"},
                       "aISettings": {"$kind": "AISettings", "useModelKnowledge": False, "isFileAnalysisEnabled": False,
                                      "isSemanticSearchEnabled": False, "optInUseLatestModels": False},
                       "recognizer": {"$kind": "GenerativeAIRecognizer"} if False else {"$kind": "OrchestratorRecognizer"}}, indent=2)


def component_xml(schema, name, desc):
    return (f'<botcomponent schemaname="{schema}"><componenttype>9</componenttype><description>{q(desc)}</description>'
            f'<iscustomizable>1</iscustomizable><name>{q(name)}</name><parentbotid><schemaname>{BOT}</schemaname></parentbotid>'
            '<statecode>0</statecode><statuscode>1</statuscode></botcomponent>')


def build():
    tdir = ROOT / "topics"; tdir.mkdir(exist_ok=True)
    for f in tdir.glob("*.yaml"): f.unlink()
    topics = all_topics()
    for i, (name, desc, yml) in enumerate(topics, 1):
        (tdir / f"{i:02d}-{slug(name)}.yaml").write_text(yml, encoding="utf-8")
    roots = [f'<RootComponent type="10223" schemaName="{BOT}" behavior="0" />']
    comps = [(f"{BOT}.topic.{slug(n)}", n, d, yml) for n, d, yml in topics]
    roots += [f'<RootComponent type="10224" schemaName="{s}" behavior="0" />' for s, *_ in comps]
    solution = f"""<?xml version="1.0" encoding="utf-8"?>
<ImportExportXml version="9.2.25113.153" SolutionPackageVersion="9.2" languagecode="1033" generatedBy="CrmLive" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" OrganizationVersion="9.2.25113.153" OrganizationSchemaType="Standard" CRMServerServiceabilityVersion="9.2.25113.00153">
<SolutionManifest><UniqueName>ITServiceDeskPortal</UniqueName>
<LocalizedNames><LocalizedName description="IT Service Desk Portal" languagecode="1033" /></LocalizedNames>
<Descriptions><Description description="IT service desk portal: canvas app, Dataverse tables, automation flows and admin agent." languagecode="1033" /></Descriptions>
<Version>{VERSION}</Version><Managed>0</Managed>
<Publisher><UniqueName>itdept</UniqueName><LocalizedNames><LocalizedName description="IT Department" languagecode="1033" /></LocalizedNames>
<Descriptions><Description description="Publisher for IT Department Power Platform solutions" languagecode="1033" /></Descriptions>
<EMailAddress xsi:nil="true"></EMailAddress><SupportingWebsiteUrl xsi:nil="true"></SupportingWebsiteUrl>
<CustomizationPrefix>itd</CustomizationPrefix><CustomizationOptionValuePrefix>17440</CustomizationOptionValuePrefix><Addresses /></Publisher>
<RootComponents>{''.join(roots)}</RootComponents><MissingDependencies /></SolutionManifest></ImportExportXml>"""
    custom = """<?xml version="1.0" encoding="utf-8"?>
<ImportExportXml xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"><Entities /><Roles /><Workflows /><FieldSecurityProfiles /><Templates />
<EntityMaps /><EntityRelationships /><OrganizationSettings /><optionsets /><CustomControls /><EntityDataProviders />
<Languages><Language>1033</Language></Languages></ImportExportXml>"""
    ctypes = ('<?xml version="1.0" encoding="utf-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
              '<Default Extension="xml" ContentType="application/octet-stream" /><Default Extension="json" ContentType="application/octet-stream" />'
              '<Default Extension="yaml" ContentType="application/octet-stream" /><Override PartName="/bots/' + BOT + '/configuration.json" ContentType="application/octet-stream" /></Types>')
    out = ROOT / "out"; out.mkdir(exist_ok=True)
    target = out / "ITServiceDeskPortal_agent.zip"
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", ctypes)
        z.writestr("solution.xml", solution)
        z.writestr("customizations.xml", custom)
        z.writestr(f"bots/{BOT}/bot.xml", bot_xml())
        z.writestr(f"bots/{BOT}/configuration.json", bot_config())
        for s, n, d, yml in comps:
            z.writestr(f"botcomponents/{s}/botcomponent.xml", component_xml(s, n, d))
            z.writestr(f"botcomponents/{s}/data", yml)
    import xml.dom.minidom as m
    m.parseString(solution); m.parseString(custom); m.parseString(bot_xml())
    print(len(topics), "topics ->", target)


if __name__ == "__main__":
    build()
