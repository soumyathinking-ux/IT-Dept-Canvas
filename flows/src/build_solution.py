"""Build hand-authored unmanaged solution zips that add components to ITServiceDeskPortal.

  python build_solution.py tables   -> out/ITServiceDeskPortal_tables.zip  (tables, env vars, connection refs)
  python build_solution.py flows    -> out/ITServiceDeskPortal_flows.zip   (the above plus cloud flows from flows/*.json)
"""
import json, sys, uuid, zipfile
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
VERSION = "1.0.4.0"
NS = uuid.UUID("6f2b1d5e-3c4a-4b8e-9a77-1e2d3c4b5a69")

def q(s):
    return escape(str(s), {'"': "&quot;"})

def label(tag, text, inner="LocalizedName"):
    return f'<{tag}><{inner} description="{q(text)}" languagecode="1033" /></{tag}>'

COMMON_ATTR = """
<ImeMode>auto</ImeMode><ValidForUpdateApi>{upd}</ValidForUpdateApi><ValidForReadApi>1</ValidForReadApi><ValidForCreateApi>1</ValidForCreateApi>
<IsCustomField>{custom}</IsCustomField><IsAuditEnabled>{audit}</IsAuditEnabled><IsSecured>0</IsSecured><IntroducedVersion>{ver}</IntroducedVersion>
<IsCustomizable>1</IsCustomizable><IsRenameable>1</IsRenameable><CanModifySearchSettings>1</CanModifySearchSettings>
<CanModifyRequirementLevelSettings>{canreq}</CanModifyRequirementLevelSettings><CanModifyAdditionalSettings>1</CanModifyAdditionalSettings>
<SourceType>0</SourceType><IsGlobalFilterEnabled>0</IsGlobalFilterEnabled><IsSortableEnabled>0</IsSortableEnabled>
<CanModifyGlobalFilterSettings>1</CanModifyGlobalFilterSettings><CanModifyIsSortableSettings>1</CanModifyIsSortableSettings>
<IsDataSourceSecret>0</IsDataSourceSecret><AutoNumberFormat></AutoNumberFormat><IsSearchable>{search}</IsSearchable>
<IsFilterable>{filt}</IsFilterable><IsRetrievable>{filt}</IsRetrievable><IsLocalizable>0</IsLocalizable>"""

def attr(phys, typ, display, desc, *, required="none", mask="ValidForAdvancedFind|ValidForForm|ValidForGrid",
         fmt=None, maxlen=None, extra="", custom=1, search=0):
    logical = phys.lower()
    body = [f'<attribute PhysicalName="{phys}"><Type>{typ}</Type><Name>{logical}</Name><LogicalName>{logical}</LogicalName>',
            f'<RequiredLevel>{required}</RequiredLevel><DisplayMask>{mask}</DisplayMask>',
            COMMON_ATTR.format(upd=0 if typ == "primarykey" else 1, custom=custom, audit=1, ver=VERSION,
                               canreq=0 if typ == "primarykey" else 1, search=search, filt=1 if search else 0)]
    if fmt is not None:
        body.append(f"<Format>{fmt}</Format>")
    if maxlen is not None:
        body.append(f"<MaxLength>{maxlen}</MaxLength><Length>{maxlen * 2}</Length>")
    body.append(extra)
    body.append(label("displaynames", display, "displayname"))
    body.append(label("Descriptions", desc, "Description"))
    body.append("</attribute>")
    return "".join(body)

def entity(schema, display, plural, desc, primary, attrs):
    logical = schema.lower()
    pk = attr(f"{schema}Id", "primarykey", display, "Unique identifier for entity instances", required="systemrequired",
              mask="ValidForAdvancedFind|RequiredForGrid", custom=0)
    pname = attr(primary[0], "nvarchar", primary[1], primary[2], required="required",
                 mask="PrimaryName|ValidForAdvancedFind|ValidForForm|ValidForGrid|RequiredForForm",
                 fmt="text", maxlen=primary[3], search=1)
    flags = {"EntitySetName": logical + "s", "IsDuplicateCheckSupported": 0, "IsBusinessProcessEnabled": 0,
             "IsRequiredOffline": 0, "IsInteractionCentricEnabled": 0, "IsCollaboration": 0, "AutoRouteToOwnerQueue": 0,
             "IsConnectionsEnabled": 0, "IsDocumentManagementEnabled": 0, "AutoCreateAccessTeams": 0,
             "IsOneNoteIntegrationEnabled": 0, "IsKnowledgeManagementEnabled": 0, "IsSLAEnabled": 0,
             "IsDocumentRecommendationsEnabled": 0, "IsBPFEntity": 0, "OwnershipTypeMask": "UserOwned",
             "IsAuditEnabled": 1, "IsRetrieveAuditEnabled": 0, "IsRetrieveMultipleAuditEnabled": 0, "IsActivity": 0,
             "IsActivityParty": 0, "IsReplicated": 0, "IsReplicationUserFiltered": 0, "IsMailMergeEnabled": 0,
             "IsVisibleInMobile": 0, "IsVisibleInMobileClient": 0, "IsReadOnlyInMobileClient": 0,
             "IsOfflineInMobileClient": 0, "DaysSinceRecordLastModified": 0, "IsMapiGridEnabled": 1,
             "IsReadingPaneEnabled": 1, "IsQuickCreateEnabled": 0, "SyncToExternalSearchIndex": 0,
             "IntroducedVersion": VERSION, "IsCustomizable": 1, "IsRenameable": 1, "IsMappable": 1,
             "CanModifyAuditSettings": 1, "CanModifyMobileVisibility": 1, "CanModifyMobileClientVisibility": 1,
             "CanModifyMobileClientReadOnly": 1, "CanModifyMobileClientOffline": 1, "CanModifyConnectionSettings": 1,
             "CanModifyDuplicateDetectionSettings": 1, "CanModifyMailMergeSettings": 1, "CanModifyQueueSettings": 1,
             "CanCreateAttributes": 1, "CanCreateForms": 1, "CanCreateCharts": 1, "CanCreateViews": 1,
             "CanModifyAdditionalSettings": 1, "CanEnableSyncToExternalSearchIndex": 1, "EnforceStateTransitions": 0,
             "CanChangeHierarchicalRelationship": 1, "EntityHelpUrlEnabled": 0, "ChangeTrackingEnabled": 1,
             "CanChangeTrackingBeEnabled": 1, "IsEnabledForExternalChannels": 0, "IsMSTeamsIntegrationEnabled": 0,
             "IsSolutionAware": 0, "HasRelatedNotes": "False", "HasRelatedActivities": "False"}
    info = "".join(f"<{k}>{v}</{k}>" for k, v in flags.items())
    return (f'<Entity><Name LocalizedName="{q(display)}" OriginalName="{q(display)}">{logical}</Name>'
            f'<EntityInfo><entity Name="{logical}">'
            + label("LocalizedNames", display) + label("LocalizedCollectionNames", plural, "LocalizedCollectionName")
            + label("Descriptions", desc, "Description")
            + "<attributes>" + pk + pname + "".join(attrs) + "</attributes>" + info
            + "</entity></EntityInfo><RibbonDiffXml><CustomActions /><Templates><RibbonTemplates Id=\"Mscrm.Templates\"></RibbonTemplates></Templates>"
            "<CommandDefinitions /><RuleDefinitions><TabDisplayRules /><DisplayRules /><EnableRules /></RuleDefinitions><LocLabels /></RibbonDiffXml></Entity>")

def text(phys, display, desc, n=200, fmt="text"):
    return attr(phys, "nvarchar", display, desc, fmt=fmt, maxlen=n)

def memo(phys, display, desc, n=10000):
    return attr(phys, "ntext", display, desc, fmt="text", maxlen=n)

ENTITIES = [
    entity("itd_AuditLog", "Audit Log", "Audit Logs",
           "Every change made by the IT admin agent or an automation flow: who, what, where, before and after.",
           ("itd_Name", "Summary", "One line describing the change.", 400), [
        text("itd_ActorEmail", "Actor Email", "Email of the person or flow that made the change.", 320, "email"),
        text("itd_Action", "Action", "Action code, for example Ticket.Reassign or Setting.Update.", 100),
        text("itd_TargetTable", "Target Table", "Logical name of the table or list that changed.", 100),
        text("itd_TargetRecord", "Target Record", "Ticket number, article title, device serial or setting key.", 200),
        memo("itd_OldValue", "Old Value", "Value before the change (JSON or text)."),
        memo("itd_NewValue", "New Value", "Value after the change (JSON or text)."),
        text("itd_Source", "Source", "Admin agent, cloud flow name or canvas app.", 100),
        text("itd_Outcome", "Outcome", "Succeeded, Failed or Denied.", 50),
    ]),
    entity("itd_PortalSetting", "Portal Setting", "Portal Settings",
           "Key/value configuration read by the flows and changed by admins through the admin agent.",
           ("itd_Name", "Key", "Setting key, for example SLA.Critical.Hours.", 100), [
        text("itd_Value", "Value", "Setting value as text.", 500),
        text("itd_ValueType", "Value Type", "Number, Text, Email or Boolean; the agent validates input against it.", 20),
        memo("itd_Description", "Description", "What the setting controls.", 2000),
    ]),
]

ENV_VARS = [
    ("itd_SharePointSiteUrl", "IT Portal - SharePoint Site URL", "SharePoint site that holds the IT lists.", "https://0p1k4.sharepoint.com"),
    ("itd_AnnouncementsListId", "IT Portal - Announcements List", "GUID of the IT Announcements list.", "e6bf5a88-6995-41d0-b2b1-373805b9a5c9"),
    ("itd_HardwareAssetsListId", "IT Portal - Hardware Assets List", "GUID of the IT Hardware Assets list.", "b86891fc-ff88-4c5d-aad4-5e3329ba75bb"),
    ("itd_NotificationEmailDomain", "IT Portal - Notification Email Domain", "Flows only email addresses in this domain. Each customer sets their own on import.", "0p1k4.onmicrosoft.com"),
    ("itd_EscalationContactEmail", "IT Portal - Escalation Contact Email", "Who gets SLA and security alerts. Empty means the primary support contact.", ""),
    ("itd_PortalAppUrl", "IT Portal - App URL", "Player link to the IT Dept canvas app, used in notification emails.",
     "https://apps.powerapps.com/play/e/7e80e593-4254-e2b7-8d72-e959d776cf01/a/b830b411-8df0-4d80-a244-1db7a16e4f89?tenantId=4ad5bf8f-9f5a-480b-89ee-64ee2278aaf4"),
]

CONN_REFS = [
    ("itd_DataverseConnection", "IT Portal - Dataverse", "shared_commondataserviceforapps"),
    ("itd_SharePointConnection", "IT Portal - SharePoint", "shared_sharepointonline"),
    ("itd_Office365OutlookConnection", "IT Portal - Office 365 Outlook", "shared_office365"),
]

def env_var_xml(schema, display, desc, default):
    return (f'<environmentvariabledefinition schemaname="{schema}"><defaultvalue>{q(default)}</defaultvalue>'
            f'<description default="{q(desc)}"><label description="{q(desc)}" languagecode="1033" /></description>'
            f'<displayname default="{q(display)}"><label description="{q(display)}" languagecode="1033" /></displayname>'
            f'<introducedversion>{VERSION}</introducedversion><iscustomizable>1</iscustomizable><isrequired>0</isrequired>'
            f'<secretstore>0</secretstore><type>100000000</type></environmentvariabledefinition>')

def flow_meta():
    flows = []
    for p in sorted((HERE.parent / "definitions").glob("*.json")):
        doc = json.loads(p.read_text())
        name = doc.pop("_name"); state = doc.pop("_state", "off")
        desc = doc.pop("_description", "")
        fid = str(uuid.uuid5(NS, name)).upper()
        flows.append((name, desc, fid, doc, state))
    return flows

def build(kind):
    flows = flow_meta() if kind == "flows" else []
    roots = [f'<RootComponent type="1" schemaName="{e}" behavior="0" />' for e in ("itd_auditlog", "itd_portalsetting")]
    roots += [f'<RootComponent type="380" schemaName="{s}" behavior="0" />' for s, *_ in ENV_VARS]
    roots += [f'<RootComponent type="10161" schemaName="{s.lower()}" behavior="0" />' for s, *_ in CONN_REFS]
    roots += [f'<RootComponent type="29" id="{{{fid.lower()}}}" behavior="0" />' for _, _, fid, _, _ in flows]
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
    connrefs = "".join(
        f'<connectionreference connectionreferencelogicalname="{s.lower()}"><connectionreferencedisplayname>{q(d)}</connectionreferencedisplayname>'
        f'<connectorid>/providers/Microsoft.PowerApps/apis/{c}</connectorid><description>{q(d)} connection used by the IT portal flows.</description>'
        f'<iscustomizable>1</iscustomizable><promptingbehavior>0</promptingbehavior><statecode>0</statecode><statuscode>1</statuscode></connectionreference>'
        for s, d, c in CONN_REFS)
    wf = ""
    for name, desc, fid, _, state in flows:
        fname = "".join(ch for ch in name if ch.isalnum())
        wf += (f'<Workflow WorkflowId="{{{fid.lower()}}}" Name="{q(name)}"><JsonFileName>/Workflows/{fname}-{fid}.json</JsonFileName>'
               '<Type>1</Type><Subprocess>0</Subprocess><Category>5</Category><Mode>0</Mode><Scope>4</Scope><OnDemand>0</OnDemand>'
               '<TriggerOnCreate>0</TriggerOnCreate><TriggerOnDelete>0</TriggerOnDelete><AsyncAutodelete>0</AsyncAutodelete>'
               '<SyncWorkflowLogOnFailure>0</SyncWorkflowLogOnFailure><StateCode>' + ('1' if state == 'on' else '0') + '</StateCode><StatusCode>' + ('2' if state == 'on' else '1') + '</StatusCode><RunAs>1</RunAs>'
               f'<IsTransacted>1</IsTransacted><IntroducedVersion>{VERSION}</IntroducedVersion><IsCustomizable>1</IsCustomizable>'
               '<BusinessProcessType>0</BusinessProcessType><IsCustomProcessingStepAllowedForOtherPublishers>1</IsCustomProcessingStepAllowedForOtherPublishers>'
               f'<PrimaryEntity>none</PrimaryEntity><LocalizedNames><LocalizedName languagecode="1033" description="{q(name)}" /></LocalizedNames>'
               f'<Descriptions><Description languagecode="1033" description="{q(desc)}" /></Descriptions></Workflow>')
    custom = f"""<?xml version="1.0" encoding="utf-8"?>
<ImportExportXml xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" OrganizationVersion="9.2.25113.153" OrganizationSchemaType="Standard" CRMServerServiceabilityVersion="9.2.25113.00153">
<Entities>{''.join(ENTITIES)}</Entities><Roles /><Workflows>{wf}</Workflows><FieldSecurityProfiles /><Templates /><EntityMaps /><EntityRelationships />
<OrganizationSettings /><optionsets /><CustomControls /><EntityDataProviders /><connectionreferences>{connrefs}</connectionreferences>
<Languages><Language>1033</Language></Languages></ImportExportXml>"""
    ctypes = ('<?xml version="1.0" encoding="utf-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
              '<Default Extension="xml" ContentType="application/octet-stream" /><Default Extension="json" ContentType="application/octet-stream" /></Types>')
    out = HERE / "out"; out.mkdir(exist_ok=True)
    target = out / f"ITServiceDeskPortal_{kind}.zip"
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", ctypes)
        z.writestr("solution.xml", solution)
        z.writestr("customizations.xml", custom)
        for s, d, desc, default in ENV_VARS:
            z.writestr(f"environmentvariabledefinitions/{s}/environmentvariabledefinition.xml", env_var_xml(s, d, desc, default))
        for name, desc, fid, doc, _ in flows:
            fname = "".join(ch for ch in name if ch.isalnum())
            z.writestr(f"Workflows/{fname}-{fid}.json", json.dumps(doc))
    import xml.dom.minidom as m
    m.parseString(solution); m.parseString(custom)
    print(target)

if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else "tables")
