async function checkHealth() {
  const badge = document.getElementById("health-badge");
  try {
    const res = await fetch("/health");
    if (!res.ok) throw new Error("Health check failed");
    badge.textContent = "Online";
    badge.classList.add("ok");
  } catch {
    badge.textContent = "Offline";
  }
}

async function loadMeetings() {
  const list = document.getElementById("meetings-list");
  const res = await fetch("/api/meetings");
  const meetings = await res.json();
  list.innerHTML = "";
  if (meetings.length === 0) {
    list.innerHTML = "<li><span>No meetings recorded yet.</span></li>";
    return;
  }
  for (const m of meetings) {
    const item = document.createElement("li");
    item.innerHTML = `<strong>${m.title}</strong><span>${m.id.slice(0, 8)}</span>`;
    list.appendChild(item);
  }
}

document.getElementById("meeting-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const input = document.getElementById("meeting-title");
  const title = input.value.trim();
  if (!title) return;

  await fetch("/api/meetings", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ title, participants: [] }),
  });
  input.value = "";
  await loadMeetings();
});

checkHealth();
loadMeetings();

