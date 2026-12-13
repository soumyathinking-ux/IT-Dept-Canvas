// Sample IT tickets for the demo environment (220 rows over the last 12 months).
// Run in a browser tab signed in to the environment, on https://<org>.crm.dynamics.com,
// e.g. paste into the DevTools console. Deterministic: the same seed gives the same rows.
// Every sample requester uses the reserved domain example.com, so the flows' allowed-domain
// check never mails them, and the rows are easy to find or remove later:
//   itd_tickets?$filter=endswith(itd_requesteremail,'@example.com')
// Turn the flow "ITSD - Ticket triage and SLA" off before the load and back on afterwards:
// it would overwrite each SLA due date with now + SLA hours and mail the service desk for
// every High and Critical ticket.
const SAMPLE = (() => {
  let seed = 20261214;
  const rnd = () => { seed = (seed * 1103515245 + 12345) % 2147483648; return seed / 2147483648; };
  const pick = a => a[Math.floor(rnd() * a.length)];
  const weighted = pairs => { let r = rnd() * pairs.reduce((s, p) => s + p[1], 0); for (const [v, w] of pairs) { if ((r -= w) < 0) return v; } return pairs[0][0]; };
  const OPT = 174400000;
  const CAT = { Hardware: 0, Software: 1, Network: 2, Accounts: 3, Email: 4, Printing: 5, Security: 6, Other: 7 };
  const SLA_H = [72, 24, 8, 4]; // Low, Medium, High, Critical (portal settings)
  const REASONS = {
    Hardware: [["Laptop will not power on", "Laptop shows no lights after charging overnight."], ["Laptop battery drains in an hour", "Battery health looks poor; lasts about an hour on a full charge."], ["Docking station not detecting monitors", "Both external monitors stay black when docked."], ["Broken laptop screen", "Screen cracked after a fall; display flickers."], ["Keyboard keys not responding", "Several keys on the laptop keyboard do not type."], ["Request a second monitor", "New starter needs a second 24-inch monitor for the desk."], ["Headset microphone not working", "Colleagues cannot hear me in calls with the USB headset."], ["Phone lost while travelling", "Company phone lost at the airport; needs blocking and replacement."], ["Laptop running very hot and slow", "Fan is loud and the laptop throttles during calls."], ["Webcam not detected", "Built-in camera missing from Device Manager."]],
    Software: [["Excel crashes when opening large files", "Excel closes without an error on workbooks over 50 MB."], ["Need Power BI Desktop installed", "Please install Power BI Desktop for monthly reporting."], ["Adobe Acrobat licence request", "Need Acrobat Pro to edit and sign PDF contracts."], ["Windows update stuck at 30 percent", "Update has been stuck since this morning."], ["Teams app keeps freezing", "Teams desktop app freezes when sharing the screen."], ["OneDrive not syncing", "OneDrive shows sync pending for two days."], ["Install Python and VS Code", "Analyst needs Python 3 and VS Code for automation work."], ["Browser extension blocked", "Approved extension is blocked by policy."], ["Outlook add-in missing after update", "The CRM add-in disappeared from Outlook."], ["Software licence renewal reminder", "Visio licence for the team expires this month."]],
    Network: [["Wi-Fi drops on the 3rd floor", "Wi-Fi disconnects every few minutes near meeting room 3B."], ["VPN will not connect from home", "VPN client fails with an authentication timeout."], ["Slow internet in the Kolkata office", "Speed tests show under 5 Mbps during the afternoon."], ["Cannot reach the shared drive over VPN", "Mapped drive shows disconnected when on VPN."], ["Guest Wi-Fi for visitors", "Need guest Wi-Fi access for an audit team next week."], ["Network port dead at desk 42", "Wired port gives no connection; tried two cables."], ["Video calls keep buffering", "Calls drop quality in the training room."]],
    Accounts: [["Password reset", "Account locked after too many sign-in attempts."], ["New starter account setup", "Create accounts and mailbox for a new team member starting Monday."], ["Access to the Finance SharePoint site", "Need read access to the Finance reports site."], ["Leaver account removal", "Team member left on Friday; disable accounts and recover the laptop."], ["MFA phone changed", "Got a new phone and the authenticator app no longer works."], ["Add me to the Sales Teams channel", "Need access to the Sales team in Teams."], ["Shared mailbox access", "Need send-as rights for the support shared mailbox."], ["Admin rights for a software install", "Temporary admin rights to install a vendor tool."]],
    Email: [["Not receiving external emails", "External senders get a bounce message."], ["Mailbox almost full", "Mailbox at 98 percent; need more space or an archive."], ["Calendar invites not showing", "Meeting invites from a client do not appear in the calendar."], ["Set up an out-of-office for a leaver", "Forward mail and set an auto-reply for a leaver."], ["Distribution list update", "Add three people to the operations distribution list."], ["Emails going to junk", "Customer emails land in the junk folder."]],
    Printing: [["Printer on 2nd floor jammed", "Paper jam that does not clear; error 13.2."], ["Cannot add the office printer", "Printer does not appear when adding it on Windows."], ["Scan to email not working", "The multifunction printer fails to send scans."], ["Toner low on finance printer", "Toner warning on the finance team printer."], ["Print jobs stuck in the queue", "Jobs stay in the queue and never print."]],
    Security: [["Suspicious phishing email", "Received an email asking to confirm payroll details."], ["Clicked a suspicious link", "Clicked a link in an email; nothing happened but worried."], ["USB drive blocked", "Need an approved encrypted USB drive for client data."], ["Antivirus alert on laptop", "Defender flagged a file in the downloads folder."], ["Lost access badge", "Building badge lost; needs disabling and a new one."], ["Report a data leak concern", "Customer file shared with the wrong recipient."]],
    Other: [["Move desk equipment to new floor", "Team moving to the 4th floor; move PCs and phones."], ["Request a meeting room screen", "Need a TV screen for the new meeting room."], ["Training on the new expense tool", "Team needs a short training session."], ["General IT question", "How do I request a new phone?"], ["Conference room booking panel broken", "Panel outside room 2A shows an error."]],
  };
  const CAT_W = [["Hardware", 22], ["Software", 20], ["Network", 14], ["Accounts", 18], ["Email", 9], ["Printing", 7], ["Security", 6], ["Other", 4]];
  const FIRST = ["Aarav", "Priya", "Rohan", "Ananya", "Vikram", "Sneha", "Arjun", "Meera", "Karan", "Isha", "Rahul", "Diya", "Aditya", "Kavya", "Sanjay", "Neha", "Amit", "Pooja", "Ravi", "Tanya", "James", "Emily", "Oliver", "Sophie", "Daniel", "Grace"];
  const LAST = ["Sharma", "Banerjee", "Gupta", "Iyer", "Mukherjee", "Patel", "Das", "Reddy", "Bose", "Nair", "Chatterjee", "Singh", "Khan", "Roy", "Walker", "Taylor", "Evans", "Hughes"];
  const RES = { Hardware: "Hardware checked and repaired or replaced; user confirmed it works.", Software: "Software installed or repaired and tested with the user.", Network: "Network setting corrected; connection tested with the user.", Accounts: "Access updated in Entra ID; user signed in successfully.", Email: "Mail settings corrected in Exchange; test message delivered.", Printing: "Printer cleared, driver updated and a test page printed.", Security: "Reviewed by security; no compromise found and advice given.", Other: "Request completed and confirmed with the user." };
  const now = Date.UTC(2026, 11, 13, 18, 0, 0); // 13 Dec 2026 18:00 UTC
  const DAY = 864e5, HOUR = 36e5;
  const rows = [];
  for (let i = 0; i < 220; i++) {
    // Spread over 365 days with a gentle upward trend and fewer weekend tickets.
    let age;
    do { age = i < 26 ? Math.floor(rnd() * 7) : Math.floor(Math.pow(rnd(), 1.15) * 365); } while ([0, 6].includes(new Date(now - age * DAY).getUTCDay()) && rnd() < 0.7);
    const created = now - age * DAY - Math.floor((2 + rnd() * 10) * HOUR);
    const catKey = weighted(CAT_W);
    const [title, desc] = pick(REASONS[catKey]);
    const pr = catKey === "Security" ? weighted([[1, 3], [2, 4], [3, 3]]) : weighted([[0, 25], [1, 45], [2, 22], [3, 8]]);
    const slaDue = created + SLA_H[pr] * HOUR;
    let status;
    if (age <= 3) status = weighted([[0, 5], [1, 5], [2, 2], [3, 2]]);
    else if (age <= 12) status = weighted([[1, 2], [2, 2], [3, 6], [4, 4]]);
    else status = weighted([[2, 1], [3, 2], [4, 30]]);
    const met = rnd() < 0.86;
    const fn = pick(FIRST), ln = pick(LAST);
    const r = {
      itd_name: title, itd_description: desc,
      itd_category: OPT + CAT[catKey], itd_priority: OPT + pr, itd_ticketstatus: OPT + status,
      itd_requestername: fn + " " + ln, itd_requesteremail: (fn + "." + ln).toLowerCase() + "@example.com",
      overriddencreatedon: new Date(created).toISOString(),
    };
    // New and In Progress rows get no SLA due date, so the hourly SLA breach flow never escalates or mails them.
    if (status === 2) r.itd_holdreason = 100000000 + (i % 4); // On Hold needs a reason (business rule)
    if (status >= 2) r.itd_sladueon = new Date(slaDue).toISOString();
    if (status >= 1) r.itd_firstresponseon = new Date(created + Math.min(SLA_H[pr] * 0.5, 0.2 + rnd() * SLA_H[pr] * 0.4) * HOUR).toISOString();
    if (status >= 3) {
      const span = SLA_H[pr] * HOUR;
      const resolved = met ? created + span * (0.15 + rnd() * 0.8) : slaDue + span * (0.1 + rnd() * 0.9);
      r.itd_resolvedon = new Date(Math.min(resolved, now - HOUR)).toISOString();
      r.itd_resolution = RES[catKey];
    }
    rows.push(r);
  }
  return rows;
})();

async function loadSampleTickets(rows = SAMPLE, concurrency = 6) {
  const url = "/api/data/v9.2/itd_tickets";
  const headers = { "Content-Type": "application/json", "Accept": "application/json", "OData-MaxVersion": "4.0", "OData-Version": "4.0" };
  let ok = 0; const errors = []; let next = 0;
  const worker = async () => { while (next < rows.length) { const r = rows[next++]; const res = await fetch(url, { method: "POST", headers, body: JSON.stringify(r) }); if (res.ok) ok++; else errors.push(res.status + " " + (await res.text()).slice(0, 200)); } };
  await Promise.all(Array.from({ length: concurrency }, worker));
  return { ok, failed: errors.length, errors: errors.slice(0, 3) };
}
