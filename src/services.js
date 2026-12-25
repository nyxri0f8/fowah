// The seven services. title and desc are what Google shows. Lines marked b come straight from the client brochure; the "does" steps restate its process and promises for that service.
const F = {
  repeat: ['Repetitive work', 'Your team retypes orders, chases approvals or rebuilds the same report every week.'],
  scattered: ['Scattered information', 'Finding one customer’s history means searching through inboxes, spreadsheets and chat.'],
  split: ['Disconnected systems', 'A sale appears in your online store, but someone still has to update the stock count by hand.'],
  outgrown: ['Software you’ve outgrown', 'Your team keeps a separate spreadsheet because the main system can’t handle a new process.'],
  options: ['Too many options', 'You’re weighing up a new tool, a custom build or a simpler change to how people work.'],
  unwatched: ['Nobody on watch', 'Your servers run day and night, but no one checks who is trying to get in.'],
  readable: ['Data anyone could read', 'Customer details sit in a database in plain text, so one leaked password could expose them all.'],
  idea: ['An untested idea', 'You’ve spotted a better way to serve customers, but you need a way to try it on a small scale.'],
}
export const SERVICES = [
  {
    slug: 'technology-consulting', title: 'Technology consulting: decide what to build first', desc: 'Technology consulting from FOWAH. We compare options, costs and trade-offs, tell you when you don’t need new software and help you decide what to tackle first.', name: 'Technology consulting',
    b: 'We compare options, costs and trade-offs so you can decide what to tackle first.', known: [F.options, F.idea],
    scene: 'a compass floating as a hologram above a robot’s open hand',
    does: [
      ['Look at the work first', 'You walk us through a real task. We look at where work stalls, who it affects and what a good outcome would be.'],
      ['Put the options side by side', 'A new tool, a custom build or a simpler change to how people work. We compare the costs and trade-offs of each.'],
      ['Tell you if you don’t need software', 'A small change to an existing tool may do the job. If a simpler process will solve the problem, we’ll say so.'],
      ['Decide what comes first', 'We separate what you need now from what can wait, so you can choose where to invest.'],
    ],
  },
  {
    slug: 'custom-software', title: 'Custom software development for your workflow', desc: 'Custom software built around how your team works, from order tracking to customer portals. You try a working version early, before we build further.', name: 'Custom software',
    b: 'We build tools around your workflow, from order tracking to customer portals.', known: [F.outgrown, F.scattered],
    scene: 'a cube being built, floating as a hologram above a robot’s open hand',
    does: [
      ['Start from your workflow', 'Show us how your team handles a real task. We shape the tool around that, including the steps your main system can’t handle.'],
      ['Agree on a scope that fits', 'We separate what you need for launch from what can wait, and flag changes to cost or timing as soon as we see them.'],
      ['Show you a working version early', 'Your team tries it out and tells us what needs to change before we build further.'],
      ['Test it on everyday tasks', 'We fix issues, show your team how to use it and keep adapting it as you grow.'],
    ],
  },
  {
    slug: 'web-and-mobile-apps', title: 'Web and mobile app development, online stores', desc: 'We design and build websites, online stores and mobile apps for your customers and staff, then test them on everyday tasks and look after them.', name: 'Web and mobile apps',
    b: 'We design websites, online stores and apps for your customers and staff.', known: [F.idea, F.split],
    scene: 'a website and a phone floating as a hologram above a robot’s open hand',
    does: [
      ['Agree what success looks like', 'For a customer, it might be getting a reply the same day. We settle that with you before we build.'],
      ['Pick the right thing to build', 'A website, an online store or an app. We compare the costs and trade-offs with you first.'],
      ['Design it with the people who’ll use it', 'You see a working version early. Your customers or staff try it and tell us what needs to change.'],
      ['Launch it and look after it', 'We check it against everyday tasks, fix issues and can handle updates after launch.'],
    ],
  },
  {
    slug: 'process-automation', title: 'Business process automation for routine work', desc: 'Automate routine work such as routing enquiries and sending reminders. We start with one small task, so you see the result before going further.', name: 'Process automation',
    b: 'We automate routine work such as routing enquiries and sending reminders.', known: [F.repeat, F.scattered],
    scene: 'three meshing gears floating as a hologram above a robot’s open hand',
    does: [
      ['Find the work that repeats', 'Retyped orders, chased approvals, the same report every week. We look at where the time goes and who feels it.'],
      ['Try one task on a small scale', 'We automate a single piece of routine work first, so you can see the result before going further.'],
      ['Give every enquiry one owner', 'Each enquiry goes to one person, so two people don’t reply to the same customer while another waits.'],
      ['Send the reminders for you', 'Follow-ups go out on their own. We show your team how it works and adapt it as the job changes.'],
    ],
  },
  {
    slug: 'system-integration', title: 'System integration: connect the tools you use', desc: 'We connect your online store, stock count and other tools so a change in one updates the others, without replacing either system.', name: 'System integration',
    b: 'We connect the tools you use so a change in one updates the others.', known: [F.split, F.repeat],
    scene: 'a network of joined tools floating as a hologram above a robot’s open hand',
    does: [
      ['Trace what gets typed twice', 'You show us a real order. We follow it through each system and mark where someone enters it again.'],
      ['Send one order across', 'We try a single order between two systems, without replacing either of them.'],
      ['Let you judge the result', 'You see what happened and decide whether to try it with a full day’s orders.'],
      ['Keep everything in step', 'Once it works, a change in one tool updates the others. We can handle updates and fixes after launch.'],
    ],
  },
  {
    slug: 'security-and-encryption', title: 'Security agents and encryption for servers, apps and data', desc: 'Security agents that watch your servers and applications, plus encryption for your websites and databases. We check first, then protect what matters most.', name: 'Security and encryption',
    b: 'We set up security agents that guard your servers and applications, and we encrypt your websites and databases.', known: [F.unwatched, F.readable],
    scene: 'a shield with a lock floating as a hologram above a robot’s open hand',
    does: [
      ['Check what needs protecting', 'We go through your servers, applications and data with you, and agree what to protect first.'],
      ['Guard your servers', 'Security agents watch your servers for unusual activity and raise an alert, so a problem doesn’t go unnoticed.'],
      ['Guard your applications', 'Agents for your web and mobile apps look for weak spots and suspicious requests. We fix what they find with you.'],
      ['Encrypt your sites and databases', 'We encrypt the data that travels to and from your website and the records stored in your databases.'],
    ],
  },
  {
    slug: 'maintenance-and-support', title: 'Software maintenance and support', desc: 'We fix bugs, maintain security and adapt your software as your needs change. You can come back to the same team that built it.', name: 'Maintenance and support',
    b: 'We fix bugs, maintain security and adapt your software as your needs change.', known: [F.outgrown, F.repeat],
    scene: 'a wrench floating as a hologram above a robot’s open hand',
    does: [
      ['Fix what breaks', 'Tell us about a task that went wrong. We find the bug, fix it and check it against everyday work.'],
      ['Maintain security', 'We keep your software secure and up to date after launch.'],
      ['Adapt it as you grow', 'When your process changes, we change the software to match the way your team works.'],
      ['Stay the same team', 'You can come back to the team that built your software when a new need arises.'],
    ],
  },
]
