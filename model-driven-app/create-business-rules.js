// Creates the app spec's businessRules[] as classic business-rule workflows (category 2) from
// XAML, for environments that do not declare CreateProcessWithWfomJson (see README).
// Usage: node create-business-rules.js <spec.json> [ruleIndex[,ruleIndex...]|all] [--dry]
// Env: DV_ORG (e.g. https://<org>.crm.dynamics.com) and DV_TOKEN (a Dataverse access token).
// Rules that already exist (same table and name) are skipped, so it is safe to re-run.
const fs = require('fs');
const crypto = require('crypto');
const ORG = (process.env.DV_ORG || '').replace(/\/+$/, '');
if (!ORG || !process.env.DV_TOKEN) { console.error('Set DV_ORG and DV_TOKEN first (see README).'); process.exit(2); }
const API = `${ORG}/api/data/v9.2`;
const SOLUTION = 'ITServiceDeskPortal';
const [specPath, which = 'all', ...flags] = process.argv.slice(2);
const DRY = flags.includes('--dry');
const spec = JSON.parse(fs.readFileSync(specPath, 'utf8'));
const TOKEN = process.env.DV_TOKEN;

const WF = 'Microsoft.Crm.Workflow, Version=9.0.0.0, Culture=neutral, PublicKeyToken=31bf3856ad364e35';
const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const PE = '[InputEntities(&quot;primaryEntity&quot;)]';
const OPS = { Equals: 'Equal', DoesNotEqual: 'NotEqual' };

async function attrType(entity, attr) {
  const r = await api('GET', `/EntityDefinitions(LogicalName='${entity}')/Attributes(LogicalName='${attr}')?$select=AttributeType`);
  return r.AttributeType;
}

function typedValue(type, value) {
  switch (type) {
    case 'Picklist': case 'State': case 'Status':
      return { params: `Microsoft.Xrm.Sdk.Workflow.WorkflowPropertyType.OptionSetValue, &quot;${value}&quot;, &quot;Picklist&quot;`, target: 'mxs:OptionSetValue' };
    case 'Boolean':
      return { params: `Microsoft.Xrm.Sdk.Workflow.WorkflowPropertyType.Boolean, &quot;${['1', 'true', 'True'].includes(String(value)) ? 'True' : 'False'}&quot;`, target: 'x:Boolean' };
    default:
      return { params: `Microsoft.Xrm.Sdk.Workflow.WorkflowPropertyType.String, &quot;${esc(value)}&quot;, &quot;String&quot;`, target: 'x:String' };
  }
}

function actionXaml(a, entity, i) {
  const common = `ControlId="${a.field}" ControlType="standard" Entity="${PE}" EntityName="${entity}"`;
  switch (a.type) {
    case 'SetBusinessRequired':
      return `<Sequence DisplayName="SetFieldRequiredLevelStep${i}"><Assign x:TypeArguments="mxs:Entity" To="[CreatedEntities(&quot;primaryEntity#Temp&quot;)]" Value="[New Entity(&quot;${entity}&quot;)]" /><Assign x:TypeArguments="s:Guid" To="[CreatedEntities(&quot;primaryEntity#Temp&quot;).Id]" Value="${PE.slice(0, -1)}.Id]" /><mcwc:SetFieldRequiredLevel ${common} DisplayName="SetFieldRequiredLevelStep${i}" RequiredLevel="${a.required ? 'Required' : 'None'}" /></Sequence>`;
    case 'LockUnlock':
      return `<Sequence DisplayName="SetDisplayModeStep${i}: ${a.lock ? 'Lock' : 'Unlock'} ${a.field}"><mcwc:SetDisplayMode ${common} IsReadOnly="${a.lock ? 'True' : 'False'}" /></Sequence>`;
    case 'SetVisibility':
      return `<Sequence DisplayName="SetVisibilityStep${i}: ${a.visible ? 'Show' : 'Hide'} ${a.field}"><mcwc:SetVisibility ${common} IsVisible="${a.visible ? 'True' : 'False'}" /></Sequence>`;
    default:
      throw new Error(`action type ${a.type} not supported by this generator`);
  }
}

async function buildXaml(rule) {
  if (rule.conditions.length !== 1) throw new Error('this generator handles one condition per rule');
  const c = rule.conditions[0];
  const op = OPS[c.operator];
  if (!op) throw new Error(`operator ${c.operator} not supported by this generator`);
  const tv = typedValue(await attrType(rule.entity, c.field), c.value);
  const cls = 'XrmWorkflow' + crypto.randomUUID().replace(/-/g, '');
  const actions = rule.actions.map((a, i) => actionXaml(a, rule.entity, i + 1)).join('');
  const AR = (name) => `AssemblyQualifiedName="Microsoft.Crm.Workflow.Activities.${name}, ${WF}"`;
  return `<?xml version="1.0" encoding="utf-8"?><Activity x:Class="${cls}" xmlns="http://schemas.microsoft.com/netfx/2009/xaml/activities" xmlns:mcwc="clr-namespace:Microsoft.Crm.Workflow.ClientActivities;assembly=${WF}" xmlns:mva="clr-namespace:Microsoft.VisualBasic.Activities;assembly=System.Activities, Version=4.0.0.0, Culture=neutral, PublicKeyToken=31bf3856ad364e35" xmlns:mxs="clr-namespace:Microsoft.Xrm.Sdk;assembly=Microsoft.Xrm.Sdk, Version=9.0.0.0, Culture=neutral, PublicKeyToken=31bf3856ad364e35" xmlns:mxsq="clr-namespace:Microsoft.Xrm.Sdk.Query;assembly=Microsoft.Xrm.Sdk, Version=9.0.0.0, Culture=neutral, PublicKeyToken=31bf3856ad364e35" xmlns:mxswa="clr-namespace:Microsoft.Xrm.Sdk.Workflow.Activities;assembly=Microsoft.Xrm.Sdk.Workflow, Version=9.0.0.0, Culture=neutral, PublicKeyToken=31bf3856ad364e35" xmlns:s="clr-namespace:System;assembly=mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089" xmlns:scg="clr-namespace:System.Collections.Generic;assembly=mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089" xmlns:sco="clr-namespace:System.Collections.ObjectModel;assembly=mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089" xmlns:srs="clr-namespace:System.Runtime.Serialization;assembly=System.Runtime.Serialization, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089" xmlns:this="clr-namespace:" xmlns:x="http://schemas.microsoft.com/winfx/2006/xaml"><x:Members><x:Property Name="InputEntities" Type="InArgument(scg:IDictionary(x:String, mxs:Entity))" /><x:Property Name="CreatedEntities" Type="InArgument(scg:IDictionary(x:String, mxs:Entity))" /></x:Members><this:${cls}.InputEntities><InArgument x:TypeArguments="scg:IDictionary(x:String, mxs:Entity)" /></this:${cls}.InputEntities><this:${cls}.CreatedEntities><InArgument x:TypeArguments="scg:IDictionary(x:String, mxs:Entity)" /></this:${cls}.CreatedEntities><mva:VisualBasic.Settings>Assembly references and imported namespaces for internal implementation</mva:VisualBasic.Settings><mxswa:Workflow><mxswa:ActivityReference ${AR('ConditionSequence')} DisplayName="ConditionStep1"><mxswa:ActivityReference.Arguments><InArgument x:TypeArguments="x:Boolean" x:Key="Wait">False</InArgument></mxswa:ActivityReference.Arguments><mxswa:ActivityReference.Properties><sco:Collection x:TypeArguments="Variable" x:Key="Variables"><Variable x:TypeArguments="x:Boolean" Default="False" Name="ConditionBranchStep2_condition" /><Variable x:TypeArguments="x:Object" Name="ConditionBranchStep2_1" /><Variable x:TypeArguments="x:Object" Name="ConditionBranchStep2_2" /></sco:Collection><sco:Collection x:TypeArguments="Activity" x:Key="Activities"><mxswa:GetEntityProperty Attribute="${c.field}" Entity="${PE}" EntityName="${rule.entity}" Value="[ConditionBranchStep2_1]"><mxswa:GetEntityProperty.TargetType><InArgument x:TypeArguments="s:Type"><mxswa:ReferenceLiteral x:TypeArguments="s:Type"><x:Null /></mxswa:ReferenceLiteral></InArgument></mxswa:GetEntityProperty.TargetType></mxswa:GetEntityProperty><mxswa:ActivityReference ${AR('EvaluateExpression')} DisplayName="EvaluateExpression"><mxswa:ActivityReference.Arguments><InArgument x:TypeArguments="x:String" x:Key="ExpressionOperator">CreateCrmType</InArgument><InArgument x:TypeArguments="s:Object[]" x:Key="Parameters">[New Object() { ${tv.params} }]</InArgument><InArgument x:TypeArguments="s:Type" x:Key="TargetType"><mxswa:ReferenceLiteral x:TypeArguments="s:Type" Value="${tv.target}" /></InArgument><OutArgument x:TypeArguments="x:Object" x:Key="Result">[ConditionBranchStep2_2]</OutArgument></mxswa:ActivityReference.Arguments></mxswa:ActivityReference><mxswa:ActivityReference ${AR('EvaluateCondition')} DisplayName="EvaluateCondition"><mxswa:ActivityReference.Arguments><InArgument x:TypeArguments="mxsq:ConditionOperator" x:Key="ConditionOperator">${op}</InArgument><InArgument x:TypeArguments="s:Object[]" x:Key="Parameters">[New Object() { ConditionBranchStep2_2 }]</InArgument><InArgument x:TypeArguments="x:Object" x:Key="Operand">[ConditionBranchStep2_1]</InArgument><OutArgument x:TypeArguments="x:Boolean" x:Key="Result">[ConditionBranchStep2_condition]</OutArgument></mxswa:ActivityReference.Arguments></mxswa:ActivityReference><mxswa:ActivityReference ${AR('ConditionBranch')} DisplayName="ConditionBranchStep2"><mxswa:ActivityReference.Arguments><InArgument x:TypeArguments="x:Boolean" x:Key="Condition">[ConditionBranchStep2_condition]</InArgument></mxswa:ActivityReference.Arguments><mxswa:ActivityReference.Properties><mxswa:ActivityReference x:Key="Then" ${AR('Composite')} DisplayName="ConditionBranchStep2"><mxswa:ActivityReference.Properties><sco:Collection x:TypeArguments="Variable" x:Key="Variables" /><sco:Collection x:TypeArguments="Activity" x:Key="Activities">${actions}</sco:Collection></mxswa:ActivityReference.Properties></mxswa:ActivityReference><x:Null x:Key="Else" /><x:String x:Key="Description">${esc(c.field + ' ' + c.operator + ' ' + c.value)}</x:String></mxswa:ActivityReference.Properties></mxswa:ActivityReference></sco:Collection><x:Boolean x:Key="ContainsElseBranch">False</x:Boolean></mxswa:ActivityReference.Properties></mxswa:ActivityReference></mxswa:Workflow></Activity>`;
}

async function api(method, path, body, extra = {}) {
  const res = await fetch(API + path, {
    method,
    headers: { Authorization: `Bearer ${TOKEN}`, Accept: 'application/json', 'Content-Type': 'application/json', 'OData-Version': '4.0', ...extra },
    body: body ? JSON.stringify(body) : undefined,
  });
  const text = await res.text();
  if (!res.ok) throw new Error(`${method} ${path} -> HTTP ${res.status}: ${text.slice(0, 800)}`);
  return { ...(text ? JSON.parse(text) : {}), _entityId: res.headers.get('OData-EntityId') };
}

(async () => {
  const rules = spec.businessRules;
  const pick = which === 'all' ? rules.map((_, i) => i) : which.split(',').map(Number);
  for (const i of pick) {
    const rule = rules[i];
    const label = `[${i}] "${rule.name}" on ${rule.entity}`;
    try {
      const found = await api('GET', `/workflows?$select=workflowid,statecode&$filter=category eq 2 and type eq 1 and primaryentity eq '${rule.entity}' and name eq '${rule.name.replace(/'/g, "''")}'`);
      if (found.value.length) { console.log(`= ${label} already exists (${found.value[0].workflowid}, state ${found.value[0].statecode})`); continue; }
      const xaml = await buildXaml(rule);
      if (DRY) { console.log(`~ ${label} XAML ${xaml.length} chars (dry)`); continue; }
      const created = await api('POST', '/workflows', {
        name: rule.name, description: rule.description || '', category: 2, type: 1, scope: 4, mode: 1,
        primaryentity: rule.entity, processtriggerscope: 2, businessprocesstype: 0, ondemand: false, xaml,
      }, { 'MSCRM.SolutionUniqueName': SOLUTION });
      const id = /\(([0-9a-f-]{36})\)/.exec(created._entityId)[1];
      await api('PATCH', `/workflows(${id})`, { statecode: 1, statuscode: 2 });
      console.log(`✓ ${label} created + activated (${id})`);
    } catch (e) {
      console.log(`✗ ${label}: ${e.message}`);
      process.exitCode = 1;
    }
  }
})();
