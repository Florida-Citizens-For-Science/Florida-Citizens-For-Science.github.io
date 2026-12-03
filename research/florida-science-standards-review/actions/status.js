(() => {
  'use strict';
  const parts = new Intl.DateTimeFormat('en-CA', {timeZone:'America/New_York',year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(new Date());
  const data = Object.fromEntries(parts.map(x => [x.type,x.value]));
  const today = `${data.year}-${data.month}-${data.day}`;
  const comment = document.getElementById('comment-status');
  if (comment) {
    const {checked, start, deadline} = comment.dataset;
    if (![checked,start,deadline].every(d => /^\d{4}-\d{2}-\d{2}$/.test(d || '')) || checked !== today)
      comment.textContent = 'Current comment status is unverified. Check the official notice for the latest dates and any extension.';
    else if (today < start) comment.textContent = 'The notice lists a future comment period. Check its instructions and start date.';
    else if (today > deadline) comment.textContent = 'The listed comment deadline has passed. Check the official notice for any extension or other opportunity.';
  }
  const hearing = document.getElementById('hearing-status');
  if (hearing && /^\d{4}-\d{2}-\d{2}$/.test(hearing.dataset.date || '') && today > hearing.dataset.date)
    hearing.textContent = 'The listed hearing date has passed. Check the official notice and board page for follow-up or changes.';
})();
