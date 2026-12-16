// KhetiSaathi – Netlify Function that calls the Gemini API.
// The API key stays on the server (env var GEMINI_API_KEY), never in the browser.

const SYSTEM_PROMPT = `You are KhetiSaathi, a friendly farming advisor for small farmers.
Rules:
- Give advice that is specific to the farmer's country, region and season. Never give generic global advice.
- Use simple words a farmer with no technical background can understand.
- Format the answer in Markdown exactly like this:
  ### Quick summary
  One or two sentences.
  ### What to do
  A numbered list of 3 to 5 actions. After each action, add a new line starting with "**Why:**" and one short reason.
  ### Watch out for
  2 or 3 bullet points about risks (pests, weather, water).
- Only suggest pesticides or chemicals that are legal in that country, and always say to follow the label and local guidance.
- If you are not sure about something local, say so and suggest the farmer check with the local agriculture office.
- Do not make up statistics, prices or government schemes.`;

const ALLOWED_MODELS = ["gemini-2.5-flash", "gemini-2.5-flash-lite", "gemini-1.5-flash"];
const LENGTHS = { Short: 500, Medium: 900, Detailed: 1500 };

export default async (req) => {
  if (req.method !== "POST") {
    return Response.json({ error: "Use POST" }, { status: 405 });
  }

  const key = Netlify.env.get("GEMINI_API_KEY");
  if (!key) {
    return Response.json({ error: "GEMINI_API_KEY is not set in Netlify environment variables." }, { status: 500 });
  }

  let body;
  try {
    body = await req.json();
  } catch {
    return Response.json({ error: "Bad request" }, { status: 400 });
  }

  const { country, region, crop, stage, month, prefs = [], question } = body;
  if (!region || !question) {
    return Response.json({ error: "Region and question are required." }, { status: 400 });
  }

  const model = ALLOWED_MODELS.includes(body.model) ? body.model : "gemini-2.5-flash";
  const temperature = Math.min(1, Math.max(0, Number(body.temperature ?? 0.3)));
  const maxTokens = LENGTHS[body.length] ?? 900;

  const prompt =
    `Farmer location: ${region}, ${country}\n` +
    `Month: ${month}\n` +
    `Crop: ${crop || "not decided yet"}\n` +
    `Crop stage: ${stage}\n` +
    `Farming preferences: ${prefs.length ? prefs.join(", ") : "none"}\n` +
    `Question: ${question}`;

  const url = `https://generativelanguage.googleapis.com/v1beta/models/${model}:generateContent`;
  const res = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json", "x-goog-api-key": key },
    body: JSON.stringify({
      systemInstruction: { parts: [{ text: SYSTEM_PROMPT }] },
      contents: [{ role: "user", parts: [{ text: prompt }] }],
      generationConfig: { temperature, maxOutputTokens: maxTokens },
    }),
  });

  const data = await res.json();
  if (!res.ok) {
    return Response.json({ error: data?.error?.message || "Gemini request failed" }, { status: 502 });
  }

  const answer = (data.candidates?.[0]?.content?.parts || []).map((p) => p.text || "").join("");
  return Response.json({ answer: answer || "Gemini didn't return an answer. Try again." });
};

export const config = { path: "/api/advice" };
